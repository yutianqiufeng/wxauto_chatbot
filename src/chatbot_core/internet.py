from datetime import datetime
import json
import os
import numpy as np
import ollama
from bs4 import BeautifulSoup
from duckduckgo_search import DDGS
import requests
import re
from ollama import chat
from ollama import ChatResponse
from sklearn.metrics.pairwise import cosine_similarity

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/133.0.0.0 Safari/537.36"
}
PROXY_URL = os.getenv("EMOCEG_PROXY_URL", "").strip() or None
generation_config = {
    'temperature': 0.85,  # 创造性（0.1-2.0，>1更随机）
    # 'top_k': 40,  # 候选词范围（1-100）
    # 'top_p': 0.95,  # 核心采样率（0-1）
    # 'repeat_penalty': 1.2,  # 防重复系数（>1时惩罚重复）
    # 'num_ctx': 4096  # 上下文窗口长度
}

def get_web_info(query):
    with DDGS(proxy=PROXY_URL, timeout=20) as ddgs:
        ddgs_gen = ddgs.text(
            query,
            region="wt-wt",
            safesearch='off',
            timelimit='m',
            max_results=10,
        )

        if ddgs_gen:
            results=[r for r in ddgs_gen]
            results = [
                {
                    "snippet": r["body"],
                    "title": r["title"],
                    "link": r["href"],
                    # "date": r["date"],
                    # "source": r["source"],
                }
                for r in results
            ]
            return results
        else:
            return []



def find_charset(html_content: str) -> str:
    charset_match = re.search(r'<meta[^>]*charset=["\']?([^"\'>; ]+)', html_content, re.I)
    if charset_match:
        return charset_match.group(1).upper()
    if re.search(r'<!DOCTYPE html>', html_content[:1024], re.I):
        return 'UTF-8'
    return 'UTF-8'


def clean_text(text: str) -> str:
    """
    增强版文本清洗函数，实现：
    1. 保留中文和常用标点
    2. 智能合并换行
    3. 处理特殊空白字符
    """
    # 定义保留字符集（中文、标点、换行符）
    keep_pattern = re.compile(
        r'[\u4e00-\u9fff'  # 中日韩统一表意文字
        r'\u3000-\u303f'  # 中文标点符号
        r'\uff00-\uffef'  # 全角符号
        r'0-9'
        r'\n'  # 换行符
        r']+'
    )
    content=keep_pattern.findall(text)
    content=[x.strip() for x in content if len(x.strip())>=10]
    content=list(set(content))
    cleaned = ''.join(content)
    cleaned = re.sub(r'\n{2,}', '\n', cleaned)
    # return cleaned
    return '\n'.join(line.strip() for line in cleaned.split('\n') if line.strip())


def extract_structured_text(element):
    """
    递归提取文本，保留标签结构换行
    """
    texts = []
    for child in element.children:
        if isinstance(child, str):
            if not bool(re.fullmatch(r'[\t\n ]*', child)):
                texts.append(child)
        elif child.name in ['br', 'p', 'div', 'section', 'article', 'li']:
            # texts.append('\n')
            texts.extend(extract_structured_text(child))
        elif child.name in ['span', 'em', 'strong', 'a']:
            texts.extend(extract_structured_text(child))
            # texts.append('\n')  # 同一层级子标签换行
        else:
            texts.extend(extract_structured_text(child))

    return texts
def parse_result(results):
    proxies = None
    if PROXY_URL:
        proxies = {
            "http": PROXY_URL,
            "https": PROXY_URL,
        }
    content=list()
    for r in results[:]:
        url=r['link']
        print(url)
        if any(keyword in url for keyword in ['video', 'cctv']):
            continue
        response = requests.get(
            url,
            headers=headers,
            proxies=proxies,
            timeout=(3.05, 5)
        )
        if response.status_code == 200:
            charset = find_charset(response.text)
            response.encoding = charset
            soup = BeautifulSoup(response.text, 'html5lib')
            structured_text = extract_structured_text(soup.body)
            final_text=[clean_text(x) for x in structured_text if len(x)>10]
            final_text=list(set(final_text))
            final_text=[x for x in final_text if x!='']
            content+=final_text
            # final_text = clean_text(structured_text)
            print(len(final_text))
            print(final_text)
        else:
            continue
    return content

def get_internet_info(user_input,search_query_list,model='glm4',summary=True):
    # system_prompt='你需要从用户的输入中，提取关键词，生成一条新的query，供搜索引擎使用。通过该query搜索得到的内容，应该对回答用户问题有帮助。直接输出生成的query，不需要有解释。'
    # history = [
    #     {'role': 'system', 'content': system_prompt},
    #     {'role': 'user', 'content': input_content},
    # ]
    # response: ChatResponse = chat(
    #     model=model,
    #     messages=history,
    #     options=generation_config
    # )
    # search_query=response['message']['content']
    search_query=''
    for q in search_query_list:
        search_query+=q
        search_query += ' '
    print(f'生成网络查询语句：{search_query}')
    results=get_web_info(search_query)
    results=parse_result(results)
    results=list(set(results))
    if not results:
        return "未检索到可用网页内容。"
    query_em = ollama.embed(model='bge-m3', input=user_input, options={'return_dense': True}).embeddings
    query_em= np.array(query_em,dtype=np.float64)

    base_em=list()
    batch_count = max(1, (len(results) + 4) // 5)
    for i in range(batch_count):
        temp = ollama.embed(model='bge-m3', input=results[i*5:i*5+5], options={'return_dense': True}).embeddings
        base_em+=temp
    base_em = np.array(base_em, dtype=np.float64)
    similarities = cosine_similarity(query_em, base_em)[0]

    # 获取最相似的五条数据的索引
    top_indices = np.argsort(similarities)[-5:][::-1]
    print("相似度最大的5条数据的索引：", top_indices)
    print("对应的相似度值：", similarities[top_indices])
    print("检索到最相似的五个索引片段如下：")
    web_info=''
    for i in top_indices:
        print(results[i])
        web_info+=results[i]
        web_info += '\n'
    if summary:
        system_prompt='你需要根据用户的消息，提炼互联网上搜索到的相关的资料。提炼的内容被用来辅助生成对用户的回复，所以你需要考虑到用户的消息，但是不用和用户互动，从资料中提炼出有用的信息。你需要尽可能多的保留资料中的信息。请你一步一步思考，并直接输出答案。'
        prompt=f'''###用户的消息：
        {user_input}
        ###互联网上的资料：
        {web_info}
        '''
        history = [
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': prompt},
        ]
        response: ChatResponse = chat(
            model=model,
            messages=history,
            options=generation_config
        )
        sum_response=response['message']['content']
        print(f'模型基于提取到的内容得到如下信息：{sum_response}')
        return sum_response
    else:
        return web_info

def parse_search_decision(llm_response):
    """
    解析LLM返回的判断是否需要搜索的JSON输出

    参数:
        llm_response (str): LLM的完整响应文本

    返回:
        dict: 包含search_required和reason的字典，如果解析失败则返回None
    """
    # 尝试从响应中提取JSON部分
    json_pattern =  r'\s*(\{.*?\})\s*'
    match = re.search(json_pattern, llm_response, re.DOTALL)

    if match:
        # 提取JSON字符串
        json_str = match.group(1)
        try:
            # 解析JSON
            json_str = json_str.replace('True', 'true').replace('False', 'false')
            result = json.loads(json_str)
            # 验证必要的字段存在
            if 'search_required' in result and 'reason' in result:
                return result
        except json.JSONDecodeError:
            print("JSON解析失败")
            return None
    else:
        # 尝试直接解析整个响应，以防LLM没有使用代码块
        try:
            # 只有当响应看起来像是纯JSON时才尝试
            if llm_response.strip().startswith('{') and llm_response.strip().endswith('}'):
                result = json.loads(llm_response)
                if 'search_required' in result and 'reason' in result:
                    return result
        except json.JSONDecodeError:
            pass

    return None
def determine_web_search(query,model='glm4'):
    #以下是判断依据，若满足任何一点，则需要使用网络请求。
    system_prompt='''
    请你根据用户的输入，判断是否需要网络搜索的帮助，来确保回答的准确性和时效性。
    如果用户的输入中出现"现在"、"今年"、"今天"等词汇，参考当前时间: %Y-%m-%d %H:%M。
    请你使用json格式输出判断结论和理由，其中"search_required"为True或者False；
    "reason"为简单的理由；"search_query"为搜索关键词。
    ## 判断依据
    1.时效性信息：查询是否涉及可能随时间变化的事实、数据、新闻或事件
    2.实时数据：查询是否涉及价格、天气、股票、体育比分等实时变化的数据
    3.专有名词或陌生名词：用户的输入中出现了，你难以理解的词汇。
    
    ## 输出规范
    {
      "search_required": boolean,
      "reason": "简明的理由",
      "search_query":["搜索词1", "搜索词2"]
    }
    '''
    system_prompt=datetime.now().strftime(system_prompt)
    history = [
        {'role': 'system', 'content': system_prompt},
        {'role': 'user', 'content': query},
    ]
    response: ChatResponse = chat(
        model=model,
        messages=history,
        options=generation_config
    )
    # print(response['message']['content'])
    result=parse_search_decision(response['message']['content'])
    return result


# user_input='我感觉王菲今年春晚唱的歌好好听呀'
# web_search_dict=determine_web_search(user_input)
# print(web_search_dict)
# if web_search_dict["search_required"]:
#     internet_info=get_internet_info(user_input, web_search_dict['search_query'])
#     print('提炼到的内容：')
#     print(internet_info)

# # 输出最相似的三条数据的索引
# print("相似度最大的三条数据的索引：", top_indices)
# print("对应的相似度值：", similarities[top_indices])








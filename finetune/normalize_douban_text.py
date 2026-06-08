import os
import json
import time

from ollama import chat
from ollama import ChatResponse


path1=r'douban/test.txt'
path2=r'douban/train.txt'
with open(path1,'r',encoding='utf-8') as fp:
    content=fp.readlines()

import os
import json
path1=r'douban/test.txt'
path2=r'douban/train.txt'
with open(path1,'r',encoding='utf-8') as fp:
    content=fp.readlines()

import re


def extract_answer_tags(text):
    # Pattern to match content between <answer> and </answer> tags
    pattern = r'<answer>(.*?)</answer>'

    # Find all matches with re.DOTALL to handle newlines
    matches = re.findall(pattern, text, re.DOTALL)

    return matches

data=dict()
for line in content:
    line=line.split('\t')[1:]
    key=' '.join(line[:-1])
    value=line[-1]
    if key in data.keys():
        data[key].append(value)
    else:
        data[key]=[value,]
print(len(data.keys()))
generation_config = {
    'temperature': 0.5,  # 创造性（0.1-2.0，>1更随机）
    'top_k': 20,  # 候选词范围（1-100）
    'top_p': 0.8,  # 核心采样率（0-1）
    'repeat_penalty': 1.2,  # 防重复系数（>1时惩罚重复）
    'num_ctx': 4096  # 上下文窗口长度
}

precessed_data=dict()
system_prompt="你需要为被给的文本添加中文标点符号。" \
"文本内容为豆瓣的聊天内容。你需要先整体理解文本的意思，并在合适的地方加入恰当的中文标点符号（如逗号、句号、问号、感叹号、冒号、分号等）。" \
"在不改变原文本意思和语气的基础上，修正句子中的语病以及错别字。需要注意，网络流行词汇不作为错别字。" \
"一步一步地思考。首先给出你的理由，然后给出答案。" \
"你需要使用<answer> </answer>标签呈现答案，方便我对输出的文本做进一步处理。" \
"示例：\n" \
"输入：我今天去商场买了一件衣服然后又去超市购物最后回家做饭\n" \
"输出：理由分析：\n" \
"1. 这段文本描述了一系列连续发生的事件：去商场、去超市、回家做饭。\n" \
"2. 每个事件之间应当用逗号分隔，表示动作的连贯性和先后顺序。\n" \
"3. 整个句子结束时需要添加句号，表示陈述句的结束。\n" \
"4. 文本中没有明显的语病或错别字需要修正。\n" \
"<answer>我今天去商场买了一件衣服，然后又去超市购物，最后回家做饭。</answer>\n"







history = [
    {'role': 'system', 'content': system_prompt},
]
n=0
for k,v in data.items():
    k=k.replace(' ','')
    k_history=history[:]
    k_history.append({'role': 'user', 'content': k})
    response: ChatResponse = chat(
        model='glm4',
        messages=k_history,
        options=generation_config
    )
    key=response['message']['content']
    key = extract_answer_tags(key)
    if len(key)==1:
        print(key[0])
    else:
        continue
    # print(key)
    # print('######')
    values=list()
    for i in v:
        i = i.replace(' ', '')
        i_history = history[:]
        i_history.append({'role': 'user', 'content': i})
        response: ChatResponse = chat(
        model='glm4',
        messages=i_history,
        options=generation_config
    )
        value = response['message']['content']
        value=extract_answer_tags(value)
        if len(value)==1:
            print(value[0])
            values.append(value[0])
        else:
            continue
        # print(value)
        # print('######')
    precessed_data[key[0]]=values
    n+=1
    print(n)
    if n%10==0:
        time.sleep(5)
    if n==50:
        break
with open('data.json', 'w', encoding='utf-8') as file:
    json.dump(precessed_data, file, ensure_ascii=False, indent=4)

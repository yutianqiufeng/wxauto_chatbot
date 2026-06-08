from ollama import chat

from .build_prompt import build_system_prompt
from .ceg import ceg_process
from .config import get_deepseek_client
from .internet import determine_web_search, get_internet_info

generation_config = {
    'temperature': 1.4,  # 创造性（0.1-2.0，>1更随机）
    # 'top_k': 40,  # 候选词范围（1-100）
    # 'top_p': 0.95,  # 核心采样率（0-1）
    # 'repeat_penalty': 1.2,  # 防重复系数（>1时惩罚重复）
    # 'num_ctx': 4096  # 上下文窗口长度
}


def chat_complete(query, history, model='glm4'):
    history.append({'role': 'user', 'content': query})
    if model == 'glm4':
        response = chat(
            model='glm4',
            messages=history,
            options=generation_config
        )
        content = response['message']['content']
        history.append({'role': 'assistant', 'content': content})
        return content, history
    if model == 'deepseek':
        client = get_deepseek_client()
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=history,
            stream=False,
        )
        history.append(
            {'role': 'assistant', 'content': response.choices[0].message.content}
        )
        return response.choices[0].message.content, history
    raise ValueError(f"Unsupported model: {model}")


def generate_web_search_prompt(user_input, web_search_dict):
    internet_info = get_internet_info(
        user_input,
        web_search_dict["search_query"],
        summary=True,
    )

    prompt=f'''
    ###用户的消息：
    {user_input}
    
    ###参考资料：
    {internet_info}
    '''
    return prompt


def chat_with_llm(user_input, history, model='glm4', web_search=True, ceg=True):
    if len(history) == 0:
        system_prompt = build_system_prompt()
        history = [
            {'role': 'system', 'content': system_prompt},
        ]
    if web_search:
        web_search_dict = determine_web_search(user_input)
        print(web_search_dict)
        if web_search_dict["search_required"]:
            prompt = generate_web_search_prompt(user_input, web_search_dict)
        else:
            prompt = user_input
    else:
        prompt = user_input
    response, history = chat_complete(prompt, history, model)
    if 'quit' in response:
        return 'quit', history
    response = response.split('\n')
    response = [x for x in response if x != '']
    response = '\n'.join(response)
    if ceg:
        response, history = ceg_process(user_input, response, history)
        response = response.split('\n')
        response = [x for x in response if x != '']
        response = '\n'.join(response)
        return response, history
    return response, history

import json
import re
from datetime import datetime

from .config import demo_data_path, get_deepseek_client


def ceg_process(user_input, generated_response, history):
    print(f'初步生成的信息：\n{generated_response}')
    time = datetime.now().strftime("%Y-%m-%d %H:%M")
    personal_info_path = demo_data_path('personal_memory.txt')
    schedule_path = demo_data_path('schedule_memory.txt')
    personal_info = personal_info_path.read_text(encoding='utf-8') if personal_info_path.exists() else ""
    schedule = schedule_path.read_text(encoding='utf-8') if schedule_path.exists() else ""
    ceg_system_prompt=f'''
        你是一位高情商的聊天专家，你正在通过聊天软件和一位真人聊天。现在，你需要评估并优化即将发送给消息，确保信息不会令人反感或显得突兀。
        你将基于以下四部分关键信息进行审核：
        1. 对方个人资料：包含性格特征、喜好、禁忌等个性化信息
        2. 对方日程安排：当前及近期的时间规划和活动安排
        3. 对方最近一条消息：需要回应的具体内容
        4. 待审核的回复消息：即将发送的内容
        请重点评估以下两个维度：
        1. 情境适配性：
           • 当前时间为: {time}
           • 根据时间点与对方行程交叉分析，准确判断对方当前所处的具体情境（如工作中、通勤、休息等）
           • 评估待发送消息是否符合对方当前情境，内容是否适合此时发送
        2. 个性化匹配度：
           • 分析待发消息是否充分考虑对方明确标注的喜好/禁忌话题
           • 评估消息语气、用词是否与对方性格特征相协调
           • 确认内容是否顾及对方当前生活状态（工作压力、健康状况、情绪波动等）
           • 检查回复是否自然衔接对方上一条消息，形成流畅对话
            
        '''
    ceg_system_prompt+='''
        输出规范：
        如果需要修改，输出修改后的内容；如果不需要修改，直接返回原信息的内容。
        ###输出的格式模板：
        ```json
        {
        "理由":"..."
        "内容":"..."
        }
        ```
    '''


    query=f'''
        根据以下给出的信息，判断待发送的消息是否需要修改。请你一步步思考问题，给出判断的理由和消息的内容。使用json格式输出。
        ##个人资料
        {personal_info}
        
        ##日程安排
        {schedule}
        
        ##对方最近一条消息
        {user_input}
        
        ##待审核的回复消息
        {generated_response}
        '''
    client = get_deepseek_client()
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {'role': 'system', 'content': ceg_system_prompt},
            {'role': 'user', 'content': query,}
        ],
        stream=False
    )

    json_match = re.search(r'```json\s*([\s\S]*?)\s*```', response.choices[0].message.content)
    data = {"内容": generated_response}
    if json_match:
        json_str = json_match.group(1)
        print(f"经过ceg处理，得到以下结果：{json_str}")
        data = json.loads(json_str)
    content = data["内容"]
    history.pop()
    history.append({'role': 'assistant', 'content': content})
    return content, history

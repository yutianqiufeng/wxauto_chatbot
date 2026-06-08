import json
import re
from datetime import datetime

from .config import demo_data_path, get_deepseek_client


def renew_memory(history):
    system_prompt = '''
你是一位精准信息提取专家，需要从以下聊天记录中识别并提取关于user角色的高价值信息。请以第三人称视角进行记录，并严格按照规定的JSON格式输出。

## 信息提取类别
1. **日程安排**：
   - 工作时间安排：上下班时间、会议日程、工作截止日期等
   - 个人活动安排：约会、聚会、旅行计划等
   - 待办事项：需要完成的任务、需要购买的物品等
   - 提醒事项：需要记住的重要日期、纪念日等
   → 必须以"日期时间-具体事项-地点(如有)"的格式记录
2. **个人特征**：
   - 偏好与喜好：喜欢的食物、饮品、音乐、电影、书籍、活动等
   - 生活状况：家庭关系、居住情况、健康状态、工作环境等
   - 性格特质：性格倾向、行为模式、交往方式等
   - 价值观念：人生观、重要原则、关注的议题等
   → 以简洁客观的陈述句记录

## 提取标准
- **确定性原则**：仅提取聊天中明确表达或强烈暗示的信息，不进行主观猜测或过度推断
- **去重整合**：相同主题的信息需整合为单一条目，避免重复
- **时间精确化**：所有时间信息须精确到具体日期，当前日期为%Y-%m-%d %H:%M


## 输出示例
```json
[
  {"类型":"日程安排","内容":"..."},
  {"类型":"个人信息","内容":"..."}
]
```

'''
    system_prompt=datetime.now().strftime(system_prompt)
    query='从以下聊天记录中提出有价值的内容，以json格式输出.\n聊天内容如下：\n'
    for i in history:
        if i['role']=='system':
            continue
        elif i['role']=='user':
            query+=f'user:{i["content"]}'
        elif i['role']=='assistant':
            query+=f'assistant:{i["content"]}'
    history = [
        {'role': 'system', 'content': system_prompt},
        {'role': 'user', 'content': query},
    ]
    client = get_deepseek_client()
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=history,
        stream=False
    )
    print('内容总结:'+response.choices[0].message.content)
    json_match = re.search(r'```json\s*([\s\S]*?)\s*```', response.choices[0].message.content)
    data = []
    if json_match:
        json_str = json_match.group(1)
        data = json.loads(json_str)
    with open(demo_data_path('personal_memory.txt'), 'a', encoding='utf-8') as fp:
        for i in data:
            if i['类型'] == '个人信息':
                fp.write(f"-{i['内容']}\n")
    with open(demo_data_path('schedule_memory.txt'), 'a', encoding='utf-8') as fp:
        for i in data:
            if i['类型'] == '日程安排':
                fp.write(f"{i['内容']}\n")

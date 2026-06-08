import json
import re
import os

emoji_pattern = r'\[.+?\]'
with open('wxauto/wechat_unicode.json', 'r', encoding='utf-8') as f:
    emoji_pair = json.load(f)
emoji_keys = emoji_pair.keys()
def replacement(match):
    match = match.group()
    if match in emoji_keys:
        return emoji_pair[match]
    else:
        return match


path='chat_data'
path_list=os.listdir(path)
loss=False
data=list()
pattern = r'[^!。?？！]$'


for file in path_list:
    if file=='chat.txt':
        loss=True
        with open(path + '/' + file, 'r', encoding='utf-8') as fp:
            data_h = fp.readlines()
        time_dict = dict()
        time = '   '
        role = '   '
        de_flag = False
        last_role = '   '

        for index, i in enumerate(data_h, 1):
            i = i[:-1].split('\t')
            if i[0] not in ('SYS', 'Recall', 'Time'):
                words = '  '
                if re.search(pattern, i[1]):
                    words = i[1] + '。'
                else:
                    words = i[1]

                if i[0] != role:
                    time_dict[time].append(words)
                    role = i[0]
                else:
                    if time_dict[time]:
                        time_dict[time][-1] = time_dict[time][-1] + words
                    else:
                        print(time_dict[time])
                        time_dict[time].append(words)
            elif i[0] == 'Time':
                _time = i[1].split(' ')[0]

                if _time not in time_dict.keys():
                    time = _time
                    role = '   '
                    time_dict[time] = []

        for index, i in enumerate(time_dict.keys(), 1):
            content = {"conversations": [{
                "role": "system",
                "content": "你叫小枫，你正在和同学聊天，你的回复要尽量简短，幽默。你要以平等的姿态聊天，不要以服务的姿态。绝对不允许说自己是人工智能助手。"
            }, ]}
            if len(time_dict[i]) < 10:
                continue
            if len(time_dict[i]) % 2 != 0:
                time_dict[i].pop()
            for j, w in enumerate(time_dict[i], 1):
                w = re.sub('\[动画表情\]', '', w)
                if w == '。':
                    content["conversations"].pop()
                    continue
                if j % 2 == 1:
                    content["conversations"].append({"role": "user", "content": w, "loss": True, })
                else:
                    content["conversations"].append({"role": "assistant", "content": w, "loss": loss, })
            data.append(content)
    elif file=='humony.txt':
        loss=False
        with open(path + '/' + file, 'r', encoding='GBK') as fp:
            data_h = fp.readlines()

        for ws in data_h:
            content = {"conversations": [ ]}
            ws=ws[:-1].split('_*!*_')
            for j,w in enumerate(ws,1):

                if j % 2 == 1:
                    content["conversations"].append({"role": "user", "content": w, "loss": loss, })
                else:
                    content["conversations"].append({"role": "assistant", "content": w, "loss": True, })
            data.append(content)
    else:
        loss=False
        with open(path + '/' + file, 'rt', encoding='utf-8') as fp:
            data_h = fp.readlines()
        content = {"conversations": [{
            "role": "system",
            "content": "你叫小枫，你正在和同学聊天，你的回复要尽量简短，幽默。你要以平等的姿态聊天，不要以服务的姿态。绝对不允许说自己是人工智能助手。"
        }, ]}
        for j, w in enumerate(data_h, 1):
            if re.search(emoji_pattern, w):
                w = re.sub(emoji_pattern, replacement, w)
            if j % 2 == 1:
                content["conversations"].append({"role": "user", "content": w, "loss": loss, })
            else:
                content["conversations"].append({"role": "assistant", "content": w, "loss": True, })
        data.append(content)
with open(f'data/data.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=4)
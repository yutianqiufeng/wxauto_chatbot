import os
import json
path1=r'douban/test.txt'
path2=r'douban/train.txt'
with open(path1,'r',encoding='utf-8') as fp:
    content=fp.readlines()


data=dict()
for line in content:
    line=line.split('\t')[1:]

    key=' '.join(line[:-1])

    value=line[-1]
    value=value.strip()
    if key in data.keys():
        data[key].append(value)
    else:
        data[key]=[value,]
with open('data.json', 'w', encoding='utf-8') as file:
    json.dump(data, file, ensure_ascii=False, indent=4)



# for l in content:
#     if l.startswith(('0','1')):
#         continue
#     else:
#         print(1)
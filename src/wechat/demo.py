# -*- coding: utf-8 -*-

import re
import io
import sys
import time
from pathlib import Path

from wxauto import WeChat

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from chatbot_core.run import chat_with_llm

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', write_through=True)
sys.stdin = io.TextIOWrapper(sys.stdin.buffer, encoding='utf-8')

DEFAULT_SESSION = '文件传输助手'
DEFAULT_MODEL = 'deepseek'

wx_bot = WeChat()
wx_bot.ChatWith(DEFAULT_SESSION)
historys = {'default': []}

while True:
    if wx_bot.CheckNewMessage():
        print('***********************')
        new_messages = wx_bot.GetAllNewMessage()
        for session, messages in new_messages.items():
            print(f"来自 {session} 的新消息：")
            q = '###!'
            for msg in messages:
                if q == '###!':
                    q = msg[1]
                    if not q.endswith('。'):
                        q = q + '。'
                else:
                    q = q + msg[1]
                    if not q.endswith('。'):
                        q = q + '。'
            print(q)
            history = []
            if session in set(historys.keys()):
                history = historys[session]
            else:
                history = []
                historys[session] = history
            response, history = chat_with_llm(
                q,
                history=history,
                model=DEFAULT_MODEL,
                web_search=False,
                ceg=False,
            )
            historys[session] = history
            print(history)
            print('回复:' + response)
            response = re.split('[。\?？\n]', response)
            for i in response:
                if i.strip():
                    wx_bot.SendMsg(i, session)
            wx_bot.ChatWith(DEFAULT_SESSION)
    time.sleep(10)

import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', write_through=True)
sys.stdin = io.TextIOWrapper(sys.stdin.buffer, encoding='utf-8')
from chatbot_core.memory import renew_memory
from chatbot_core.run import chat_with_llm

DEFAULT_MODEL = 'deepseek'
ENABLE_CEG = True
ENABLE_WEB_SEARCH = True


history = []
while True:
    user_input = input('User: ')
    if user_input == 'quit':
        break
    response, history = chat_with_llm(
        user_input,
        history=history,
        model=DEFAULT_MODEL,
        ceg=ENABLE_CEG,
        web_search=ENABLE_WEB_SEARCH,
    )
    print(f'Assistant: {response}')
    if response == 'quit':
        break
renew_memory(history)


from collections import deque

chat_history = deque(maxlen=10)

def store_chat(query, response):
    chat_history.append({
        "query": query,
        "response": response
    })

def get_history():
    return list(chat_history)

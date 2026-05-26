import json
import os

CHAT_FILE = "data/chat_history.json"

def load_chat():
    if os.path.exists(CHAT_FILE):
        try:
            with open(CHAT_FILE, "r") as file:
                return json.load(file)
        except:
            return []
    return []

def save_chat(messages):
    with open(CHAT_FILE, "w") as file:
         json.dump(messages, file, indent=4)
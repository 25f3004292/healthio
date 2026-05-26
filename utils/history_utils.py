import json
import os
from datetime import datetime

FILE_PATH = "data/history.json"

# -------------------------
# LOAD HISTORY
# -------------------------
def load_history():

    if not os.path.exists(FILE_PATH):
        return []

    with open(FILE_PATH, "r") as file:
        return json.load(file)

# -------------------------
# SAVE HISTORY
# -------------------------
def save_history(new_data):

    # Create data folder if missing
    os.makedirs("data", exist_ok=True)

    history = load_history()

    # Add timestamp
    new_data["timestamp"] = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    history.append(new_data)

    with open(FILE_PATH, "w") as file:
        json.dump(history, file, indent=4)
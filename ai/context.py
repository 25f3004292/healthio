import json
import os

# -------------------------
# PROFILE
# -------------------------
PROFILE_FILE = "data/profile.json"

def load_profile():

    if os.path.exists(PROFILE_FILE):

        with open(PROFILE_FILE, "r") as file:
            return json.load(file)

    return {}

# -------------------------
# HISTORY
# -------------------------
HISTORY_FILE = "data/history.json"

def load_history():

    if os.path.exists(HISTORY_FILE):

        with open(HISTORY_FILE, "r") as file:
            return json.load(file)

    return []
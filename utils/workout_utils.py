import json
from datetime import datetime

FILE = "data/workout_history.json"

def save_workout(workout, calories):

    data = {
        "time": str(datetime.now()),
        "calories": calories,
        "workout": workout
    }

    try:
        with open(FILE,"r") as f:
            history = json.load(f)

    except:
        history = []

    history.append(data)

    with open(FILE,"w") as f:
        json.dump(history,f,indent=4)

COMPLETED_FILE = "data/completed_workouts.json"


def save_completed_workout(workout, calories):

    data = {
        "workout": workout,
        "calories": calories
    }

    try:
        with open(COMPLETED_FILE,"r") as f:
            history = json.load(f)

    except:
        history = []

    history.append(data)

    with open(COMPLETED_FILE,"w") as f:
        json.dump(history,f,indent=4)
import json

FILE = "data/user_stats.json"

def load_stats():

    try:
        with open(FILE,"r") as f:
            return json.load(f)

    except:
        return {
            "streak": 0,
            "total_workouts": 0,
            "level": "Beginner"
        }

def update_stats():

    stats = load_stats()

    stats["streak"] += 1
    stats["total_workouts"] += 1

    if stats["total_workouts"] > 15:
        stats["level"] = "Intermediate"

    if stats["total_workouts"] > 40:
        stats["level"] = "Advanced"

    with open(FILE,"w") as f:
        json.dump(stats,f,indent=4)
import random

from ai.llm import extract_json, generate
from utils.progress_utils import load_stats

# ---------------- WORKOUT GENERATOR ----------------

def generate_workout(
    goal,
    level,
    location,
    duration,
    rest,
    username=None
):

    # Load stats inside function with username scope
    # Falls back to empty dict if no username provided
    stats = load_stats()

    prompt = f"""
    Generate a workout plan.

    Goal: {goal}
    Experience Level: {level}
    Workout Location: {location}
    Workout Duration: {duration} minutes

    User Stats:
    - Streak: {stats.get("streak", 0)}
    - Total Workouts: {stats.get("total_workouts", 0)}
    - Fitness Level: {stats.get("level", "Beginner")}

    IMPORTANT:
    - Return ONLY a valid JSON array
    - Do NOT add markdown
    - Do NOT add explanations
    - Give ONLY exercise names

    Example:

    [
      {{
        "name": "Push Ups"
      }},
      {{
        "name": "Squats"
      }}
    ]

    Generate 7-8 exercises.
    """

    try:

        # ---------------- AI RESPONSE ----------------

        workout = extract_json(generate(prompt, max_tokens=1024))
        if not isinstance(workout, list):
            raise ValueError("Expected a list of exercises")

        # ---------------- DYNAMIC DURATION SYSTEM ----------------

        total_seconds = duration * 60

        used_time = 0

        final_workout = []

        for exercise in workout:

            # Random exercise duration between 60-90 sec
            exercise_time = random.randint(60, 90)

            # Use user-selected rest
            rest_time = rest

            # Stop if duration exceeded
            if used_time + exercise_time + rest_time > total_seconds:
                break

            # Random calories
            calories = round(random.uniform(8, 20), 1)

            # Exercise name
            name = exercise.get("name", "Exercise")

            # Final formatted workout
            final_workout.append({
                "name": name,
                "time": exercise_time,
                "cal": calories,
                "rest": rest_time,
                "youtube": f"https://www.youtube.com/results?search_query={name.replace(' ', '+')}+exercise"
            })

            used_time += exercise_time + rest_time

        # ---------------- FALLBACK IF EMPTY ----------------

        if len(final_workout) == 0:
            final_workout.append({
                "name": "Jumping Jacks",
                "time": 60,
                "cal": 15,
                "rest": rest,
                "youtube": "https://www.youtube.com/results?search_query=Jumping+Jacks+exercise"
            })

        return final_workout

    except Exception as e:

        print("Workout Generation Error:", e)

        return [
            {
                "name": "Jumping Jacks",
                "time": 60,
                "cal": 15,
                "rest": rest,
                "youtube": "https://www.youtube.com/results?search_query=Jumping+Jacks+exercise"
            }
        ]
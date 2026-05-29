import os
import json
from google import genai
from dotenv import load_dotenv
from utils.progress_utils import load_stats

stats = load_stats()
load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

def generate_workout(
    goal,
    level,
    location,
    duration,
    rest
):

    prompt = f"""
    Generate a workout plan.

    Goal: {goal}
    Experience Level: {level}
    Workout Location: {location}
    Workout Duration: {duration} minutes
    Rest Time: {rest} seconds
    User Streak: {stats["streak"]}
    Total Workouts: {stats["total_workouts"]}
    Current Fitness Level: {stats["level"]}

    Return ONLY a valid Python list format.

    Example:

    [
      {{
        "name":"Push Ups",
        "time":40,
        "cal":30,
        "rest":30
      }}
    ]

    Create 5-8 exercises.
    """

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    text = response.text.strip()

    # safer parsing
    text = text.replace("```python", "")
    text = text.replace("```", "")

    try:
        workout = eval(text)
        return workout

    except:
        return [
            {
                "name":"Jumping Jacks",
                "time":30,
                "cal":20,
                "rest":30
            }
        ]
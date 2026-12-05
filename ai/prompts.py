def build_health_prompt(user_message, profile=None, history=None):
    """Build the personalised chat prompt. `history` is optional recent activity."""
    profile = profile or {}
    recent_history = (history or [])[-3:]

    return f"""
User profile:
- Name: {profile.get('name', 'Unknown')}
- Age: {profile.get('age', 'Unknown')}
- Gender: {profile.get('gender', 'Unknown')}
- Height: {profile.get('height', 'Unknown')}
- Weight: {profile.get('weight', 'Unknown')}
- Goal: {profile.get('goal', 'Not set')}
- Activity level: {profile.get('activity_level', 'Unknown')}

Recent health activity in the app:
{recent_history if recent_history else 'None yet'}

User question:
{user_message}

Answer with personalised, practical advice for this user:
- concise, beginner-friendly, bullet points where possible
- use the profile above when it changes the answer
- if the question needs a doctor (pain, symptoms, medication), say so clearly
"""

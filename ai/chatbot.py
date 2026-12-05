from ai.llm import AIError, generate


def get_ai_response(prompt):
    """Chat reply as markdown. Never raises: errors come back as a readable message."""
    try:
        return generate(prompt)
    except AIError as e:
        return f"⚠️ {e}"

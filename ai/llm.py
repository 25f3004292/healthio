"""
Single entry point for every AI call in Health.io.

Provider selection (first match wins):
  1. Claude  - when ANTHROPIC_API_KEY is set (env, .env or st.secrets)
  2. Gemini  - when GEMINI_API_KEY is set
Set HEALTHIO_PROVIDER=claude|gemini to force one.

All pages call `generate(prompt, image=None)` and get plain text back, so
swapping providers never touches page code.
"""

import base64
import io
import json
import os
import re

from dotenv import load_dotenv

load_dotenv()

CLAUDE_MODEL = os.getenv("HEALTHIO_CLAUDE_MODEL", "claude-opus-5-5")
GEMINI_MODEL = os.getenv("HEALTHIO_GEMINI_MODEL", "gemini-2.5-flash")

SYSTEM_PROMPT = (
    "You are Health.io, a friendly wellness assistant for fitness, nutrition and "
    "everyday skincare. You give practical, evidence-based, beginner-friendly "
    "guidance. You are not a doctor: never diagnose disease, and recommend seeing "
    "a qualified professional for anything persistent, painful or worsening."
)


class AIError(RuntimeError):
    """Raised with a user-readable message when the AI call cannot be made."""


# -------------------------
# CONFIG
# -------------------------
def _secret(name):
    value = os.getenv(name)
    if value:
        return value
    try:
        import streamlit as st
        return st.secrets.get(name)
    except Exception:
        return None


def active_provider():
    forced = (_secret("HEALTHIO_PROVIDER") or "").lower()
    if forced in ("claude", "gemini"):
        return forced
    if _secret("ANTHROPIC_API_KEY"):
        return "claude"
    if _secret("GEMINI_API_KEY"):
        return "gemini"
    return None


def provider_label():
    return {
        "claude": f"Claude ({CLAUDE_MODEL})",
        "gemini": f"Gemini ({GEMINI_MODEL})",
    }.get(active_provider(), "No AI provider configured")


# -------------------------
# IMAGE HELPERS
# -------------------------
def _image_to_jpeg_bytes(image, max_side=1568):
    """Resize (keeps tokens and upload size down) and encode as JPEG."""
    img = image.convert("RGB")
    img.thumbnail((max_side, max_side))
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=90)
    return buf.getvalue()


# -------------------------
# PROVIDERS
# -------------------------
_clients = {}


def _claude(prompt, image, max_tokens):
    try:
        import anthropic
    except ImportError as e:
        raise AIError("The `anthropic` package is not installed. Run `pip install -r requirements.txt`.") from e

    client = _clients.get("claude")
    if client is None:
        client = anthropic.Anthropic(api_key=_secret("ANTHROPIC_API_KEY"))
        _clients["claude"] = client

    content = []
    if image is not None:
        data = base64.standard_b64encode(_image_to_jpeg_bytes(image)).decode("utf-8")
        content.append({
            "type": "image",
            "source": {"type": "base64", "media_type": "image/jpeg", "data": data},
        })
    content.append({"type": "text", "text": prompt})

    try:
        response = client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=max_tokens,
            system=SYSTEM_PROMPT,
            output_config={"effort": "medium"},
            messages=[{"role": "user", "content": content}],
        )
    except anthropic.AuthenticationError as e:
        raise AIError("Your ANTHROPIC_API_KEY was rejected. Check the key in .env.") from e
    except anthropic.RateLimitError as e:
        raise AIError("Claude is rate-limiting requests right now. Try again in a minute.") from e
    except anthropic.APIConnectionError as e:
        raise AIError("Could not reach the Claude API. Check your internet connection.") from e
    except anthropic.APIStatusError as e:
        raise AIError(f"Claude API error ({e.status_code}): {e.message}") from e

    if response.stop_reason == "refusal":
        raise AIError("The AI declined this request. Try rephrasing or using a different image.")

    return "".join(b.text for b in response.content if b.type == "text").strip()


def _gemini(prompt, image, max_tokens):
    from google import genai
    from google.genai import types

    client = _clients.get("gemini")
    if client is None:
        client = genai.Client(api_key=_secret("GEMINI_API_KEY"))
        _clients["gemini"] = client

    contents = [prompt]
    if image is not None:
        contents = [
            types.Part.from_bytes(data=_image_to_jpeg_bytes(image), mime_type="image/jpeg"),
            prompt,
        ]
    try:
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                max_output_tokens=max_tokens,
            ),
        )
    except Exception as e:
        raise AIError(f"Gemini API error: {e}") from e
    return (response.text or "").strip()


# -------------------------
# PUBLIC API
# -------------------------
def generate(prompt, image=None, max_tokens=4096):
    """Return the model's text reply. Raises AIError with a readable message."""
    provider = active_provider()
    if provider == "claude":
        return _claude(prompt, image, max_tokens)
    if provider == "gemini":
        return _gemini(prompt, image, max_tokens)
    raise AIError(
        "No AI key found. Add ANTHROPIC_API_KEY (or GEMINI_API_KEY) to your .env file "
        "- see .env.example."
    )


def extract_json(text):
    """Pull the first JSON object/array out of a model reply (handles ``` fences)."""
    cleaned = re.sub(r"```(?:json|python)?", "", text).strip()
    pairs = sorted(
        (("{", "}"), ("[", "]")),
        key=lambda p: cleaned.find(p[0]) if cleaned.find(p[0]) != -1 else len(cleaned),
    )
    for opener, closer in pairs:
        start, end = cleaned.find(opener), cleaned.rfind(closer)
        if start != -1 and end > start:
            try:
                return json.loads(cleaned[start:end + 1])
            except json.JSONDecodeError:
                continue
    raise ValueError("No valid JSON found in AI response")

"""
app/services/gemini_service.py

Single integration point with Google Gemini API.
Keeping all logic here means routers stay simple,
and swapping providers only touches this file.
"""
import json
import re
import os
import base64
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()  # Load environment variables from .env files

from app.config import settings

# Configure Gemini API using the environment variable
api_key = os.getenv("GEMINI_API_KEY")
if api_key:
    genai.configure(api_key=api_key)


def invoke_text(
    system: str,
    messages: list[dict],
    model_id: str | None = None,
    max_tokens: int | None = None,
) -> str:
    """messages: [{"role": "user"|"assistant", "content": "..."}]"""
    model_id = model_id or getattr(settings, "GEMINI_TEXT_MODEL_ID", "gemini-2.0-flash")

    try:
        model = genai.GenerativeModel(
            model_name=model_id,
            system_instruction=system,
        )

        gemini_messages = []
        for m in messages:
            role = "model" if m["role"] == "assistant" else "user"
            gemini_messages.append({"role": role, "parts": [m["content"]]})

        generation_config = genai.types.GenerationConfig(
            max_output_tokens=max_tokens or getattr(settings, "MAX_TOKENS", 2048),
            temperature=0.7,
        )

        response = model.generate_content(
            contents=gemini_messages,
            generation_config=generation_config,
        )

        try:
            return response.text
        except ValueError:
            return '{"error": "Content blocked by Gemini safety settings."}'
    except Exception as exc:
        return f'Temporary AI service issue: {exc}'


def invoke_vision(image_base64: str, media_type: str, question: str, model_id: str | None = None) -> str:
    """Handles multimodal image input using Gemini Vision capabilities."""
    model_id = model_id or getattr(settings, "GEMINI_VISION_MODEL_ID", "gemini-2.0-flash")

    try:
        model = genai.GenerativeModel(model_name=model_id)

        image_part = {
            "mime_type": media_type,
            "data": base64.b64decode(image_base64),
        }

        generation_config = genai.types.GenerationConfig(
            max_output_tokens=getattr(settings, "MAX_TOKENS", 2048)
        )

        response = model.generate_content(
            contents=[image_part, question],
            generation_config=generation_config,
        )

        try:
            return response.text
        except ValueError:
            return '{"error": "Image or prompt blocked by Gemini safety settings."}'
    except Exception as exc:
        return f'Temporary AI service issue: {exc}'


def _strip_json_fence(raw: str) -> str:
    raw = raw.strip()
    fence = re.match(r"^```(?:json)?\s*(.*?)\s*```$", raw, re.DOTALL | re.IGNORECASE)
    return fence.group(1).strip() if fence else raw


def _balanced_json_candidates(raw: str):
    starts = {"{": "}", "[": "]"}
    for start_index, char in enumerate(raw):
        if char not in starts:
            continue

        stack = [starts[char]]
        in_string = False
        escaped = False

        for index in range(start_index + 1, len(raw)):
            current = raw[index]

            if in_string:
                if escaped:
                    escaped = False
                elif current == "\\":
                    escaped = True
                elif current == '"':
                    in_string = False
                continue

            if current == '"':
                in_string = True
            elif current in starts:
                stack.append(starts[current])
            elif stack and current == stack[-1]:
                stack.pop()
                if not stack:
                    yield raw[start_index:index + 1]
                    break


def safe_json(raw: str) -> dict:
    """Strip markdown/preamble and parse the first valid JSON object robustly."""
    raw = _strip_json_fence(raw)

    try:
        parsed = json.loads(raw)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass

    decoder = json.JSONDecoder()
    for candidate in _balanced_json_candidates(raw):
        try:
            parsed = decoder.decode(candidate)
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            continue

    preview = raw[:300].replace("\n", " ")
    raise ValueError(f"AI response was not valid JSON: {preview}")
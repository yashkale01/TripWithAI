"""
app/services/bedrock_service.py

Single integration point with AWS Bedrock Runtime.
Keeping all boto3 / model-payload logic here means routers stay simple,
and swapping providers (e.g. moving off Bedrock later) only touches this file.
"""
import json
import re
import boto3
import os
from botocore.config import Config as BotoConfig
from dotenv import load_dotenv

load_dotenv()  # Load environment variables from .env files

from app.config import settings

_session = boto3.session.Session(
    region_name=os.getenv("AWS_REGION"),
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID") or None,
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY") or None,
)

_bedrock = _session.client(
    "bedrock-runtime",
    config=BotoConfig(retries={"max_attempts": 3, "mode": "standard"}),
)


def _is_anthropic(model_id: str) -> bool:
    return model_id.startswith("anthropic.")


def _is_amazon_titan(model_id: str) -> bool:
    return model_id.startswith("amazon.titan")


def _is_amazon(model_id: str) -> bool:
    return model_id.startswith("amazon.")


def _is_llama(model_id: str) -> bool:
    return model_id.startswith("meta.llama")


def _build_payload(model_id: str, system: str, messages: list[dict], max_tokens: int):
    """messages: [{"role": "user"|"assistant", "content": "..."}]"""
    if _is_anthropic(model_id):
        return {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": max_tokens,
            "system": system,
            "messages": [{"role": m["role"], "content": m["content"]} for m in messages],
        }
    if _is_amazon_titan(model_id):
        prompt = system + "\n\n" + "\n".join(f"{m['role']}: {m['content']}" for m in messages)
        return {
            "inputText": prompt,
            "textGenerationConfig": {"maxTokenCount": max_tokens, "temperature": 0.7},
        }
    if _is_amazon(model_id):
        prompt = system + "\n\n" + "\n".join(f"{m['role']}: {m['content']}" for m in messages)
        return {
            "messages": [
                {"role": "user", "content": [{"text": prompt}]}
            ]
        }
    if _is_llama(model_id):
        prompt = f"<|system|>{system}<|end|>" + "".join(
            f"<|{m['role']}|>{m['content']}<|end|>" for m in messages
        )
        return {"prompt": prompt, "max_gen_len": max_tokens, "temperature": 0.7}
    raise ValueError(f"Unsupported model id: {model_id}")


def _extract_text(model_id: str, raw_body: dict) -> str:
    if _is_anthropic(model_id):
        return "".join(b.get("text", "") for b in raw_body.get("content", []))
    if _is_amazon_titan(model_id):
        return raw_body.get("results", [{}])[0].get("outputText", "")
    if _is_amazon(model_id):
        content = raw_body.get("output", {}).get("message", {}).get("content", [])
        return "".join(item.get("text", "") for item in content)
    if _is_llama(model_id):
        return raw_body.get("generation", "")
    return ""


def invoke_text(
    system: str,
    messages: list[dict],
    model_id: str | None = None,
    max_tokens: int | None = None,
) -> str:
    model_id = model_id or settings.BEDROCK_TEXT_MODEL_ID
    payload = _build_payload(model_id, system, messages, max_tokens or settings.MAX_TOKENS)

    response = _bedrock.invoke_model(
        modelId=model_id,
        body=json.dumps(payload),
        contentType="application/json",
        accept="application/json",
    )
    body = json.loads(response["body"].read())
    return _extract_text(model_id, body)


def invoke_vision(image_base64: str, media_type: str, question: str, model_id: str | None = None) -> str:
    """Only Anthropic models on Bedrock support multimodal image input currently."""
    model_id = model_id or settings.BEDROCK_VISION_MODEL_ID
    payload = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": settings.MAX_TOKENS,
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {"type": "base64", "media_type": media_type, "data": image_base64},
                    },
                    {"type": "text", "text": question},
                ],
            }
        ],
    }
    response = _bedrock.invoke_model(
        modelId=model_id,
        body=json.dumps(payload),
        contentType="application/json",
        accept="application/json",
    )
    body = json.loads(response["body"].read())
    return _extract_text(model_id, body)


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

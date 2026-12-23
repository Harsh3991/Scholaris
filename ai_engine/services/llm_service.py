import json
import logging
import re
from functools import lru_cache

import httpx
from google import genai
from google.genai import errors, types

from ai_engine import config

logger = logging.getLogger(__name__)
_API_KEY_PATTERN = re.compile(r"AIza[0-9A-Za-z_-]{20,}")


class LLMError(Exception):
    pass


def _safe_diagnostic_value(value: object, *sensitive_values: str) -> str:
    text = str(value or "")

    for sensitive_value in (config.GEMINI_API_KEY, *sensitive_values):
        if sensitive_value:
            text = text.replace(sensitive_value, "[redacted]")

    text = _API_KEY_PATTERN.sub("[redacted API key]", text)
    return " ".join(text.split())[:500] or "No provider reason provided"


@lru_cache(maxsize=1)
def _client() -> genai.Client:
    if not config.is_set(config.GEMINI_API_KEY):
        raise LLMError("Gemini API key is not configured")

    return genai.Client(
        api_key=config.GEMINI_API_KEY,
        http_options=types.HttpOptions(
            timeout=config.LLM_TIMEOUT_S * 1000
        ),
    )


def _message(code: int) -> str:
    if code == 429:
        return "Gemini rate limit reached. Please try again shortly."

    if code in (401, 403):
        return "Gemini API key is invalid or not authorised."

    return "Gemini request failed. Please try again later."


def generate(
    prompt: str,
    system: str = "",
    json_output: bool = False,
    temperature: float = 0.2
) -> str:
    cfg = types.GenerateContentConfig(
        system_instruction=system or None,
        temperature=temperature,
        response_mime_type="application/json" if json_output else None,
    )

    try:
        response = _client().models.generate_content(
            model=config.GEMINI_MODEL,
            contents=prompt,
            config=cfg
        )

    except errors.APIError as e:
        if e.code not in (401, 403, 429):
            logger.error(
                "Gemini API request failed (HTTP status %s; provider status %s): %s",
                e.code,
                _safe_diagnostic_value(e.status, prompt, system),
                _safe_diagnostic_value(e.message, prompt, system),
            )
        raise LLMError(_message(e.code)) from e

    except httpx.TimeoutException as e:
        raise LLMError("Gemini request timed out") from e

    return response.text or ""


def generate_json(prompt: str, system: str = "") -> dict:
    try:
        data = json.loads(
            generate(prompt, system, json_output=True)
        )

    except json.JSONDecodeError as e:
        raise LLMError(
            "AI model returned malformed output"
        ) from e

    if not isinstance(data, dict):
        raise LLMError("AI model returned malformed output")

    return data
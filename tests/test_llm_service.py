import importlib
from types import SimpleNamespace

import pytest
from google.genai import errors

from ai_engine import config
from ai_engine.services import llm_service


def test_config_uses_gemini_model_environment_override(monkeypatch):
    original_model = config.GEMINI_MODEL
    monkeypatch.setenv("GEMINI_MODEL", "gemini-custom")

    try:
        importlib.reload(config)
        assert config.GEMINI_MODEL == "gemini-custom"
    finally:
        config.GEMINI_MODEL = original_model


def test_generate_logs_safe_provider_diagnostics(monkeypatch, caplog):
    prompt = "private user prompt"
    system = "private system instruction"
    api_key = "AIzaSyDUMMYKEY0123456789abcdefghijk"
    provider_message = (
        f"Invalid request for {prompt}; {system}; key={api_key}; "
        "provider reason: model is temporarily unavailable"
    )
    api_error = errors.APIError(
        503,
        {
            "error": {
                "status": "UNAVAILABLE",
                "message": provider_message,
            }
        },
    )

    def fail_generate_content(**kwargs):
        raise api_error

    monkeypatch.setattr(config, "GEMINI_API_KEY", api_key)
    monkeypatch.setattr(
        llm_service,
        "_client",
        lambda: SimpleNamespace(
            models=SimpleNamespace(
                generate_content=fail_generate_content,
            )
        ),
    )

    with (
        caplog.at_level("ERROR", logger=llm_service.__name__),
        pytest.raises(llm_service.LLMError) as exc_info,
    ):
        llm_service.generate(prompt, system)

    diagnostic = caplog.text
    assert "HTTP status 503" in diagnostic
    assert "UNAVAILABLE" in diagnostic
    assert "model is temporarily unavailable" in diagnostic
    assert prompt not in diagnostic
    assert system not in diagnostic
    assert api_key not in diagnostic
    assert "Gemini request failed. Please try again later." == str(
        exc_info.value
    )
    assert provider_message not in str(exc_info.value)


@pytest.mark.parametrize(
    ("code", "expected"),
    [
        (429, "Gemini rate limit reached. Please try again shortly."),
        (401, "Gemini API key is invalid or not authorised."),
        (403, "Gemini API key is invalid or not authorised."),
    ],
)
def test_generate_keeps_user_messages_for_known_statuses(
    monkeypatch, caplog, code, expected
):
    api_error = errors.APIError(
        code,
        {"error": {"status": "PROVIDER_ERROR", "message": "provider details"}},
    )

    def fail_generate_content(**kwargs):
        raise api_error

    monkeypatch.setattr(
        llm_service,
        "_client",
        lambda: SimpleNamespace(
            models=SimpleNamespace(
                generate_content=fail_generate_content,
            )
        ),
    )

    with (
        caplog.at_level("ERROR", logger=llm_service.__name__),
        pytest.raises(llm_service.LLMError) as exc_info,
    ):
        llm_service.generate("prompt")

    assert str(exc_info.value) == expected
    assert caplog.text == ""

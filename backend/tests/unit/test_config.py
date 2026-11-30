import pytest

from app.core.config import LLMBackend, Settings, STTBackend


def test_providers_are_selected_by_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("STT_BACKEND", "openai")
    monkeypatch.setenv("LLM_BACKEND", "fake")
    monkeypatch.setenv("ENVIRONMENT", "production")
    s = Settings(_env_file=None)
    assert s.stt_backend is STTBackend.OPENAI
    assert s.llm_backend is LLMBackend.FAKE
    assert s.is_production


def test_guest_quota_is_lower_than_user_quota() -> None:
    s = Settings(_env_file=None)
    assert s.guest_daily_eval_quota < s.daily_eval_quota

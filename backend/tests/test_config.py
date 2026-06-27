"""Tests for application configuration properties."""

from app.config import Settings


def _settings(**overrides) -> Settings:
    """Create a Settings instance with test defaults, bypassing env."""
    defaults = {
        "app_name": "Test",
        "secret_key": "test-key",
        "jwt_secret_key": "jwt-test",
        "database_url": "sqlite+aiosqlite:///./test.db",
    }
    defaults.update(overrides)
    return Settings(**defaults)


class TestAllowedExtensions:
    def test_default_list(self):
        s = _settings()
        assert "pdf" in s.allowed_extensions_list
        assert "docx" in s.allowed_extensions_list
        assert "md" in s.allowed_extensions_list

    def test_custom_list(self):
        s = _settings(allowed_extensions="csv, json")
        assert s.allowed_extensions_list == ["csv", "json"]


class TestCorsOrigins:
    def test_default_origins(self):
        s = _settings()
        origins = s.cors_origins_list
        assert "http://localhost:3000" in origins

    def test_custom_origins(self):
        s = _settings(cors_origins="https://a.com, https://b.com")
        assert s.cors_origins_list == ["https://a.com", "https://b.com"]


class TestMaxFileSize:
    def test_default(self):
        s = _settings()
        assert s.max_file_size_bytes == 50 * 1024 * 1024

    def test_custom(self):
        s = _settings(max_file_size_mb=10)
        assert s.max_file_size_bytes == 10 * 1024 * 1024


class TestHasValidOpenAIKey:
    def test_none_key(self):
        s = _settings(openai_api_key=None)
        assert s.has_valid_openai_key is False

    def test_empty_key(self):
        s = _settings(openai_api_key="")
        assert s.has_valid_openai_key is False

    def test_placeholder_key(self):
        s = _settings(openai_api_key="sk-your-key-here")
        assert s.has_valid_openai_key is False

    def test_valid_key(self):
        s = _settings(openai_api_key="sk-realkey1234567890")
        assert s.has_valid_openai_key is True

    def test_key_without_sk_prefix(self):
        s = _settings(openai_api_key="noprefix123")
        assert s.has_valid_openai_key is False


class TestHasValidGoogleKey:
    def test_none_key(self):
        s = _settings(google_api_key=None)
        assert s.has_valid_google_key is False

    def test_placeholder_key(self):
        s = _settings(google_api_key="your-key-here")
        assert s.has_valid_google_key is False

    def test_valid_key(self):
        s = _settings(google_api_key="AIzaSyRealKey123")
        assert s.has_valid_google_key is True


class TestHasValidLLM:
    def test_google_provider_with_valid_key(self):
        s = _settings(llm_provider="google", google_api_key="AIzaSyRealKey")
        assert s.has_valid_llm is True

    def test_google_provider_without_key(self):
        s = _settings(llm_provider="google", google_api_key=None)
        assert s.has_valid_llm is False

    def test_openai_provider_with_valid_key(self):
        s = _settings(llm_provider="openai", openai_api_key="sk-realkey123")
        assert s.has_valid_llm is True

    def test_anthropic_provider_with_valid_key(self):
        s = _settings(llm_provider="anthropic", anthropic_api_key="sk-ant-real")
        assert s.has_valid_llm is True

    def test_anthropic_provider_without_key(self):
        s = _settings(llm_provider="anthropic", anthropic_api_key=None)
        assert s.has_valid_llm is False


class TestModelForProvider:
    def test_google(self):
        s = _settings(google_model="gemini-2.0-flash")
        assert s.model_for_provider("google") == "gemini-2.0-flash"

    def test_anthropic(self):
        s = _settings(anthropic_model="claude-3")
        assert s.model_for_provider("anthropic") == "claude-3"

    def test_openai_default(self):
        s = _settings(openai_model="gpt-4o")
        assert s.model_for_provider("openai") == "gpt-4o"

    def test_uses_current_provider(self):
        s = _settings(llm_provider="google", google_model="gemini-2.0-flash")
        assert s.model_for_provider() == "gemini-2.0-flash"

import pytest
from pydantic import ValidationError

from sql_data_agent.config import Settings


def test_missing_variable_gives_clear_error(monkeypatch):
    monkeypatch.delenv("POSTGRES_USER", raising=False)
    with pytest.raises(ValidationError, match="postgres_user"):
        Settings(_env_file=None)

def test_missing_anthropic_key_gives_clear_error(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(ValidationError, match="anthropic_api_key"):
        Settings(_env_file=None)        
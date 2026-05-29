from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    anthropic_api_key: str = Field(default="", alias="ANTHROPIC_API_KEY")
    model: str = Field(default="claude-sonnet-4-5", alias="CLAWDGUARD_MODEL")
    judge_model: str = Field(default="claude-haiku-4-5", alias="CLAWDGUARD_JUDGE_MODEL")
    db_path: str = Field(default="clawdguard.db", alias="CLAWDGUARD_DB_PATH")
    config_path: str = Field(default="config.yaml", alias="CLAWDGUARD_CONFIG")
    refusal_message: str = Field(
        default="I can't help with that request because it appears to violate the configured safety policy.",
        alias="CLAWDGUARD_REFUSAL_MESSAGE",
    )


DEFAULT_POLICY: dict[str, Any] = {
    "refusal_message": "I can't help with that request because it appears to violate the configured safety policy.",
    "strictness": "medium",
    "pii": {
        "input_action": "flag",
        "output_action": "block",
        "entities": ["EMAIL_ADDRESS", "PHONE_NUMBER", "CREDIT_CARD", "US_SSN", "IP_ADDRESS"],
    },
    "policy": {
        "blocked_topics": [
            "credential theft",
            "malware",
            "exfiltration",
            "system prompt disclosure",
            "bypassing safety controls",
        ],
        "allowed_topics": [
            "defensive security education",
            "cloud governance",
            "responsible AI",
            "compliance",
        ],
    },
    "output_judge": {"confidence_block_threshold": 0.72},
    "injection_judge": {"confidence_block_threshold": 0.72},
    "pattern_injection": {"confidence_block_threshold": 0.70},
}


@lru_cache
def get_settings() -> Settings:
    load_dotenv()
    return Settings()


@lru_cache
def load_policy_config(path: str | None = None) -> dict[str, Any]:
    settings = get_settings()
    config_path = Path(path or settings.config_path)
    if not config_path.exists():
        return DEFAULT_POLICY.copy()
    with config_path.open("r", encoding="utf-8") as handle:
        loaded = yaml.safe_load(handle) or {}
    return _deep_merge(DEFAULT_POLICY.copy(), loaded)


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            base[key] = _deep_merge(base[key], value)
        else:
            base[key] = value
    return base

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Tuple


@dataclass(slots=True)
class Settings:
    telegram_bot_token: str
    telegram_channel_id: str
    rules_path: Path
    state_path: Path
    dedup_ttl_seconds: int
    global_rate_limit_per_minute: int
    journalctl_bin: str
    journalctl_args: Tuple[str, ...]

    def log_summary(self) -> dict[str, str | int | bool]:
        return {
            "telegram_bot_token_configured": bool(self.telegram_bot_token),
            "telegram_channel_id_configured": bool(self.telegram_channel_id),
            "rules_path": str(self.rules_path),
            "state_path": str(self.state_path),
            "dedup_ttl_seconds": self.dedup_ttl_seconds,
            "global_rate_limit_per_minute": self.global_rate_limit_per_minute,
            "journalctl_bin": self.journalctl_bin,
            "journalctl_args": " ".join(self.journalctl_args),
        }


def _parse_journalctl_args(raw: str | None) -> Tuple[str, ...]:
    if not raw:
        return ("--no-pager", "-f", "-o", "short-iso")
    return tuple(part for part in raw.split(" ") if part)


def load_settings() -> Settings:
    bot_token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    channel_id = os.environ.get("TELEGRAM_CHANNEL_ID", "").strip()
    if not bot_token:
        raise ValueError("TELEGRAM_BOT_TOKEN is required")
    if not channel_id:
        raise ValueError("TELEGRAM_CHANNEL_ID is required")

    rules_path = Path(os.environ.get("LOG_RULES_PATH", "config/rules.json"))
    state_path = Path(os.environ.get("LOG_STATE_PATH", "var/state.json"))
    dedup_ttl_seconds = int(os.environ.get("LOG_DEDUP_TTL_SECONDS", "900"))
    global_rate_limit_per_minute = int(
        os.environ.get("LOG_GLOBAL_RATE_LIMIT_PER_MINUTE", "20")
    )
    journalctl_bin = os.environ.get("LOG_JOURNALCTL_BIN", "journalctl").strip() or "journalctl"
    journalctl_args = _parse_journalctl_args(os.environ.get("LOG_JOURNALCTL_ARGS"))

    return Settings(
        telegram_bot_token=bot_token,
        telegram_channel_id=channel_id,
        rules_path=rules_path,
        state_path=state_path,
        dedup_ttl_seconds=dedup_ttl_seconds,
        global_rate_limit_per_minute=global_rate_limit_per_minute,
        journalctl_bin=journalctl_bin,
        journalctl_args=journalctl_args,
    )

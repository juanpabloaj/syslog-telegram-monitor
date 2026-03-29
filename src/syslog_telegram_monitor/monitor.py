from __future__ import annotations

import logging
import subprocess
from dataclasses import dataclass
from datetime import datetime
from time import time

from .config import Settings
from .rules import Rule, load_rules, match_rules
from .state import RuntimeState
from .telegram import safe_send_message

LOGGER = logging.getLogger(__name__)


@dataclass(slots=True)
class Alert:
    rule_name: str
    severity: str
    line: str

    def render(self) -> str:
        timestamp = datetime.now().isoformat(timespec="seconds")
        return (
            f"[{self.severity.upper()}] {self.rule_name}\n"
            f"Time: {timestamp}\n"
            f"Source: journalctl\n"
            f"Log: {self.line}"
        )


class JournalMonitor:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.rules = load_rules(settings.rules_path)
        self.state = RuntimeState.load(settings.state_path)

    def run(self, once: bool = False) -> int:
        self.state.sweep(self.settings.dedup_ttl_seconds)
        command = [self.settings.journalctl_bin, *self.settings.journalctl_args]
        LOGGER.info("Starting journalctl stream: %s", command)

        with subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
        ) as process:
            assert process.stdout is not None
            try:
                for raw_line in process.stdout:
                    line = raw_line.strip()
                    if not line:
                        continue

                    if self.handle_line(line) and once:
                        return 0
                return_code = process.wait()
                if return_code != 0:
                    stderr_output = ""
                    if process.stderr is not None:
                        stderr_output = process.stderr.read().strip()
                    raise RuntimeError(
                        f"journalctl exited with code {return_code}: {stderr_output or 'no stderr output'}"
                    )
                return return_code
            finally:
                self.state.save(self.settings.state_path)

    def handle_line(self, line: str) -> bool:
        self.state.sweep(self.settings.dedup_ttl_seconds)

        for rule, match in match_rules(self.rules, line):
            if not self._should_send(rule, line, match):
                continue

            alert = Alert(rule_name=rule.name, severity=rule.severity, line=line)
            safe_send_message(
                self.settings.telegram_bot_token,
                self.settings.telegram_channel_id,
                alert.render(),
            )
            self._mark_sent(rule, line, match)
            self.state.save(self.settings.state_path)
            LOGGER.info("Sent alert for rule '%s'", rule.name)
            return True

        return False

    def _should_send(self, rule: Rule, line: str, match) -> bool:
        now = time()
        last_sent = self.state.rule_last_sent.get(rule.name)
        if last_sent is not None and now - last_sent < rule.cooldown_seconds:
            return False

        dedup_key = rule.dedup_key_for(line, match)
        if dedup_key in self.state.dedup_cache:
            return False

        if len(self.state.sent_timestamps) >= self.settings.global_rate_limit_per_minute:
            LOGGER.warning("Global rate limit reached; dropping alert for '%s'", rule.name)
            return False

        return True

    def _mark_sent(self, rule: Rule, line: str, match) -> None:
        now = time()
        self.state.rule_last_sent[rule.name] = now
        self.state.dedup_cache[rule.dedup_key_for(line, match)] = now
        self.state.sent_timestamps.append(now)

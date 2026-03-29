from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


@dataclass(slots=True)
class Rule:
    name: str
    pattern: re.Pattern[str]
    severity: str
    cooldown_seconds: int
    enabled: bool = True
    dedup_key_template: str | None = None

    def dedup_key_for(self, line: str, match: re.Match[str]) -> str:
        if not self.dedup_key_template:
            return f"{self.name}:{line}"

        values = {"line": line, **match.groupdict()}
        try:
            return self.dedup_key_template.format(**values)
        except KeyError:
            return f"{self.name}:{line}"


def load_rules(path: Path) -> list[Rule]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return [build_rule(item) for item in payload]


def build_rule(item: dict) -> Rule:
    return Rule(
        name=item["name"],
        pattern=re.compile(item["pattern"]),
        severity=item.get("severity", "info"),
        cooldown_seconds=int(item.get("cooldown_seconds", 300)),
        enabled=bool(item.get("enabled", True)),
        dedup_key_template=item.get("dedup_key_template"),
    )


def match_rules(rules: Iterable[Rule], line: str) -> Iterable[tuple[Rule, re.Match[str]]]:
    for rule in rules:
        if not rule.enabled:
            continue
        match = rule.pattern.search(line)
        if match:
            yield rule, match

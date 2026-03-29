from __future__ import annotations

import json
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path
from time import time


@dataclass(slots=True)
class RuntimeState:
    rule_last_sent: dict[str, float] = field(default_factory=dict)
    dedup_cache: dict[str, float] = field(default_factory=dict)
    sent_timestamps: deque[float] = field(default_factory=deque)

    @classmethod
    def load(cls, path: Path) -> "RuntimeState":
        if not path.exists():
            return cls()

        payload = json.loads(path.read_text(encoding="utf-8"))
        return cls(
            rule_last_sent={str(k): float(v) for k, v in payload.get("rule_last_sent", {}).items()},
            dedup_cache={str(k): float(v) for k, v in payload.get("dedup_cache", {}).items()},
            sent_timestamps=deque(float(v) for v in payload.get("sent_timestamps", [])),
        )

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "rule_last_sent": self.rule_last_sent,
            "dedup_cache": self.dedup_cache,
            "sent_timestamps": list(self.sent_timestamps),
        }
        path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")

    def sweep(self, dedup_ttl_seconds: int, rate_window_seconds: int = 60) -> None:
        now = time()
        self.dedup_cache = {
            key: timestamp
            for key, timestamp in self.dedup_cache.items()
            if now - timestamp < dedup_ttl_seconds
        }
        while self.sent_timestamps and now - self.sent_timestamps[0] >= rate_window_seconds:
            self.sent_timestamps.popleft()

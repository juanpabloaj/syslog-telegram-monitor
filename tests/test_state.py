from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from syslog_telegram_monitor.state import RuntimeState


class StateTestCase(unittest.TestCase):
    def test_save_and_load_roundtrip(self) -> None:
        state = RuntimeState(
            rule_last_sent={"rule-a": 10.0},
            dedup_cache={"key-a": 20.0},
        )
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "state.json"
            state.save(path)
            loaded = RuntimeState.load(path)

        self.assertEqual(loaded.rule_last_sent, {"rule-a": 10.0})
        self.assertEqual(loaded.dedup_cache, {"key-a": 20.0})


if __name__ == "__main__":
    unittest.main()

from __future__ import annotations

import unittest

from syslog_telegram_monitor.rules import build_rule, match_rules


class RulesTestCase(unittest.TestCase):
    def test_rule_matches_line(self) -> None:
        rule = build_rule(
            {
                "name": "SSH failure",
                "pattern": r"Failed password for (?P<actor>\S+)",
                "severity": "warning",
                "cooldown_seconds": 60,
                "dedup_key_template": "ssh:{actor}",
            }
        )

        matches = list(match_rules([rule], "Failed password for root from 10.0.0.1"))

        self.assertEqual(len(matches), 1)
        matched_rule, match = matches[0]
        self.assertEqual(matched_rule.name, "SSH failure")
        self.assertEqual(matched_rule.dedup_key_for("line", match), "ssh:root")

    def test_disabled_rule_is_ignored(self) -> None:
        rule = build_rule(
            {
                "name": "Disabled rule",
                "enabled": False,
                "pattern": r"Traceback",
                "severity": "warning",
                "cooldown_seconds": 60,
            }
        )

        matches = list(match_rules([rule], "Traceback (most recent call last):"))

        self.assertEqual(matches, [])


if __name__ == "__main__":
    unittest.main()

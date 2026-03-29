from __future__ import annotations

import argparse
import logging
import os
from pathlib import Path

from .config import load_settings
from .monitor import JournalMonitor


def load_dotenv(path: Path) -> None:
    if not path.exists():
        return

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="syslog-telegram-monitor",
        description="Stream journalctl logs and send filtered alerts to Telegram.",
    )
    parser.add_argument("--dotenv-path", default=".env", help="Path to the .env file.")
    parser.add_argument(
        "--once",
        action="store_true",
        help="Exit after the first sent alert or when the stream ends.",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Application log level.",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )

    load_dotenv(Path(args.dotenv_path))
    settings = load_settings()
    logging.getLogger(__name__).info("Effective configuration: %s", settings.log_summary())
    monitor = JournalMonitor(settings)
    return monitor.run(once=args.once)


if __name__ == "__main__":
    raise SystemExit(main())

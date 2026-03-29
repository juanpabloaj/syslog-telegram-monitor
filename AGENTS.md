# Repository Guidelines

## Project Structure & Module Organization

The application is a small Python service that streams `journalctl` and sends filtered alerts to Telegram.

- `src/syslog_telegram_monitor/`: application code
- `tests/`: unit tests
- `config/rules.json`: alert rules and cooldowns
- `systemd/syslog-telegram-monitor.service`: sample service unit
- `README.md`: setup and runtime notes
- `.env.example`: expected environment variables

Keep new modules inside `src/syslog_telegram_monitor/` and group code by responsibility, following the current layout (`config.py`, `rules.py`, `monitor.py`, `telegram.py`).

## Build, Test, and Development Commands

- `uv sync`: create or update the local virtual environment
- `uv run syslog-telegram-monitor --help`: verify the CLI entrypoint
- `uv run syslog-telegram-monitor --once`: validate config and stop after the first sent alert
- `uv run python -m unittest discover -s tests -p 'test_*.py'`: run the test suite
- `python3 -m json.tool config/rules.json >/dev/null`: validate rule syntax after edits

Use `uv` for all local development tasks. Do not add ad hoc runtime instructions that bypass the project entrypoint.

## Coding Style & Naming Conventions

Target Python `3.12+` and prefer the standard library unless a new dependency is clearly justified.

- Use 4-space indentation.
- Keep code, comments, docs, and examples in English.
- Use `snake_case` for functions, variables, and modules.
- Use short, explicit module names that match their responsibility.
- Prefer small dataclasses and focused functions over large procedural files.

## Testing Guidelines

Tests use `unittest` and follow the pattern `tests/test_*.py`.

- Add or update tests for every behavior change.
- Keep tests deterministic and local; do not depend on a real Telegram API or live journal stream.
- Mock network or process boundaries when needed.

## Commit & Pull Request Guidelines

Current Git history is minimal and uses short lowercase commit messages such as `added gitignore`. Keep commits concise and descriptive.

For pull requests, include:

- a short summary of the behavior change
- any config or rule changes
- test evidence (`uv run python -m unittest ...`)
- sample log lines if you changed matching behavior

## Security & Configuration Tips

Never commit real secrets. Use `.env` locally and keep examples in `.env.example`. Do not print Telegram token values in logs; only report whether they are configured.

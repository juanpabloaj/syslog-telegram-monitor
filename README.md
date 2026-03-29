# Syslog Telegram Monitor

`syslog-telegram-monitor` tails `journalctl -f -o short-iso`, matches log lines against configurable rules, and sends rate-limited alerts to Telegram.

## Features

- Streams logs from `journalctl` instead of reading `/var/log/syslog` directly
- Loads Telegram settings from `.env`
- Uses JSON rules with per-rule cooldowns
- Persists recent alert hashes to avoid duplicate messages after restarts
- Ships with a sample `systemd` unit file

## Requirements

- `uv`
- Python `3.12+`
- Access to `journalctl`
- A Telegram bot token and target chat/channel ID in `.env`

## Configuration

The current `.env` is expected to provide:

```dotenv
TELEGRAM_BOT_TOKEN=your-bot-token
TELEGRAM_CHANNEL_ID=your-chat-or-channel-id
```

An example file is available at `.env.example`.

Optional environment variables:

```dotenv
LOG_RULES_PATH=config/rules.json
LOG_STATE_PATH=var/state.json
LOG_DEDUP_TTL_SECONDS=900
LOG_GLOBAL_RATE_LIMIT_PER_MINUTE=20
LOG_JOURNALCTL_BIN=journalctl
LOG_JOURNALCTL_ARGS=--no-pager -f -o short-iso
```

If any optional variable is missing from `.env`, the application uses the default value shown above.
Both `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHANNEL_ID` are required.

## Rules

Rules are stored in `config/rules.json`.

Each rule supports:

- `name`: human-readable rule name
- `pattern`: Python regular expression
- `severity`: label used in Telegram messages
- `cooldown_seconds`: minimum delay between notifications for the same rule
- `dedup_key_template`: optional template built from regex groups or the raw line

The default rules are examples and should be adjusted to your system.

## Usage

Install and run locally:

```bash
uv sync
uv run syslog-telegram-monitor --once
uv run syslog-telegram-monitor
```

`--once` validates configuration and exits after the first matching alert or after the journal stream closes.
On every start, the service logs the effective configuration. Telegram values are only reported as configured or missing.

## Tests

Run the test suite with:

```bash
uv run python -m unittest discover -s tests -p 'test_*.py'
```

## systemd

A sample service unit is available at `systemd/syslog-telegram-monitor.service`.

Review these fields before enabling it:

- `User`
- `Group`
- `WorkingDirectory`
- `EnvironmentFile`
- `ExecStart`

The service account must be able to read the system journal.

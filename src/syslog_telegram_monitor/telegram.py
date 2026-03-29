from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request


def send_message(bot_token: str, channel_id: str, text: str) -> None:
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = urllib.parse.urlencode(
        {
            "chat_id": channel_id,
            "text": text,
            "disable_web_page_preview": "true",
        }
    ).encode("utf-8")
    request = urllib.request.Request(url=url, data=payload, method="POST")
    with urllib.request.urlopen(request, timeout=10) as response:
        body = json.loads(response.read().decode("utf-8"))
    if not body.get("ok"):
        raise RuntimeError(f"Telegram API error: {body!r}")


def safe_send_message(bot_token: str, channel_id: str, text: str) -> None:
    try:
        send_message(bot_token, channel_id, text)
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Telegram request failed: {exc}") from exc

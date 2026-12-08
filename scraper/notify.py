import os
import time

import httpx

from .models import Job


def notify(jobs: list[Job]) -> None:
    token, chat = os.environ.get("TELEGRAM_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    for j in jobs:
        text = f"{j.title}\n{j.company} — {j.location}\n{j.url}"
        if not (token and chat):
            print("[no telegram configured]", text.replace("\n", " | "))
            continue
        _send(token, chat, text)
        time.sleep(1)  # Telegram allows about 1 message per second per chat


def _send(token: str, chat: str, text: str) -> None:
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {"chat_id": chat, "text": text}
    r = httpx.post(url, json=payload, timeout=30)
    if r.status_code == 429:  # rate limited: wait as long as Telegram asks, then retry once
        time.sleep(r.json().get("parameters", {}).get("retry_after", 30))
        r = httpx.post(url, json=payload, timeout=30)
    r.raise_for_status()

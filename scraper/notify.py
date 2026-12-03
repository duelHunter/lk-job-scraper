import os

import httpx

from .models import Job


def notify(jobs: list[Job]) -> None:
    token, chat = os.environ.get("TELEGRAM_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    for j in jobs:
        text = f"{j.title}\n{j.company} — {j.location}\n{j.url}"
        if not (token and chat):
            print("[no telegram configured]", text.replace("\n", " | "))
            continue
        httpx.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={"chat_id": chat, "text": text}, timeout=30,
        ).raise_for_status()

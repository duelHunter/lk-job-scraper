import logging
import os
import time
from datetime import datetime, timedelta, timezone

import httpx

from .models import Job

log = logging.getLogger("scraper")

API = "https://api.notion.com/v1"
VERSION = "2022-06-28"
LIMIT = 2000  # Notion's max length for a single rich_text / title chunk
SL_TIME = timezone(timedelta(hours=5, minutes=30))  # Actions runners are on UTC


def _text(value: str | None) -> list[dict]:
    return [{"type": "text", "text": {"content": (value or "")[:LIMIT]}}]


def _columns(client: httpx.Client, db_id: str) -> tuple[str, dict[str, str]]:
    """Return (title column name, {lowercase stripped name: real name}) for the database.

    Matching ignores case and stray spaces, because "Company " (trailing space) is
    invisible in Notion but is a different name to the API.
    """
    r = client.get(f"{API}/databases/{db_id}")
    r.raise_for_status()
    props = r.json()["properties"]
    title = next(name for name, p in props.items() if p["type"] == "title")
    return title, {name.strip().lower(): name for name in props}


def _page(job: Job, db_id: str, title_prop: str, cols: dict[str, str]) -> dict:
    fields = {
        "Company": {"rich_text": _text(job.company)},
        "Location": {"rich_text": _text(job.location)},
        "Source": {"rich_text": _text(job.source)},
        "Posted": {"rich_text": _text(job.posted_at)},
        "Link": {"url": job.url},
        "Status": {"select": {"name": "New"}},
        "time_stamp": {"rich_text": _text(datetime.now(SL_TIME).strftime("%Y-%m-%d %H:%M"))},
    }
    properties = {title_prop: {"title": _text(job.title)}}
    for name, value in fields.items():
        real = cols.get(name.lower())
        if real:  # silently skip columns the database doesn't have
            properties[real] = value
    return {"parent": {"database_id": db_id}, "properties": properties}


def add_to_notion(jobs: list[Job]) -> None:
    """Add one row per job to a Notion database. Does nothing if not configured.

    Needs NOTION_TOKEN and NOTION_DATABASE_ID. Database columns expected:
    a title column plus Company, Location, Source, Posted (text), Link (URL),
    Status (select), time_stamp (text, when the row was added). Never raises: a Notion problem must not stop the run.
    """
    token, db_id = os.environ.get("NOTION_TOKEN"), os.environ.get("NOTION_DATABASE_ID")
    if not (token and db_id and jobs):
        return
    headers = {"Authorization": f"Bearer {token}", "Notion-Version": VERSION}
    try:
        with httpx.Client(headers=headers, timeout=30) as client:
            title_prop, cols = _columns(client, db_id)
            for job in jobs:
                try:
                    client.post(f"{API}/pages", json=_page(job, db_id, title_prop, cols)).raise_for_status()
                except httpx.HTTPError as e:
                    detail = e.response.text[:300] if isinstance(e, httpx.HTTPStatusError) else e
                    log.error("notion: failed to add %r: %s", job.title, detail)
                time.sleep(0.4)  # Notion allows ~3 requests/second
    except Exception:
        log.exception("notion: could not reach database")

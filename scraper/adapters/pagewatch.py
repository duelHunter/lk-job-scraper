import hashlib
import html as htmllib
import re

from ..http import get
from ..models import Job


class PageWatchAdapter:
    """For careers pages with no parseable job list. Alerts when the section between
    `section_start` and `section_end` stops saying `empty_text`.
    target: url, name, section_start, section_end, empty_text."""

    def fetch(self, target: dict) -> list[Job]:
        return self.parse(get(target["url"]).text, target)

    @staticmethod
    def parse(html: str, target: dict) -> list[Job]:
        text = htmllib.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", " ", html)))
        text = " ".join(text.split())
        start, end = target["section_start"], target["section_end"]
        i = text.find(start)
        j = text.find(end, i + len(start)) if i >= 0 else -1
        if i < 0 or j < 0:
            raise ValueError("pagewatch: section markers not found (page layout changed?)")
        section = text[i + len(start):j].strip()
        if not section or target["empty_text"].lower() in section.lower():
            return []
        return [Job(
            source=f"pagewatch:{target['name']}",
            external_id=hashlib.sha1(section.encode()).hexdigest()[:16],
            title=f"{target['name']}: careers page changed, positions may be open",
            company=target["name"],
            location="",
            url=target["url"],
        )]

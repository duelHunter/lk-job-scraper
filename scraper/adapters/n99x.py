import json
import re

from ..http import get
from ..models import Job

ITEM = re.compile(
    r'\{"href":"(https://99x\.io/careers/open-positions/[^"]+)","title":("(?:[^"\\]|\\.)*"),'
    r'"intro":"(?:[^"\\]|\\.)*","location":\{"value":"([^"]*)","label":"([^"]*)"\}'
)


class N99xAdapter:
    """99x.io embeds its job list as JSON in the page. target: location (default sri-lanka)."""

    def fetch(self, target: dict) -> list[Job]:
        loc = target.get("location", "sri-lanka")
        return self.parse(get(f"https://99x.io/careers/open-positions?location={loc}").text, target)

    @staticmethod
    def parse(html: str, target: dict) -> list[Job]:
        out, seen = [], set()
        for href, title, _, label in ITEM.findall(html):
            if href in seen:
                continue
            seen.add(href)
            out.append(Job(
                source="99x", external_id=href.rsplit("/", 1)[-1], title=json.loads(title),
                company="99x", location=label, url=href,
            ))
        return out

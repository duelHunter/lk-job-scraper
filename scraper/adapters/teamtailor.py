import re

from selectolax.lexbor import LexborHTMLParser as HTMLParser

from ..http import get
from ..models import Job


class TeamtailorAdapter:
    """<sub>.teamtailor.com/jobs. target: subdomain, name. Cards carry no location."""

    def fetch(self, target: dict) -> list[Job]:
        return self.parse(get(f"https://{target['subdomain']}.teamtailor.com/jobs").text, target)

    @staticmethod
    def parse(html: str, target: dict) -> list[Job]:
        sub, seen, out = target["subdomain"], set(), []
        for a in HTMLParser(html).css(f'a[href^="https://{sub}.teamtailor.com/jobs/"]'):
            href = a.attributes["href"]
            span = a.css_first("span[title]")
            if href in seen or not span:
                continue
            seen.add(href)
            out.append(Job(
                source=f"teamtailor:{sub}", external_id=href.rsplit("/", 1)[-1].split("-")[0],
                title=span.attributes["title"], company=target.get("name", sub),
                location="", url=href,
            ))
        return out

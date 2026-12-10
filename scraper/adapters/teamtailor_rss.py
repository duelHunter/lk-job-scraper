from email.utils import parsedate_to_datetime
from xml.etree import ElementTree as ET

from ..http import get
from ..models import Job

TT = "{https://teamtailor.com/locations}"


class TeamtailorRssAdapter:
    """The jobs.rss feed of a Teamtailor site, including ones on a custom domain.
    Unlike the HTML cards, it carries locations. target: domain, name."""

    def fetch(self, target: dict) -> list[Job]:
        return self.parse(get(f"https://{target['domain']}/jobs.rss").content, target)

    @staticmethod
    def parse(xml: bytes, target: dict) -> list[Job]:
        domain, out = target["domain"], []
        for item in ET.fromstring(xml).iter("item"):
            link = item.findtext("link").strip()
            places = []
            for loc in item.iter(f"{TT}location"):
                parts = (loc.findtext(f"{TT}city"), loc.findtext(f"{TT}country"))
                places.append(", ".join(dict.fromkeys(p.strip() for p in parts if p and p.strip())))
            date = item.findtext("pubDate")
            out.append(Job(
                source=f"teamtailor:{domain}",
                external_id=link.rsplit("/", 1)[-1].split("-")[0],
                title=item.findtext("title").strip(),
                company=target.get("name", domain),
                location="; ".join(p for p in places if p),
                url=link,
                posted_at=parsedate_to_datetime(date).date().isoformat() if date else None,
            ))
        return out

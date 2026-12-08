from selectolax.lexbor import LexborHTMLParser

from ..http import get
from ..models import Job

URL = "https://www.n-able.biz/careers/"


class NableAdapter:
    """N-able's careers page, which lists every vacancy in its HTML. target: name."""

    def fetch(self, target: dict) -> list[Job]:
        return self.parse(get(URL).text, target)

    @staticmethod
    def parse(html: str, target: dict) -> list[Job]:
        tree = LexborHTMLParser(html)
        if not tree.css_first("#jobList"):
            raise ValueError("n-able: job list not found, the page layout may have changed")
        out = []
        for card in tree.css("#jobList .job"):
            slug = card.attributes["data-slug"]
            chip = card.css_first(".chip")
            out.append(Job(
                source="nable",
                external_id=slug,
                title=card.css_first("h3").text(strip=True),
                company=target.get("name", "N-able"),
                location=chip.text(strip=True) if chip else "",
                url=f"{URL}#job-{slug}",
            ))
        return out

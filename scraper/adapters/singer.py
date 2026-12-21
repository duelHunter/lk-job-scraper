from selectolax.lexbor import LexborHTMLParser

from ..http import get
from ..models import Job

URL = "https://star.ai.singersl.lk/"


class SingerAdapter:
    """Singer Sri Lanka careers page; the vacancies are in its HTML. target: name."""

    def fetch(self, target: dict) -> list[Job]:
        return self.parse(get(URL).text, target)

    @staticmethod
    def parse(html: str, target: dict) -> list[Job]:
        tree = LexborHTMLParser(html)
        if not tree.css_first("#vacancies"):
            raise ValueError("singer: vacancies section not found, the page layout may have changed")
        out = []
        for card in tree.css("li.vacancy"):
            apply = card.css_first("a.btn--primary")
            if not apply:
                continue
            href = apply.attributes["href"]
            out.append(Job(
                source="singer",
                external_id=href.rstrip("/").rsplit("/", 1)[-1],
                title=card.css_first(".vacancy__title").text(strip=True),
                company=target.get("name", "Singer Sri Lanka"),
                location=card.attributes.get("data-location") or "",
                url=href,
            ))
        return out

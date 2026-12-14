import re
from xml.etree import ElementTree as ET

from ..http import get
from ..models import Job

LOC = "{http://www.sitemaps.org/schemas/sitemap/0.9}loc"
ROMAN = {"ii", "iii", "iv"}


class DejobsAdapter:
    """A company .jobs site (e.g. pearson.jobs), read from its job sitemap. Its robots.txt
    disallows the feed URLs. Links look like /<city>-<country>/<title>/<id>/job/.
    target: domain, country (3-letter code), name."""

    def fetch(self, target: dict) -> list[Job]:
        return self.parse(get(f"https://{target['domain']}/sitemaps/jobs_1.xml").content, target)

    @staticmethod
    def parse(xml: bytes, target: dict) -> list[Job]:
        pattern = re.compile(rf"/([a-z-]+)-{target['country']}/([^/]+)/([0-9A-F]+)/job/$")
        out = []
        for el in ET.fromstring(xml).iter(LOC):
            m = pattern.search(el.text.strip())
            if not m:
                continue
            city, slug, job_id = m.groups()
            out.append(Job(
                source=f"dejobs:{target['domain']}",
                external_id=job_id,
                # the sitemap has no plain title, so rebuild it from the link
                title=" ".join(w.upper() if w in ROMAN else w.capitalize() for w in slug.split("-")),
                company=target.get("name", target["domain"]),
                location=f"{city.replace('-', ' ').title()}, {target['country'].upper()}",
                url=el.text.strip(),
            ))
        return out

import html as htmllib
import re

from ..http import get
from ..models import Job

# Jobs are rendered inside <template> tags, which HTML parsers hide, so use a regex.
ITEM = re.compile(
    r'<a href="/(?P<slug>[^/"]+)/job/(?P<id>[^"]+)"[^>]*>\s*<h5[^>]*>(?P<title>.*?)</h5>'
    r'(?P<rest>.*?)</li>', re.S)
LOC = re.compile(r'fa-map-marker-alt[^>]*></i>\s*(?P<loc>[^<]*)')


class ManatalAdapter:
    """careers-page.com/<slug> server-rendered HTML. target: slug, name, all_pages (default: first page only)."""

    def fetch(self, target: dict) -> list[Job]:
        jobs, page = {}, 1
        while True:
            html = get(f"https://www.careers-page.com/{target['slug']}", params={"page": page}).text
            found = {j.external_id: j for j in self.parse(html, target) if j.external_id not in jobs}
            jobs.update(found)
            page += 1
            if not target.get("all_pages") or not found or not re.search(rf"[?&]page={page}\b", html):
                return list(jobs.values())

    @staticmethod
    def parse(html: str, target: dict) -> list[Job]:
        slug, seen, out = target["slug"], set(), []
        for m in ITEM.finditer(html):
            if m["slug"] != slug or m["id"] in seen:
                continue
            seen.add(m["id"])
            loc = LOC.search(m["rest"])
            out.append(Job(
                source=f"manatal:{slug}",
                external_id=m["id"],
                title=htmllib.unescape(" ".join(re.sub(r"<[^>]+>", " ", m["title"]).split())),
                company=target.get("name", slug),
                location=htmllib.unescape(loc["loc"].strip()) if loc else "",
                url=f"https://www.careers-page.com/{slug}/job/{m['id']}",
            ))
        return out

import re

from ..http import get
from ..models import Job


class RootcodeAdapter:
    """The JSON feed behind rootcode.ai/careers. target: name."""

    def fetch(self, target: dict) -> list[Job]:
        url, jobs = "https://rootcode.ai/api/jobs", []
        while url:
            data = get(url).json()
            jobs += self.parse(data, target)
            url = data.get("next")
        return jobs

    @staticmethod
    def parse(data: dict, target: dict) -> list[Job]:
        out = []
        for p in data["results"]:
            title = p["position_name"].strip()
            # same slug rule as the site's own links
            slug = re.sub(r"\s+", "-", re.sub(r"[/\s,.#%&*()+\-]", " ", p["position_name"]).lower())
            out.append(Job(
                source="rootcode",
                external_id=str(p["id"]),
                title=title,
                company=target.get("name", "Rootcode"),
                location=", ".join(x for x in (p.get("city"), p.get("country")) if x),
                url=f"https://rootcode.ai/careers/{slug}-{p['id']}",
            ))
        return out

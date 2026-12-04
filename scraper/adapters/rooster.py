import json
import re

from ..http import get
from ..models import Job


class RoosterAdapter:
    """rooster.jobs/<company_id> company page; jobs are in the embedded __NEXT_DATA__ JSON.
    target: company_id, name (optional)."""

    def fetch(self, target: dict) -> list[Job]:
        return self.parse(get(f"https://rooster.jobs/{target['company_id']}").text, target)

    @staticmethod
    def parse(html: str, target: dict) -> list[Job]:
        m = re.search(r'__NEXT_DATA__[^>]*>(.*?)</script>', html, re.S)
        if not m:
            raise ValueError("rooster: __NEXT_DATA__ not found (page layout changed?)")
        company = json.loads(m.group(1))["props"]["pageProps"]["company"]
        cid = target["company_id"]
        return [
            Job(
                source=f"rooster:{cid}",
                external_id=str(j["id"]),
                title=j["title"].strip(),
                company=target.get("name") or company.get("name", str(cid)),
                location=j.get("location") or "",
                url=f"https://rooster.jobs/jobs/{j['id']}",
            )
            for j in company.get("activeJobs", [])
        ]

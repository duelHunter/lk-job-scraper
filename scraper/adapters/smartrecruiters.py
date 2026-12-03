import httpx

from ..models import Job


class SmartRecruitersAdapter:
    """Public JSON API. target: company_id, name, optional country (e.g. 'lk')."""

    def fetch(self, target: dict) -> list[Job]:
        cid = target["company_id"]
        params = {"limit": 100, "offset": 0}
        if target.get("country"):
            params["country"] = target["country"]
        jobs: list[Job] = []
        while True:
            r = httpx.get(
                f"https://api.smartrecruiters.com/v1/companies/{cid}/postings",
                params=params, timeout=30,
            )
            r.raise_for_status()
            data = r.json()
            jobs += self.parse(data, target)
            params["offset"] += params["limit"]
            if params["offset"] >= data.get("totalFound", 0):
                return jobs

    @staticmethod
    def parse(data: dict, target: dict) -> list[Job]:
        cid = target["company_id"]
        out = []
        for p in data.get("content", []):
            loc = p.get("location", {})
            out.append(Job(
                source=f"smartrecruiters:{cid}",
                external_id=str(p["id"]),
                title=p["name"],
                company=target.get("name", cid),
                location=loc.get("fullLocation") or loc.get("city", ""),
                url=f"https://jobs.smartrecruiters.com/{cid}/{p['id']}",
                posted_at=p.get("releasedDate"),
            ))
        return out

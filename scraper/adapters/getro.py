from ..http import post
from ..models import Job


class GetroAdapter:
    """Getro job-board search API. target: network_id, name, query (default 'Sri Lanka'),
    exclude_orgs (org slugs already covered by another adapter)."""

    def fetch(self, target: dict) -> list[Job]:
        jobs, page = [], 0
        while True:
            r = post(
                f"https://api.getro.com/api/v2/collections/{target['network_id']}/search/jobs",
                json={"hitsPerPage": 100, "page": page, "query": target.get("query", "Sri Lanka")},
            ).json()["results"]
            jobs += self.parse(r, target)
            page += 1
            if page * 100 >= r.get("count", 0) or not r["jobs"]:
                return jobs

    @staticmethod
    def parse(results: dict, target: dict) -> list[Job]:
        skip = set(target.get("exclude_orgs", []))
        nid = target["network_id"]
        return [
            Job(
                source=f"getro:{nid}",
                external_id=str(j["id"]) if "id" in j else j["slug"],
                title=j["title"],
                company=j["organization"]["name"],
                location=", ".join(j.get("locations", [])),
                url=j["url"],
                posted_at=str(j["created_at"]) if j.get("created_at") else None,
            )
            for j in results.get("jobs", [])
            if j["organization"]["slug"] not in skip
        ]

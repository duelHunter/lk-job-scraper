from ..http import get
from ..models import Job


class RemotiveAdapter:
    """Remotive public API. target: categories (list), name. Use location_include to keep
    Worldwide / Asia roles."""

    def fetch(self, target: dict) -> list[Job]:
        jobs = []
        for cat in target.get("categories", ["devops", "software-dev"]):
            jobs += self.parse(get("https://remotive.com/api/remote-jobs", params={"category": cat}).json())
        return jobs

    @staticmethod
    def parse(data: dict, target: dict | None = None) -> list[Job]:
        return [
            Job(
                source="remotive", external_id=str(j["id"]), title=j["title"],
                company=j["company_name"],
                location=j.get("candidate_required_location", "") + (f" ({j['salary']})" if j.get("salary") else ""),
                url=j["url"], posted_at=j.get("publication_date"),
            )
            for j in data.get("jobs", [])
        ]

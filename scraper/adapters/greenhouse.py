import httpx

from ..models import Job


class GreenhouseAdapter:
    """Public JSON API. target: board, name."""

    def fetch(self, target: dict) -> list[Job]:
        r = httpx.get(
            f"https://boards-api.greenhouse.io/v1/boards/{target['board']}/jobs",
            timeout=30,
        )
        r.raise_for_status()
        return self.parse(r.json(), target)

    @staticmethod
    def parse(data: dict, target: dict) -> list[Job]:
        board = target["board"]
        return [
            Job(
                source=f"greenhouse:{board}",
                external_id=str(j["id"]),
                title=j["title"],
                company=target.get("name", board),
                location=(j.get("location") or {}).get("name", ""),
                url=j["absolute_url"],
                posted_at=j.get("updated_at"),
            )
            for j in data.get("jobs", [])
        ]

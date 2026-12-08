from datetime import datetime, timezone

from ..http import get
from ..models import Job


class LeverAdapter:
    """Lever public JSON API. target: account, name."""

    def fetch(self, target: dict) -> list[Job]:
        r = get(f"https://api.lever.co/v0/postings/{target['account']}", params={"mode": "json"})
        return self.parse(r.json(), target)

    @staticmethod
    def parse(data: list, target: dict) -> list[Job]:
        account = target["account"]
        out = []
        for p in data:
            ms = p.get("createdAt")
            out.append(Job(
                source=f"lever:{account}",
                external_id=p["id"],
                title=p["text"].strip(),
                company=target.get("name", account),
                location=(p.get("categories") or {}).get("location") or "",
                url=p["hostedUrl"],
                posted_at=datetime.fromtimestamp(ms / 1000, timezone.utc).date().isoformat() if ms else None,
            ))
        return out

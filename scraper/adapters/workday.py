import logging
import time

from curl_cffi import requests as cffi  # Workday 429s Python's default TLS fingerprint

from ..models import Job

log = logging.getLogger("scraper")


class WorkdayAdapter:
    """Workday cxs endpoint. target: host (e.g. lseg.wd3.myworkdayjobs.com), tenant, site,
    name, search (default 'Sri Lanka'), url_base (optional, for myworkdaysite.com)."""

    def fetch(self, target: dict) -> list[Job]:
        base = f"https://{target['host']}/wday/cxs/{target['tenant']}/{target['site']}/jobs"
        jobs, offset = [], 0
        while True:
            t0 = time.monotonic()
            r = cffi.post(base, impersonate="chrome", timeout=30,
                          json={"appliedFacets": {}, "limit": 20, "offset": offset,
                                "searchText": target.get("search", "Sri Lanka")})
            log.info("HTTP POST %s offset=%d -> %s (%.2fs)", base, offset, r.status_code, time.monotonic() - t0)
            r.raise_for_status()
            data = r.json()
            jobs += self.parse(data, target)
            offset += 20
            if offset >= data.get("total", 0) or not data.get("jobPostings"):
                return jobs

    @staticmethod
    def parse(data: dict, target: dict) -> list[Job]:
        out = []
        for p in data.get("jobPostings", []):
            bullets = p.get("bulletFields") or []
            path = p["externalPath"]
            out.append(Job(
                source=f"workday:{target['tenant']}",
                external_id=bullets[0] if bullets else path,
                title=p["title"],
                company=target.get("name", target["tenant"]),
                location=p.get("locationsText", ""),
                url=f"{target.get('url_base') or 'https://' + target['host'] + '/' + target['site']}{path}",
                posted_at=p.get("postedOn"),
            ))
        return out

import time

from ..http import get
from ..models import Job

API = "https://xpress.jobs/api/jobs/searchJobs"
PAGE_SIZE = 100  # the most the API returns per request


class XpressAdapter:
    """xpress.jobs job board. Its terms forbid scraping without permission.
    target: sectors (list of sector ids), name."""

    def fetch(self, target: dict) -> list[Job]:
        jobs = {}
        for sector in target["sectors"]:  # one sector at a time; combining them returns duplicate rows
            page = 1
            while True:
                # without a fixed sort the order changes between requests and pages overlap
                data = get(API, params={"sectors": sector, "page": page, "pageSize": PAGE_SIZE,
                                        "sortBy": "JobId DESC"}).json()
                jobs.update((j.external_id, j) for j in self.parse(data, target))
                time.sleep(1)
                if len(data) < PAGE_SIZE or page * PAGE_SIZE >= data[0]["recordCount"]:
                    break
                page += 1
        return list(jobs.values())

    @staticmethod
    def parse(data: list, target: dict) -> list[Job]:
        return [Job(
            source="xpress",
            external_id=str(p["jobId"]),
            title=p["jobTitle"].strip(),
            company=(p.get("organizationName") or "").strip() or target.get("name", "xpress.jobs"),
            location=(p.get("locations") or "").strip(),
            url=f"https://xpress.jobs/jobs/view/{p['jobId']}",
        ) for p in data]

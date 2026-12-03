from dataclasses import dataclass


@dataclass
class Job:
    source: str
    external_id: str
    title: str
    company: str
    location: str
    url: str
    posted_at: str | None = None

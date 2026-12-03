import sqlite3

from .models import Job

SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs (
  id INTEGER PRIMARY KEY,
  source TEXT NOT NULL, external_id TEXT NOT NULL,
  title TEXT, company TEXT, location TEXT, url TEXT, posted_at TEXT,
  first_seen TEXT DEFAULT CURRENT_TIMESTAMP,
  UNIQUE(source, external_id)
)"""


class Store:
    def __init__(self, path: str = "jobs.db"):
        self.db = sqlite3.connect(path)
        self.db.execute(SCHEMA)

    def insert_new(self, jobs: list[Job]) -> list[Job]:
        new = []
        for j in jobs:
            cur = self.db.execute(
                "INSERT OR IGNORE INTO jobs(source,external_id,title,company,location,url,posted_at)"
                " VALUES(?,?,?,?,?,?,?)",
                (j.source, j.external_id, j.title, j.company, j.location, j.url, j.posted_at),
            )
            if cur.rowcount:
                new.append(j)
        self.db.commit()
        return new

    def is_seeded(self, source: str) -> bool:
        return self.db.execute("SELECT 1 FROM jobs WHERE source=? LIMIT 1", (source,)).fetchone() is not None

import logging
import re
import pathlib
import time

import yaml

from .adapters import ADAPTERS
from .filters import keep
from .notify import notify
from .notion import add_to_notion
from .store import Store

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger("scraper")


class _RedactSecrets(logging.Filter):
    """httpx logs full request URLs; Telegram puts the bot token in the URL path."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.msg = re.sub(r"/bot[^/\s]+/", "/bot***/", record.getMessage())
        record.args = ()
        return True


logging.getLogger("httpx").addFilter(_RedactSecrets())


def main() -> None:
    root = pathlib.Path(__file__).resolve().parent.parent
    targets = yaml.safe_load((root / "targets.yaml").read_text())["targets"]
    store = Store(str(root / "jobs.db"))
    for t in targets:
        try:
            jobs = ADAPTERS[t["platform"]].fetch(t)
        except Exception:
            log.exception("adapter failed for %s", t.get("name"))
            continue
        kept = jobs if t.get("skip_keyword_filter") else [j for j in jobs if keep(j.title, t.get("exclude_senior", False))]
        if t.get("location_include"):
            loc = re.compile(t["location_include"], re.I)
            kept = [j for j in kept if loc.search(j.location)]
        new = store.insert_new(kept)  # a newly added source sends all its current matches
        log.info("%s: fetched=%d kept=%d new=%d", t["name"], len(jobs), len(kept), len(new))
        notify(new)
        add_to_notion(new)
        time.sleep(2)


if __name__ == "__main__":
    main()

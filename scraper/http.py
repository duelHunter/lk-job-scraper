import httpx

HEADERS = {"User-Agent": "lk-job-scraper/0.1 (personal job alert tool)", "Accept": "application/json, text/html"}


def get(url: str, **kw) -> httpx.Response:
    r = httpx.get(url, headers=HEADERS, timeout=30, follow_redirects=True, **kw)
    r.raise_for_status()
    return r


def post(url: str, **kw) -> httpx.Response:
    r = httpx.post(url, headers=HEADERS, timeout=30, **kw)
    r.raise_for_status()
    return r

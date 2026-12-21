import json
import pathlib

from scraper.adapters.getro import GetroAdapter
from scraper.adapters.manatal import ManatalAdapter
from scraper.adapters.n99x import N99xAdapter
from scraper.adapters.remotive import RemotiveAdapter
from scraper.adapters.teamtailor import TeamtailorAdapter
from scraper.adapters.workday import WorkdayAdapter

FX = pathlib.Path(__file__).parent / "fixtures"
text = lambda n: (FX / n).read_text(encoding="utf8")


def test_manatal():
    jobs = ManatalAdapter.parse(text("manatal.html"), {"slug": "ilabs", "name": "iLabs"})
    assert jobs and all(j.title and j.url.startswith("https://www.careers-page.com/ilabs/job/") for j in jobs)
    assert len({j.external_id for j in jobs}) == len(jobs)


def test_99x():
    jobs = N99xAdapter.parse(text("99x.html"), {})
    assert any("DevOps" in j.title for j in jobs)
    assert all(j.location == "Sri Lanka" for j in jobs)


def test_workday():
    jobs = WorkdayAdapter.parse(json.loads(text("workday.json")),
                                {"host": "lseg.wd3.myworkdayjobs.com", "tenant": "lseg", "site": "Careers", "name": "LSEG"})
    assert jobs and jobs[0].url.startswith("https://lseg.wd3.myworkdayjobs.com/Careers/job/")


def test_getro_excludes_org():
    d = json.loads(text("getro.json"))["results"]
    t = {"network_id": 4415, "exclude_orgs": ["ifs"]}
    assert len(GetroAdapter.parse(d, {"network_id": 4415})) > len(GetroAdapter.parse(d, t))


def test_remotive():
    jobs = RemotiveAdapter.parse(json.loads(text("remotive.json")))
    assert jobs and jobs[0].source == "remotive"


def test_teamtailor():
    jobs = TeamtailorAdapter.parse(text("teamtailor.html"), {"subdomain": "cambio", "name": "Cambio"})
    assert jobs and jobs[0].title


def test_workday_url_base():
    d = {"jobPostings": [{"title": "Software Engineer", "externalPath": "/job/X/Se_R1", "locationsText": "Sysco LABS - Sri Lanka", "bulletFields": ["R1"]}]}
    t = {"host": "wd5.myworkdaysite.com", "tenant": "sysco", "site": "syscocareers",
         "url_base": "https://wd5.myworkdaysite.com/recruiting/sysco/syscocareers"}
    assert WorkdayAdapter.parse(d, t)[0].url == "https://wd5.myworkdaysite.com/recruiting/sysco/syscocareers/job/X/Se_R1"


def test_manatal_title_strips_icon_tags():
    html = ('<li class="media"><a href="/x/job/A1" class="t"><h5 lang="en">  Head of Ops\n'
            '<i class="fas fa-bookmark"></i>\n</h5></a></li>')
    assert ManatalAdapter.parse(html, {"slug": "x"})[0].title == "Head of Ops"


from scraper.adapters.pagewatch import PageWatchAdapter
from scraper.adapters.rooster import RoosterAdapter

INOVA = {"name": "Inova", "url": "https://x", "section_start": "Available Positions",
         "section_end": "Quick Links", "empty_text": "No available positions"}


def test_rooster():
    jobs = RoosterAdapter.parse(text("rooster.html"), {"company_id": 14427, "name": "Tiqri"})
    assert jobs and jobs[0].url.startswith("https://rooster.jobs/jobs/")
    assert any("Sri Lanka" in j.location for j in jobs)


def test_pagewatch_empty_then_changed():
    assert PageWatchAdapter.parse(text("inova.html"), INOVA) == []
    changed = text("inova.html").replace("No available positions at the moment.", "Software Engineer - Apply now")
    jobs = PageWatchAdapter.parse(changed, INOVA)
    assert len(jobs) == 1 and "positions may be open" in jobs[0].title


def test_pagewatch_layout_change_raises():
    import pytest
    with pytest.raises(ValueError):
        PageWatchAdapter.parse("<html>nothing here</html>", INOVA)


def test_lever():
    from scraper.adapters.lever import LeverAdapter
    jobs = LeverAdapter.parse(json.loads(text("lever.json")), {"account": "x", "name": "Dijital Team"})
    assert len(jobs) == 3 and all(j.url.startswith("https://jobs.lever.co/") for j in jobs)
    assert all(len(j.posted_at) == 10 for j in jobs)


def test_rootcode():
    from scraper.adapters.rootcode import RootcodeAdapter
    jobs = RootcodeAdapter.parse(json.loads(text("rootcode.json")), {"name": "Rootcode"})
    intern = next(j for j in jobs if j.external_id == "1206830")
    assert intern.location == "Colombo, Sri Lanka"
    assert intern.url == "https://rootcode.ai/careers/intern-software-engineer-fullstack-1206830"


def test_nable():
    from scraper.adapters.nable import NableAdapter
    jobs = NableAdapter.parse(text("nable.html"), {"name": "N-able"})
    assert len(jobs) == 2 and all(j.title and j.location == "Colombo Sri-Lanka" for j in jobs)
    assert all(j.url == f"https://www.n-able.biz/careers/#job-{j.external_id}" for j in jobs)


def test_teamtailor_rss():
    from scraper.adapters.teamtailor_rss import TeamtailorRssAdapter
    xml = b"""<rss xmlns:tt="https://teamtailor.com/locations"><channel><item>
      <title>AI Automation Developer</title>
      <pubDate>Tue, 08 Dec 2026 01:13:32 +0800</pubDate>
      <link>https://careers.example.com/jobs/123-ai-automation-developer</link>
      <tt:locations><tt:location><tt:city>Colombo</tt:city><tt:country>Sri Lanka</tt:country></tt:location></tt:locations>
    </item></channel></rss>"""
    [job] = TeamtailorRssAdapter.parse(xml, {"domain": "careers.example.com", "name": "X"})
    assert (job.external_id, job.location, job.posted_at) == ("123", "Colombo, Sri Lanka", "2026-12-08")


def test_manatal_reads_every_page(monkeypatch):
    from types import SimpleNamespace
    from scraper.adapters import manatal

    card = '<li><a href="/x/job/{0}"><h5>Job {0}</h5></a></li>'
    pages = {1: card.format("A") + '<a href="?page=2">2</a>', 2: card.format("B") + '<a href="?page=1">1</a>'}
    monkeypatch.setattr(manatal, "get", lambda url, params: SimpleNamespace(text=pages[params["page"]]))
    ids = lambda **opts: [j.external_id for j in ManatalAdapter().fetch({"slug": "x", **opts})]
    assert ids(all_pages=True) == ["A", "B"]
    assert ids() == ["A"]


def test_dejobs():
    from scraper.adapters.dejobs import DejobsAdapter
    xml = b"""<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
      <url><loc>https://x.jobs/colombo-lka/software-engineer-iii/AB12/job/</loc></url>
      <url><loc>https://x.jobs/noida-ind/software-engineer/CD34/job/</loc></url>
    </urlset>"""
    [job] = DejobsAdapter.parse(xml, {"domain": "x.jobs", "country": "lka", "name": "X"})
    assert (job.title, job.location, job.external_id) == ("Software Engineer III", "Colombo, LKA", "AB12")


def test_xpress_reads_every_page(monkeypatch):
    from types import SimpleNamespace
    from scraper.adapters import xpress

    def fake_get(url, params):
        ids = range(100) if params["page"] == 1 else range(100, 120)
        data = [{"jobId": i, "jobTitle": " DevOps ", "recordCount": 120} for i in ids]
        return SimpleNamespace(json=lambda: data)

    monkeypatch.setattr(xpress, "get", fake_get)
    monkeypatch.setattr(xpress.time, "sleep", lambda s: None)
    jobs = xpress.XpressAdapter().fetch({"sectors": [30]})
    assert len(jobs) == 120 and jobs[0].title == "DevOps"
    assert jobs[0].url == "https://xpress.jobs/jobs/view/0"


def test_singer():
    from scraper.adapters.singer import SingerAdapter
    html = """<section id="vacancies"><ul>
      <li class="vacancy" data-location="Colombo, Sri Lanka"><h3 class="vacancy__title"> DevOps Engineer </h3>
        <a class="btn btn--primary" href="https://star.ai.singersl.lk/apply/DEVOPS-ENG-ABC123">Apply</a></li>
      <li class="vacancy" data-location="Kandy"><h3 class="vacancy__title">Cashier</h3>
        <a class="btn btn--primary" href="https://star.ai.singersl.lk/apply/CASHIER-XYZ789">Apply</a></li>
    </ul></section>"""
    jobs = SingerAdapter.parse(html, {"name": "Singer Sri Lanka"})
    assert [(j.external_id, j.title, j.location) for j in jobs] == [
        ("DEVOPS-ENG-ABC123", "DevOps Engineer", "Colombo, Sri Lanka"), ("CASHIER-XYZ789", "Cashier", "Kandy")]


def test_new_source_sends_current_matches(monkeypatch):
    from scraper import __main__ as app
    from scraper.adapters.lever import LeverAdapter
    from scraper.store import Store

    target = {"name": "Dijital Team", "platform": "lever", "account": "x"}
    jobs = LeverAdapter.parse(json.loads(text("lever.json")), target)
    store, sent = Store(":memory:"), []
    monkeypatch.setattr(app.yaml, "safe_load", lambda *_: {"targets": [target]})
    monkeypatch.setitem(app.ADAPTERS, "lever", type("A", (), {"fetch": lambda self, t: jobs})())
    monkeypatch.setattr(app, "Store", lambda *_: store)
    monkeypatch.setattr(app, "notify", sent.extend)
    monkeypatch.setattr(app, "add_to_notion", lambda *_: None)
    monkeypatch.setattr(app.time, "sleep", lambda *_: None)
    app.main()
    app.main()  # second run must not resend
    assert sorted(j.title for j in sent) == ["DevOps Engineer", "Level 3 Azure Cloud Engineer"]

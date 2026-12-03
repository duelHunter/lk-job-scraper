from scraper.adapters.greenhouse import GreenhouseAdapter
from scraper.adapters.smartrecruiters import SmartRecruitersAdapter
from scraper.filters import keep
from scraper.store import Store


def test_filter():
    assert keep("Senior DevOps Engineer")
    assert not keep("Senior DevOps Engineer", exclude_senior=True)
    assert not keep("Senior Accountant")


def test_parsers():
    sr = SmartRecruitersAdapter.parse(
        {"content": [{"id": 1, "name": "SRE", "location": {"fullLocation": "Colombo"}}]},
        {"company_id": "X", "name": "X"})
    assert sr[0].url.endswith("/X/1")
    gh = GreenhouseAdapter.parse(
        {"jobs": [{"id": 2, "title": "Cloud", "absolute_url": "u", "location": {"name": "L"}}]},
        {"board": "b", "name": "B"})
    assert gh[0].external_id == "2"


def test_dedupe():
    s = Store(":memory:")
    jobs = GreenhouseAdapter.parse(
        {"jobs": [{"id": 2, "title": "Cloud", "absolute_url": "u"}]}, {"board": "b"})
    assert len(s.insert_new(jobs)) == 1
    assert len(s.insert_new(jobs)) == 0

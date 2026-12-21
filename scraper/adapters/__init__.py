from .dejobs import DejobsAdapter
from .getro import GetroAdapter
from .greenhouse import GreenhouseAdapter
from .lever import LeverAdapter
from .manatal import ManatalAdapter
from .n99x import N99xAdapter
from .nable import NableAdapter
from .pagewatch import PageWatchAdapter
from .remotive import RemotiveAdapter
from .rooster import RoosterAdapter
from .rootcode import RootcodeAdapter
from .singer import SingerAdapter
from .smartrecruiters import SmartRecruitersAdapter
from .teamtailor import TeamtailorAdapter
from .teamtailor_rss import TeamtailorRssAdapter
from .workday import WorkdayAdapter
from .xpress import XpressAdapter

ADAPTERS = {
    "smartrecruiters": SmartRecruitersAdapter(),
    "greenhouse": GreenhouseAdapter(),
    "manatal": ManatalAdapter(),
    "getro": GetroAdapter(),
    "workday": WorkdayAdapter(),
    "99x": N99xAdapter(),
    "remotive": RemotiveAdapter(),
    "teamtailor": TeamtailorAdapter(),
    "rooster": RoosterAdapter(),
    "pagewatch": PageWatchAdapter(),
    "lever": LeverAdapter(),
    "rootcode": RootcodeAdapter(),
    "nable": NableAdapter(),
    "singer": SingerAdapter(),
    "xpress": XpressAdapter(),
    "dejobs": DejobsAdapter(),
    "teamtailor_rss": TeamtailorRssAdapter(),
}

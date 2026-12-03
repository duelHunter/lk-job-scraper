import re

INCLUDE = re.compile(
    r"devops|\bsre\b|site reliability|cloud|platform|linux|infrastructure|"
    r"systems? engineer|observability|software engineer|developer",
    re.I,
)
EXCLUDE = re.compile(r"\b(senior|lead|principal|head|manager|director)\b", re.I)


def keep(title: str, exclude_senior: bool = False) -> bool:
    if not INCLUDE.search(title):
        return False
    return not (exclude_senior and EXCLUDE.search(title))

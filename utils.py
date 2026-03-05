import re
from functools import cache

WHITESPACE_RE = re.compile(r"\s")


@cache
def format_id(namespace: str, id: str, tag: bool = False):
    return ("#" if tag else "") + namespace + "-" + WHITESPACE_RE.sub("_", id)

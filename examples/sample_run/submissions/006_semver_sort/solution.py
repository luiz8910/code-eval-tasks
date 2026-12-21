import re
from functools import cmp_to_key

SEMVER_RE = re.compile(
    r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-((?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?"
    r"(?:\+([0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?",
    re.ASCII,
)


def _parse(v):
    m = SEMVER_RE.fullmatch(v) if isinstance(v, str) else None
    if m is None:
        raise ValueError(f"invalid version {v!r}")
    major, minor, patch, pre, _build = m.groups()
    return (int(major), int(minor), int(patch)), (pre.split(".") if pre else None)


def _cmp_ident(x, y):
    xd, yd = x.isdigit(), y.isdigit()
    if xd and yd:
        x, y = int(x), int(y)
    elif xd != yd:
        return -1 if xd else 1
    return (x > y) - (x < y)


def compare(a, b):
    (ca, pa), (cb, pb) = _parse(a), _parse(b)
    if ca != cb:
        return -1 if ca < cb else 1
    if pa is None or pb is None:
        return (pa is None) - (pb is None)
    for x, y in zip(pa, pb):
        c = _cmp_ident(x, y)
        if c:
            return c
    return (len(pa) > len(pb)) - (len(pa) < len(pb))


def sort_versions(versions):
    for v in versions:
        _parse(v)
    return sorted(versions, key=cmp_to_key(compare))

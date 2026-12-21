# Known-bad: compares the whole pre-release as a plain string, so beta.11 < beta.2.
import re

_RE = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-([0-9A-Za-z.-]+))?(?:\+([0-9A-Za-z.-]+))?$", re.ASCII)


def _key(v):
    m = _RE.match(v) if isinstance(v, str) else None
    if not m:
        raise ValueError(v)
    core = tuple(int(x) for x in m.group(1, 2, 3))
    pre = m.group(4)
    return (core, 1, "") if pre is None else (core, 0, pre)


def compare(a, b):
    ka, kb = _key(a), _key(b)
    return (ka > kb) - (ka < kb)


def sort_versions(versions):
    return sorted(versions, key=_key)

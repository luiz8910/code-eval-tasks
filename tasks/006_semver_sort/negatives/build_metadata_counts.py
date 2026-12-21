# Known-bad: correct pre-release rules, but uses build metadata as a tie-breaker
# and lets leading zeros through in pre-release numbers.
import re

_RE = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?(?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$", re.ASCII)


def _key(v):
    m = _RE.match(v) if isinstance(v, str) else None
    if not m:
        raise ValueError(v)
    core = tuple(int(x) for x in m.group(1, 2, 3))
    pre, build = m.group(4), m.group(5) or ""
    if pre is None:
        return core, 1, (), build
    ids = tuple((0, int(p), "") if p.isdigit() else (1, 0, p) for p in pre.split("."))
    return core, 0, ids, build


def compare(a, b):
    ka, kb = _key(a), _key(b)
    return (ka > kb) - (ka < kb)


def sort_versions(versions):
    return sorted(versions, key=_key)

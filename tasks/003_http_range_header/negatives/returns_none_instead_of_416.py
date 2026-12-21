# Known-bad: treats "nothing satisfiable" the same as "malformed" and returns None.
import re

_SPEC = re.compile(r"^(?:([0-9]+)-([0-9]*)|-([0-9]+))$")


class RangeNotSatisfiable(Exception):
    pass


def parse_range(header, size):
    unit, sep, specs = header.partition("=")
    if not sep or unit.strip().lower() != "bytes":
        return None
    parts = [p.strip(" \t") for p in specs.split(",") if p.strip(" \t")]
    if not parts:
        return None
    out = []
    for p in parts:
        m = _SPEC.match(p)
        if not m:
            return None
        first, last, suffix = m.groups()
        if suffix is not None:
            n = int(suffix)
            if n and size:
                out.append((max(0, size - n), size - 1))
            continue
        a = int(first)
        b = int(last) if last else size - 1
        if b < a:
            return None
        if a < size:
            out.append((a, min(b, size - 1)))
    return out or None

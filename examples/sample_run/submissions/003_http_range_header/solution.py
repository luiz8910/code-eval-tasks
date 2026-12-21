import re


class RangeNotSatisfiable(Exception):
    """The Range header is valid, but no range overlaps the resource (HTTP 416)."""


_RANGE = re.compile(r"([0-9]*)-([0-9]*)")


def parse_range(header, size):
    unit, eq, rest = header.partition("=")
    if eq != "=" or unit.strip().lower() != "bytes":
        return None
    specs = [s.strip(" \t") for s in rest.split(",")]
    specs = [s for s in specs if s]
    if not specs:
        return None
    result = []
    for spec in specs:
        m = _RANGE.fullmatch(spec)
        if not m or (not m[1] and not m[2]):
            return None
        first, last = m[1], m[2]
        if not first:  # suffix form
            length = int(last)
            if length and size:
                result.append((max(size - length, 0), size - 1))
            continue
        start = int(first)
        end = int(last) if last else size - 1
        if last and end < start:
            return None
        if start < size:
            result.append((start, min(end, size - 1)))
    if not result:
        raise RangeNotSatisfiable(header)
    return result

import re

_SPEC = re.compile(r"^(?:(?P<first>[0-9]+)-(?P<last>[0-9]*)|-(?P<suffix>[0-9]+))")


class RangeNotSatisfiable(Exception):
    pass


def parse_range(header: str, size: int) -> list[tuple[int, int]] | None:
    unit, sep, specs = header.partition("=")
    if not sep or unit.strip().lower() != "bytes":
        return None

    parts = [p.strip(" \t") for p in specs.split(",")]
    parts = [p for p in parts if p]
    if not parts:
        return None

    ranges: list[tuple[int, int]] = []
    for part in parts:
        m = _SPEC.fullmatch(part)
        if not m:
            return None
        if m["suffix"] is not None:
            n = int(m["suffix"])
            if n > 0 and size > 0:
                ranges.append((max(0, size - n), size - 1))
            continue
        first = int(m["first"])
        last = int(m["last"]) if m["last"] else None
        if last is not None and last < first:
            return None
        if first >= size:
            continue
        end = size - 1 if last is None else min(last, size - 1)
        ranges.append((first, end))

    if not ranges:
        raise RangeNotSatisfiable(header)
    return ranges

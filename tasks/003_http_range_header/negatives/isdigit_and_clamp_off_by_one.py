# Known-bad: uses str.isdigit (accepts "²" and Arabic-Indic digits) and clamps to `size`
# instead of `size - 1`.
class RangeNotSatisfiable(Exception):
    pass


def parse_range(header, size):
    unit, sep, specs = header.partition("=")
    if not sep or unit.strip().lower() != "bytes":
        return None
    parts = [p.strip() for p in specs.split(",") if p.strip()]
    if not parts:
        return None
    out = []
    for p in parts:
        first, dash, last = p.partition("-")
        if not dash:
            return None
        if not first:
            if not last.isdigit():
                return None
            n = int(last)
            if n and size:
                out.append((max(0, size - n), size - 1))
            continue
        if not first.isdigit() or (last and not last.isdigit()):
            return None
        a = int(first)
        b = int(last) if last else size - 1
        if b < a:
            return None
        if a < size:
            out.append((a, min(b, size)))
    if not out:
        raise RangeNotSatisfiable
    return out

import math
import re
from typing import Iterable

_LINE = re.compile(
    r'(?P<ip>\S+) \S+ \S+ \[(?P<ts>[^\]]+)\] '
    r'"(?P<method>[A-Z]+) (?P<target>\S+) (?P<proto>HTTP/[0-9.]+)" '
    r'(?P<status>[0-9]{3}) (?P<bytes>[0-9]+|-) (?P<latency>[0-9]+(?:\.[0-9]+)?)',
    re.ASCII,
)
_DIGITS = re.compile(r"[0-9]+", re.ASCII)


def _normalise(target: str) -> str:
    path = re.split(r"[?#]", target, maxsplit=1)[0]
    segments = [":id" if _DIGITS.fullmatch(s) else s for s in path.split("/")]
    path = "/".join(segments)
    if len(path) > 1 and path.endswith("/"):
        path = path.rstrip("/") or "/"
    return path or "/"


def summarize(lines: Iterable[str]) -> dict:
    latencies: dict[str, list[float]] = {}
    errors: dict[str, int] = {}
    total = malformed = 0
    for raw in lines:
        line = raw.rstrip("\r\n")
        if not line.strip():
            continue
        m = _LINE.fullmatch(line)
        if not m or not 100 <= int(m["status"]) <= 599:
            malformed += 1
            continue
        key = f"{m['method']} {_normalise(m['target'])}"
        latencies.setdefault(key, []).append(float(m["latency"]))
        errors[key] = errors.get(key, 0) + (m["status"].startswith("5"))
        total += 1

    endpoints = {}
    for key in sorted(latencies):
        values = sorted(latencies[key])
        n = len(values)
        endpoints[key] = {
            "count": n,
            "error_rate": round(errors[key] / n, 4),
            "p95_ms": float(values[math.ceil(0.95 * n) - 1]),
        }
    return {"total": total, "malformed": malformed, "endpoints": endpoints}

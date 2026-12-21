# Known-bad: p95 via int(0.95 * n) index and counts 4xx as errors.
import re

_L = re.compile(r'\S+ \S+ \S+ \[[^\]]+\] "([A-Z]+) (\S+) HTTP/[0-9.]+" ([0-9]{3}) ([0-9]+|-) ([0-9]+(?:\.[0-9]+)?)', re.ASCII)


def _norm(t):
    p = re.split(r"[?#]", t, maxsplit=1)[0]
    p = "/".join(":id" if re.fullmatch(r"[0-9]+", s) else s for s in p.split("/"))
    return p.rstrip("/") or "/"


def summarize(lines):
    lat, err, total, bad = {}, {}, 0, 0
    for raw in lines:
        line = raw.rstrip("\r\n")
        if not line.strip():
            continue
        m = _L.fullmatch(line)
        if not m or not 100 <= int(m[3]) <= 599:
            bad += 1
            continue
        k = f"{m[1]} {_norm(m[2])}"
        lat.setdefault(k, []).append(float(m[5]))
        err[k] = err.get(k, 0) + (int(m[3]) >= 400)
        total += 1
    eps = {}
    for k, v in lat.items():
        v.sort()
        eps[k] = {"count": len(v), "error_rate": round(err[k] / len(v), 4),
                  "p95_ms": float(v[min(len(v) - 1, int(0.95 * len(v)))])}
    return {"total": total, "malformed": bad, "endpoints": eps}

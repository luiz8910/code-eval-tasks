# Known-bad: splits on spaces, keeps the query string, and raises on bad numbers.
import math


def summarize(lines):
    lat, err, total, bad = {}, {}, 0, 0
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        parts = line.split(" ")
        if len(parts) != 11:
            bad += 1
            continue
        method, target, status, latency = parts[5].strip('"'), parts[6], int(parts[8]), float(parts[10])
        path = "/".join(":id" if s.isdigit() else s for s in target.split("/")).rstrip("/") or "/"
        k = f"{method} {path}"
        lat.setdefault(k, []).append(latency)
        err[k] = err.get(k, 0) + (status >= 500)
        total += 1
    eps = {}
    for k, v in lat.items():
        v.sort()
        eps[k] = {"count": len(v), "error_rate": round(err[k] / len(v), 4),
                  "p95_ms": float(v[math.ceil(0.95 * len(v)) - 1])}
    return {"total": total, "malformed": bad, "endpoints": eps}

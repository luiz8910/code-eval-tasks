# Known-bad: Kahn's algorithm with a FIFO queue (no alphabetical tie-break) and a
# CycleError that lists every stuck node instead of an actual cycle.
from collections import deque


class CycleError(ValueError):
    def __init__(self, cycle):
        super().__init__(cycle)
        self.cycle = cycle


def build_order(deps):
    nodes = {}
    for p, ds in deps.items():
        nodes.setdefault(p, set()).update(ds)
        for d in ds:
            nodes.setdefault(d, set())
    indeg = {n: len(ds) for n, ds in nodes.items()}
    users = {n: [] for n in nodes}
    for p, ds in nodes.items():
        for d in ds:
            users[d].append(p)
    q = deque(n for n in nodes if indeg[n] == 0)
    out = []
    while q:
        n = q.popleft()
        out.append(n)
        for u in users[n]:
            indeg[u] -= 1
            if indeg[u] == 0:
                q.append(u)
    if len(out) != len(nodes):
        stuck = sorted(n for n in nodes if indeg[n] > 0)
        raise CycleError(stuck + stuck[:1])
    return out

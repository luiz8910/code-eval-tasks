import heapq


class CycleError(ValueError):
    def __init__(self, cycle: list[str]):
        super().__init__("dependency cycle: " + " -> ".join(cycle))
        self.cycle = cycle


def _find_cycle(nodes: set[str], edges: dict[str, set[str]]) -> list[str]:
    """Walk dependency edges inside `nodes` (every node there has one) until a repeat."""
    start = min(nodes)
    path, seen_at = [], {}
    node = start
    while node not in seen_at:
        seen_at[node] = len(path)
        path.append(node)
        node = min(d for d in edges[node] if d in nodes)
    return path[seen_at[node]:] + [node]


def build_order(deps: dict[str, list[str]]) -> list[str]:
    edges: dict[str, set[str]] = {}
    for pkg, needs in deps.items():
        edges.setdefault(pkg, set()).update(needs)
        for d in needs:
            edges.setdefault(d, set())

    dependents: dict[str, list[str]] = {n: [] for n in edges}
    remaining = {n: len(needs) for n, needs in edges.items()}
    for pkg, needs in edges.items():
        for d in needs:
            dependents[d].append(pkg)

    ready = [n for n, count in remaining.items() if count == 0]
    heapq.heapify(ready)
    order: list[str] = []
    while ready:
        node = heapq.heappop(ready)
        order.append(node)
        for parent in dependents[node]:
            remaining[parent] -= 1
            if remaining[parent] == 0:
                heapq.heappush(ready, parent)

    if len(order) != len(edges):
        stuck = {n for n, count in remaining.items() if count > 0}
        raise CycleError(_find_cycle(stuck, edges))
    return order

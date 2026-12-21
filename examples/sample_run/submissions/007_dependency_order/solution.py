class CycleError(ValueError):
    def __init__(self, cycle):
        super().__init__(" -> ".join(cycle))
        self.cycle = cycle


def build_order(deps):
    graph = {}
    for pkg, needs in deps.items():
        graph.setdefault(pkg, set()).update(needs)
        for d in needs:
            graph.setdefault(d, set())
    built, order = set(), []
    while len(order) < len(graph):
        # pick the smallest package whose dependencies are all built
        ready = sorted(p for p in graph if p not in built and graph[p] <= built)
        if ready:
            order.append(ready[0])
            built.add(ready[0])
        # BUG: when nothing is ready (a cycle) this loops forever
    return order

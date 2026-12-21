# Known-bad: recursive DFS post-order. Valid topological order but not the required
# deterministic one, recursion blows up on long chains, and it ignores cycles.
import sys


class CycleError(ValueError):
    def __init__(self, cycle):
        super().__init__(cycle)
        self.cycle = cycle


def build_order(deps):
    order, seen = [], set()

    def visit(n):
        if n in seen:
            return
        seen.add(n)
        for d in deps.get(n, []):
            visit(d)
        order.append(n)

    for pkg in deps:
        visit(pkg)
    return order

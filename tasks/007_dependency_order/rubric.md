# Rubric: 007_dependency_order

| Criterion | 0 | 1 | 2 |
|---|---|---|---|
| Ordering | dependents before dependencies | | correct topological order |
| Determinism | depends on dict or set iteration order | | min-heap of ready nodes |
| Cycle handling | infinite loop or silent partial result | error without the cycle | `CycleError` with a real cycle path |
| Scale | recursive DFS that hits the recursion limit | | iterative, O(V + E log V) |
| Completeness | drops leaf-only packages | | includes every node |

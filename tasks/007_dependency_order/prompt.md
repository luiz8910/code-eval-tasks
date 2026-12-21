# Dependency build order

A monorepo tool needs to know in which order to build packages. Implement in `solution.py`:

```python
class CycleError(ValueError):
    cycle: list[str]

def build_order(deps: dict[str, list[str]]) -> list[str]: ...
```

`deps[pkg]` lists the packages that `pkg` depends on.

1. Return every package exactly once, with each package **after** all of its dependencies.
2. Packages that only appear as dependencies (never as keys) are included too.
3. The result must be **deterministic**: whenever several packages are ready to build,
   take the alphabetically smallest one first.
4. Duplicate entries in a dependency list are harmless.
5. If there is a cycle (a self-dependency counts), raise `CycleError`. Its `cycle`
   attribute is a list of package names such as `["a", "b", "c", "a"]`: first and last are
   the same, and each package in the list depends directly on the next one.
6. Inputs can have tens of thousands of packages; avoid recursion limits and quadratic
   work.

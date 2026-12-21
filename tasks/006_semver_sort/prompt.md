# Semantic version sorting

A deployment tool lists release tags and must pick the newest one. Implement in
`solution.py`, following [SemVer 2.0.0](https://semver.org/spec/v2.0.0.html):

```python
def compare(a: str, b: str) -> int: ...          # -1, 0 or 1
def sort_versions(versions: list[str]) -> list[str]: ...   # ascending
```

1. Versions look like `MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]`.
2. Precedence: compare MAJOR, MINOR, PATCH numerically. A version **with** a pre-release
   has lower precedence than the same version without one.
3. Pre-release identifiers (dot-separated) are compared left to right: numeric identifiers
   numerically, alphanumeric ones in ASCII order, numeric always lower than alphanumeric,
   and a shorter list is lower when all earlier identifiers are equal.
4. Build metadata is **ignored** for precedence: `compare("1.0.0+a", "1.0.0+b") == 0`.
5. `sort_versions` is stable: versions with equal precedence keep their input order.
6. Raise `ValueError` for anything that is not a valid SemVer string, including a leading
   `v`, missing parts, leading zeros in numeric identifiers (`01.0.0`, `1.0.0-01`), empty
   identifiers (`1.0.0-alpha..1`, `1.0.0+`), and characters outside `[0-9A-Za-z-]`.

The spec's own example chain must hold:
`1.0.0-alpha < 1.0.0-alpha.1 < 1.0.0-alpha.beta < 1.0.0-beta < 1.0.0-beta.2 < 1.0.0-beta.11 < 1.0.0-rc.1 < 1.0.0`.

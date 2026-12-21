# HTTP `Range` header parser

A file download endpoint needs to support resumable downloads. Implement in `solution.py`:

```python
class RangeNotSatisfiable(Exception): ...

def parse_range(header: str, size: int) -> list[tuple[int, int]] | None: ...
```

`size` is the length of the file in bytes. Return a list of **inclusive** `(start, end)`
byte positions, in the order they were requested.

Behaviour (a simplified RFC 9110 section 14):

- The unit before `=` must be `bytes`, case-insensitive. Any other unit: return `None`
  (the server ignores the header and sends the whole file).
- After `=` comes a comma-separated list of range specs. Spaces and tabs around
  specs are allowed. Empty list elements are ignored (`"bytes=0-1, ,5-6"`), but at least
  one spec must be present.
- `first-last`: both decimal digits only. If `last < first` the header is invalid.
  `last` is clamped to `size - 1`.
- `first-`: from `first` to the end of the file.
- `-suffix`: the last `suffix` bytes. A suffix larger than the file means the whole file.
- A spec whose `first >= size`, or a `-0` suffix, is **unsatisfiable**: skip it.
- If the header is syntactically invalid anywhere (signs, letters, missing `=`, `last < first`,
  `"-"` alone, ...), return `None`.
- If the header is valid but **no** spec is satisfiable, raise `RangeNotSatisfiable`
  (the server will answer 416). A file of size 0 can never satisfy a range.
- Do not merge or reorder ranges.

Examples for `size=1000`:

| header | result |
|---|---|
| `bytes=0-499` | `[(0, 499)]` |
| `bytes=500-` | `[(500, 999)]` |
| `bytes=-200` | `[(800, 999)]` |
| `bytes=0-0,-1` | `[(0, 0), (999, 999)]` |
| `items=0-5` | `None` |
| `bytes=2000-` | raises `RangeNotSatisfiable` |

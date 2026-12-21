# JSON Patch

A `PATCH /resources/{id}` endpoint accepts `application/json-patch+json`. Implement in
`solution.py`:

```python
class PatchError(ValueError): ...

def apply_patch(document, patch: list[dict]): ...
```

Follow RFC 6902 with JSON Pointers from RFC 6901:

1. Support `add`, `remove`, `replace`, `move`, `copy` and `test`. Unknown ops, missing
   members (`path`, `value`, `from`) or a patch that is not a list of objects: `PatchError`.
2. Pointers: `""` is the whole document; otherwise they start with `/`. In each token
   `~1` means `/` and `~0` means `~` (so `"~01"` is the key `"~1"`). Any other `~` use is
   invalid.
3. Arrays: indexes are decimal without leading zeros (`"0"`, `"12"`, not `"01"`, `"-1"`).
   `add` accepts an index equal to the length and `"-"` (append). Other operations need an
   existing index.
4. `add` on an object member that exists replaces it; `add` needs the **parent** to exist.
   `remove`/`replace` need the target to exist.
5. `move` and `copy` read `from`; `move` to a location inside `from` itself is an error
   (`from` `/a`, `path` `/a/b`). Moving a value to the same path is a no-op.
6. `test` compares with JSON semantics: `true` is **not** equal to `1`, `1` equals `1.0`,
   objects compare without key order, arrays with order. A failed test is a `PatchError`.
7. The patch is **atomic** and the input is **never mutated**: return a new document, and
   if any operation fails, raise `PatchError` and leave `document` exactly as it was.

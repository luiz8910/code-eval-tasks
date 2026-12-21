# Rubric: 009_json_patch

| Criterion | 0 | 1 | 2 |
|---|---|---|---|
| Pointer parsing | wrong unescape order (`~0` before `~1`) | | correct, rejects bad `~` and leading zeros |
| Immutability and atomicity | mutates caller's document | shallow copy only | deep copy, failure leaves input untouched |
| `test` equality | Python `==` (`True == 1`) | | type-aware JSON equality |
| Array rules | `"-"` accepted for replace/remove, off-by-one at length | | exact per-op rules |
| Error model | KeyError/IndexError leak out | | everything surfaces as `PatchError` |

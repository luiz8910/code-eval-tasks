# Rubric: 003_http_range_header

| Criterion | 0 | 1 | 2 |
|---|---|---|---|
| Three-way outcome | conflates "ignore" (`None`) and "416" | | distinct `None` vs exception |
| Clamping and suffix math | off-by-one at `size - 1` | | exact, incl. suffix > size |
| Strict syntax | accepts `+5`, ` 5 ` inside numbers, unicode digits | | ASCII digits only, whole header rejected on any bad spec |
| Structure | one large regex nobody can read | | small per-spec parser, clear names |

Watch for `str.isdigit()`: it accepts characters like `"²"`. Prefer a regex with `[0-9]`.

# Rubric: 005_invoice_totals

| Criterion | 0 | 1 | 2 |
|---|---|---|---|
| Exactness | floats used at any step | | `Decimal` from strings only |
| Rounding mode | banker's rounding (default `quantize`) | | explicit `ROUND_HALF_UP` |
| Where tax is rounded | per line | | once, on the subtotal |
| Validation | accepts `True` as qty, floats as price, `NaN` | partial | all listed cases |
| Output shape | numbers instead of strings, missing trailing zeros | | `"0.00"` format everywhere |

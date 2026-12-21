# Invoice totals

Billing needs a function that turns invoice lines into totals. Money must be exact: no
floats anywhere. Implement in `solution.py`:

```python
def compute_invoice(lines: list[dict], tax_rate: str) -> dict: ...
```

Each line is `{"sku": str, "qty": int, "unit_price": str, "discount_pct": str (optional)}`.

1. Line amount = `qty * unit_price * (1 - discount_pct / 100)`, rounded to cents
   **half up** (`0.125` becomes `0.13`). Round each line on its own.
2. `subtotal` = sum of the rounded line amounts.
3. `tax` = `subtotal * tax_rate`, rounded half up **once**, on the subtotal.
4. `total` = `subtotal + tax`.
5. Return strings with exactly two decimals:
   `{"lines": [{"sku": ..., "amount": "12.30"}, ...], "subtotal": "...", "tax": "...", "total": "..."}`.
   Keep lines in input order. No lines means all totals are `"0.00"`.
6. Raise `ValueError` when:
   - `qty` is not an `int` (a `bool` is not accepted) or is `<= 0`;
   - `unit_price` is not a `str`, does not parse as a finite decimal, or is negative;
   - `discount_pct` is present but not a decimal string between `0` and `100` inclusive;
   - `tax_rate` is not a decimal string `>= 0`.

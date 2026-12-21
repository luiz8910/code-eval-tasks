# Known-bad: does the arithmetic in floats and only converts at the end.
from decimal import ROUND_HALF_UP, Decimal


def compute_invoice(lines, tax_rate):
    rate = float(tax_rate)
    if rate < 0 or rate != rate:
        raise ValueError
    out, subtotal = [], 0.0
    for ln in lines:
        qty = ln.get("qty")
        if not isinstance(qty, int) or isinstance(qty, bool) or qty <= 0:
            raise ValueError
        if not isinstance(ln.get("unit_price"), str):
            raise ValueError
        price = float(ln["unit_price"])
        if price < 0 or price != price or price in (float("inf"),):
            raise ValueError
        disc = float(ln.get("discount_pct", "0"))
        if not isinstance(ln.get("discount_pct", "0"), str) or not 0 <= disc <= 100:
            raise ValueError
        amt = Decimal(qty * price * (1 - disc / 100)).quantize(Decimal("0.01"), ROUND_HALF_UP)
        subtotal += float(amt)
        out.append({"sku": ln.get("sku"), "amount": str(amt)})
    sub = Decimal(subtotal).quantize(Decimal("0.01"), ROUND_HALF_UP)
    tax = (sub * Decimal(rate)).quantize(Decimal("0.01"), ROUND_HALF_UP)
    return {"lines": out, "subtotal": str(sub), "tax": str(tax), "total": str(sub + tax)}

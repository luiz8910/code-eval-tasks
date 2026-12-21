# Known-bad: uses quantize() with the default ROUND_HALF_EVEN and taxes each line.
from decimal import Decimal, InvalidOperation

C = Decimal("0.01")


def _d(v):
    if not isinstance(v, str):
        raise ValueError
    try:
        d = Decimal(v)
    except InvalidOperation:
        raise ValueError from None
    if not d.is_finite():
        raise ValueError
    return d


def compute_invoice(lines, tax_rate):
    rate = _d(tax_rate)
    if rate < 0:
        raise ValueError
    out, subtotal, tax = [], Decimal(0), Decimal(0)
    for ln in lines:
        qty = ln.get("qty")
        if not isinstance(qty, int) or isinstance(qty, bool) or qty <= 0:
            raise ValueError
        price = _d(ln.get("unit_price"))
        if price < 0:
            raise ValueError
        disc = _d(ln["discount_pct"]) if "discount_pct" in ln else Decimal(0)
        if not 0 <= disc <= 100:
            raise ValueError
        amt = (qty * price * (1 - disc / 100)).quantize(C)
        subtotal += amt
        tax += (amt * rate).quantize(C)
        out.append({"sku": ln.get("sku"), "amount": str(amt)})
    return {"lines": out, "subtotal": str(subtotal.quantize(C)), "tax": str(tax.quantize(C)),
            "total": str((subtotal + tax).quantize(C))}

from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

CENT = Decimal("0.01")


def _decimal(value, name: str) -> Decimal:
    if not isinstance(value, str):
        raise ValueError(f"{name} must be a decimal string")
    try:
        d = Decimal(value)
    except InvalidOperation:
        raise ValueError(f"{name} is not a decimal: {value!r}") from None
    if not d.is_finite():
        raise ValueError(f"{name} must be finite")
    return d


def _money(d: Decimal) -> str:
    return str(d.quantize(CENT, rounding=ROUND_HALF_UP))


def compute_invoice(lines: list[dict], tax_rate: str) -> dict:
    rate = _decimal(tax_rate, "tax_rate")
    if rate < 0:
        raise ValueError("tax_rate must not be negative")

    out_lines = []
    subtotal = Decimal("0")
    for line in lines:
        qty = line.get("qty")
        if not isinstance(qty, int) or isinstance(qty, bool) or qty <= 0:
            raise ValueError("qty must be a positive integer")
        price = _decimal(line.get("unit_price"), "unit_price")
        if price < 0:
            raise ValueError("unit_price must not be negative")
        discount = Decimal("0")
        if "discount_pct" in line:
            discount = _decimal(line["discount_pct"], "discount_pct")
            if not Decimal("0") <= discount <= Decimal("100"):
                raise ValueError("discount_pct must be between 0 and 100")
        amount = (qty * price * (1 - discount / 100)).quantize(CENT, rounding=ROUND_HALF_UP)
        subtotal += amount
        out_lines.append({"sku": line.get("sku"), "amount": str(amount)})

    tax = (subtotal * rate).quantize(CENT, rounding=ROUND_HALF_UP)
    return {
        "lines": out_lines,
        "subtotal": _money(subtotal),
        "tax": _money(tax),
        "total": _money(subtotal + tax),
    }

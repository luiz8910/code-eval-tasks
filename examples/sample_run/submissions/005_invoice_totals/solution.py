from decimal import Decimal, InvalidOperation

TWO_PLACES = Decimal("0.01")


def _parse(value, field):
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a string")
    try:
        number = Decimal(value)
    except InvalidOperation:
        raise ValueError(f"bad {field}") from None
    if not number.is_finite():
        raise ValueError(f"bad {field}")
    return number


def compute_invoice(lines, tax_rate):
    rate = _parse(tax_rate, "tax_rate")
    if rate < 0:
        raise ValueError("negative tax rate")
    result_lines, subtotal = [], Decimal("0.00")
    for item in lines:
        qty = item.get("qty")
        if type(qty) is not int or qty <= 0:
            raise ValueError("qty must be a positive int")
        price = _parse(item.get("unit_price"), "unit_price")
        if price < 0:
            raise ValueError("negative price")
        discount = _parse(item.get("discount_pct", "0"), "discount_pct")
        if not 0 <= discount <= 100:
            raise ValueError("discount out of range")
        amount = (qty * price * (100 - discount) / 100).quantize(TWO_PLACES)
        subtotal += amount
        result_lines.append({"sku": item.get("sku"), "amount": f"{amount}"})
    tax = (subtotal * rate).quantize(TWO_PLACES)
    total = subtotal + tax
    return {"lines": result_lines, "subtotal": f"{subtotal.quantize(TWO_PLACES)}",
            "tax": f"{tax}", "total": f"{total.quantize(TWO_PLACES)}"}

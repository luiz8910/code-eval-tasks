import pytest

from solution import compute_invoice


def line(sku="A", qty=1, price="1.00", **extra):
    return {"sku": sku, "qty": qty, "unit_price": price, **extra}


def test_simple_invoice():
    inv = compute_invoice([line("A", 2, "10.00"), line("B", 1, "5.50")], "0.10")
    assert inv == {
        "lines": [{"sku": "A", "amount": "20.00"}, {"sku": "B", "amount": "5.50"}],
        "subtotal": "25.50",
        "tax": "2.55",
        "total": "28.05",
    }


def test_empty_invoice():
    assert compute_invoice([], "0.2") == {"lines": [], "subtotal": "0.00", "tax": "0.00", "total": "0.00"}


def test_line_rounding_is_half_up_not_bankers():
    inv = compute_invoice([line(price="0.125")], "0")
    assert inv["lines"][0]["amount"] == "0.13"
    inv = compute_invoice([line(price="0.145")], "0")
    assert inv["lines"][0]["amount"] == "0.15"


def test_no_float_drift():
    # float(1.005) is 1.00499999..., which would round down to 1.00.
    inv = compute_invoice([line(price="1.005")], "0")
    assert inv["lines"][0]["amount"] == "1.01"
    inv = compute_invoice([line(qty=3, price="0.10")], "0")
    assert inv["subtotal"] == "0.30"


def test_tax_rounded_once_on_subtotal():
    inv = compute_invoice([line("A", 1, "1.00"), line("B", 1, "1.00")], "0.125")
    assert inv["tax"] == "0.25"  # per-line rounding would give 0.13 + 0.13 = 0.26
    assert inv["total"] == "2.25"


def test_tax_half_up():
    inv = compute_invoice([line(price="0.50")], "0.25")
    assert inv["tax"] == "0.13"


def test_discount():
    inv = compute_invoice([line(qty=3, price="9.99", discount_pct="15")], "0")
    # 3 * 9.99 * 0.85 = 25.4745 -> 25.47
    assert inv["lines"][0]["amount"] == "25.47"
    inv = compute_invoice([line(price="10", discount_pct="100")], "0.2")
    assert inv["total"] == "0.00"


def test_output_always_has_two_decimals():
    inv = compute_invoice([line(price="7")], "0")
    assert inv["lines"][0]["amount"] == "7.00"
    assert inv["total"] == "7.00"


def test_large_quantities_stay_exact():
    inv = compute_invoice([line(qty=1_000_000, price="19.99")], "0.0725")
    assert inv["subtotal"] == "19990000.00"
    assert inv["tax"] == "1449275.00"


@pytest.mark.parametrize(
    "bad",
    [
        line(qty=0),
        line(qty=-1),
        line(qty=True),
        line(qty=1.0),
        line(qty="2"),
        line(price=1.5),
        line(price="-0.01"),
        line(price="abc"),
        line(price="NaN"),
        line(price="Infinity"),
        line(discount_pct="101"),
        line(discount_pct="-1"),
        line(discount_pct=10),
    ],
)
def test_invalid_lines(bad):
    with pytest.raises(ValueError):
        compute_invoice([bad], "0.1")


@pytest.mark.parametrize("rate", ["-0.1", "x", 0.1, "NaN"])
def test_invalid_tax_rate(rate):
    with pytest.raises(ValueError):
        compute_invoice([line()], rate)

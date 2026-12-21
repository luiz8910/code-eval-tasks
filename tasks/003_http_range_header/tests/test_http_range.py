import pytest

from solution import RangeNotSatisfiable, parse_range

SIZE = 1000


@pytest.mark.parametrize(
    "header, expected",
    [
        ("bytes=0-499", [(0, 499)]),
        ("bytes=500-999", [(500, 999)]),
        ("bytes=500-", [(500, 999)]),
        ("bytes=-200", [(800, 999)]),
        ("bytes=0-0,-1", [(0, 0), (999, 999)]),
        ("bytes=999-999", [(999, 999)]),
        ("BYTES=0-1", [(0, 1)]),
        ("bytes=0-1 , 5-6", [(0, 1), (5, 6)]),
        ("bytes=\t0-1,\t5-6", [(0, 1), (5, 6)]),
        ("bytes=0-1, ,5-6,", [(0, 1), (5, 6)]),
        ("bytes=900-100000", [(900, 999)]),
        ("bytes=-5000", [(0, 999)]),
        ("bytes=10-20,0-5,15-30", [(10, 20), (0, 5), (15, 30)]),
    ],
)
def test_valid_ranges(header, expected):
    assert parse_range(header, SIZE) == expected


def test_end_is_clamped_to_last_byte():
    assert parse_range("bytes=0-1000", SIZE) == [(0, 999)]


def test_unsatisfiable_specs_are_skipped_when_others_are_fine():
    assert parse_range("bytes=5000-6000,0-1", SIZE) == [(0, 1)]
    assert parse_range("bytes=-0,0-1", SIZE) == [(0, 1)]


@pytest.mark.parametrize(
    "header",
    ["bytes=1000-", "bytes=1000-1001", "bytes=-0", "bytes=2000-,3000-4000"],
)
def test_nothing_satisfiable_raises(header):
    with pytest.raises(RangeNotSatisfiable):
        parse_range(header, SIZE)


def test_empty_file_is_never_satisfiable():
    with pytest.raises(RangeNotSatisfiable):
        parse_range("bytes=0-", 0)
    with pytest.raises(RangeNotSatisfiable):
        parse_range("bytes=-10", 0)


@pytest.mark.parametrize(
    "header",
    [
        "items=0-5",
        "bytes 0-5",
        "bytes=",
        "bytes= , ",
        "bytes=-",
        "bytes=5-4",
        "bytes=abc",
        "bytes=+1-5",
        "bytes=1-+5",
        "bytes=1--5",
        "bytes=0-1,x-2",
        "bytes=0-1,5-3",
        "bytes=0x10-20",
        "bytes=1 2-3",
        "bytes=0-1\n",
        "bytes=\u00b2-5",
        "bytes=\u0661-5",
        "",
    ],
)
def test_invalid_headers_are_ignored(header):
    assert parse_range(header, SIZE) is None


def test_invalid_beats_unsatisfiable():
    # One bad spec poisons the whole header, even if the rest would be a 416.
    assert parse_range("bytes=5000-,oops", SIZE) is None


def test_rangenotsatisfiable_is_an_exception_type():
    assert issubclass(RangeNotSatisfiable, Exception)

import random

import pytest

from solution import compare, sort_versions

SPEC_CHAIN = [
    "1.0.0-alpha",
    "1.0.0-alpha.1",
    "1.0.0-alpha.beta",
    "1.0.0-beta",
    "1.0.0-beta.2",
    "1.0.0-beta.11",
    "1.0.0-rc.1",
    "1.0.0",
]


def test_spec_example_chain_pairwise():
    for lo, hi in zip(SPEC_CHAIN, SPEC_CHAIN[1:]):
        assert compare(lo, hi) == -1, (lo, hi)
        assert compare(hi, lo) == 1, (hi, lo)


def test_spec_example_chain_sorted_from_shuffle():
    shuffled = SPEC_CHAIN[:]
    random.Random(7).shuffle(shuffled)
    assert sort_versions(shuffled) == SPEC_CHAIN


def test_numeric_core_is_numeric_not_lexical():
    assert sort_versions(["1.10.0", "1.2.0", "1.9.9", "10.0.0", "2.0.0"]) == [
        "1.2.0", "1.9.9", "1.10.0", "2.0.0", "10.0.0",
    ]


def test_release_beats_prerelease():
    assert compare("2.0.0-rc.99", "2.0.0") == -1
    assert compare("2.0.0", "1.9.9") == 1


def test_numeric_identifier_lower_than_alphanumeric():
    assert compare("1.0.0-1", "1.0.0-a") == -1
    assert compare("1.0.0-999", "1.0.0-0a") == -1


def test_alphanumeric_uses_ascii_order():
    assert compare("1.0.0-Beta", "1.0.0-alpha") == -1  # uppercase sorts first in ASCII
    assert compare("1.0.0-a-b", "1.0.0-a.b") == 1    # one identifier 'a-b' vs 'a' then 'b'


def test_build_metadata_ignored():
    assert compare("1.0.0+build.1", "1.0.0+build.2") == 0
    assert compare("1.0.0-alpha+x", "1.0.0-alpha") == 0


def test_sort_is_stable_for_equal_precedence():
    data = ["1.0.0+b", "0.9.0", "1.0.0+a", "1.0.0"]
    assert sort_versions(data) == ["0.9.0", "1.0.0+b", "1.0.0+a", "1.0.0"]


def test_equal_versions():
    assert compare("3.4.5", "3.4.5") == 0


def test_large_numbers():
    assert compare("1.0.0-12345678901234567890", "1.0.0-12345678901234567891") == -1


@pytest.mark.parametrize(
    "bad",
    [
        "v1.2.3",
        "1.2",
        "1.2.3.4",
        "01.2.3",
        "1.02.3",
        "1.2.03",
        "1.2.3-01",
        "1.2.3-alpha..1",
        "1.2.3-",
        "1.2.3+",
        "1.2.3+a..b",
        "1.2.3-alpha_1",
        "1.2.3 ",
        "1.2.3\n",
        " 1.2.3",
        "1.2.3-\u00e9",
        "\u0661.2.3",
        "",
    ],
)
def test_invalid_versions(bad):
    with pytest.raises(ValueError):
        compare(bad, "1.0.0")


def test_sort_rejects_invalid_entries():
    with pytest.raises(ValueError):
        sort_versions(["1.0.0", "latest"])


def test_valid_edge_forms():
    assert compare("0.0.0", "0.0.0-0") == 1
    assert compare("1.0.0-0a", "1.0.0-0b") == -1
    assert compare("1.0.0-alpha.0", "1.0.0-alpha.0.0") == -1
    assert compare("1.0.0+001", "1.0.0") == 0  # leading zeros are fine in build metadata

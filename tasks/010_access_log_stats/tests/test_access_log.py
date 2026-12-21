import pytest

from solution import summarize


def log(method="GET", target="/api/users", status=200, latency="10", size="512"):
    return f'203.0.113.9 - - [21/Dec/2026:10:00:01 +0000] "{method} {target} HTTP/1.1" {status} {size} {latency}'


def test_single_line():
    out = summarize([log()])
    assert out == {
        "total": 1,
        "malformed": 0,
        "endpoints": {"GET /api/users": {"count": 1, "error_rate": 0.0, "p95_ms": 10.0}},
    }


def test_numeric_segments_and_query_are_normalised():
    out = summarize([
        log(target="/api/users/42?expand=1"),
        log(target="/api/users/7/"),
        log(target="/api/users/7#frag"),
        log(target="/api/v2/orders/0099/items/3"),
    ])
    assert set(out["endpoints"]) == {"GET /api/users/:id", "GET /api/v2/orders/:id/items/:id"}
    assert out["endpoints"]["GET /api/users/:id"]["count"] == 3


def test_mixed_segments_are_not_ids():
    out = summarize([log(target="/files/report2026"), log(target="/v1/a1b2")])
    assert set(out["endpoints"]) == {"GET /files/report2026", "GET /v1/a1b2"}


def test_root_path_stays_root():
    out = summarize([log(target="/"), log(target="/?q=1")])
    assert out["endpoints"]["GET /"]["count"] == 2


def test_methods_are_separate_endpoints():
    out = summarize([log("GET", "/items"), log("POST", "/items")])
    assert set(out["endpoints"]) == {"GET /items", "POST /items"}


def test_error_rate_counts_only_5xx():
    lines = [log(status=s) for s in (200, 404, 500, 503, 201, 429, 302, 502)]
    stats = summarize(lines)["endpoints"]["GET /api/users"]
    assert stats["error_rate"] == 0.375


def test_error_rate_rounding():
    lines = [log(status=500)] + [log(status=200)] * 2
    assert summarize(lines)["endpoints"]["GET /api/users"]["error_rate"] == 0.3333


@pytest.mark.parametrize(
    "n, expected",
    [(1, 1.0), (2, 2.0), (10, 10.0), (19, 19.0), (20, 19.0), (21, 20.0), (100, 95.0), (101, 96.0)],
)
def test_p95_nearest_rank(n, expected):
    lines = [log(latency=str(v)) for v in range(n, 0, -1)]  # unsorted input
    assert summarize(lines)["endpoints"]["GET /api/users"]["p95_ms"] == expected


def test_p95_is_float_and_handles_decimals():
    out = summarize([log(latency="12.75"), log(latency="0.5")])
    p95 = out["endpoints"]["GET /api/users"]["p95_ms"]
    assert isinstance(p95, float) and p95 == 12.75


@pytest.mark.parametrize(
    "bad",
    [
        "garbage",
        log(status="20"),
        log(status="2000"),
        log(status="099"),
        log(status="600"),
        log(status="abc"),
        log(latency="-5"),
        log(latency="fast"),
        log(latency="1e3"),
        log(size="12kb"),
        log(method="get"),
        '203.0.113.9 - - [21/Dec/2026:10:00:01 +0000] "GET /x" 200 1 2',
        log() + " extra",
    ],
)
def test_malformed_lines_are_counted_not_raised(bad):
    out = summarize([bad, log()])
    assert out["malformed"] == 1
    assert out["total"] == 1


def test_bytes_dash_is_valid():
    assert summarize([log(size="-")])["total"] == 1


def test_blank_lines_are_ignored_and_line_endings_stripped():
    out = summarize(["\n", log() + "\n", "   ", log() + "\r\n", ""])
    assert out["total"] == 2 and out["malformed"] == 0


def test_accepts_a_generator_once():
    def gen():
        for i in range(1, 6):
            yield log(latency=str(i))

    out = summarize(gen())
    assert out["endpoints"]["GET /api/users"] == {"count": 5, "error_rate": 0.0, "p95_ms": 5.0}


def test_empty_input():
    assert summarize([]) == {"total": 0, "malformed": 0, "endpoints": {}}

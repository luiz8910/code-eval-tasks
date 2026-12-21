import pytest

from solution import TokenBucket


class FakeClock:
    def __init__(self, t: float = 100.0):
        self.t = t

    def __call__(self) -> float:
        return self.t

    def advance(self, seconds: float) -> None:
        self.t += seconds


@pytest.fixture
def clock():
    return FakeClock()


def test_starts_full(clock):
    b = TokenBucket(5, 1, clock)
    assert b.available() == pytest.approx(5)


def test_drains_then_rejects(clock):
    b = TokenBucket(3, 1, clock)
    assert [b.allow() for _ in range(4)] == [True, True, True, False]


def test_partial_refill(clock):
    b = TokenBucket(10, 2, clock)
    assert b.allow(10)
    clock.advance(1.5)
    assert b.available() == pytest.approx(3)
    assert b.allow(3)
    assert not b.allow()


def test_refill_is_capped(clock):
    b = TokenBucket(4, 10, clock)
    assert b.allow(4)
    clock.advance(60)
    assert b.available() == pytest.approx(4)
    assert b.allow(4)
    assert not b.allow()


def test_rejected_request_consumes_nothing(clock):
    b = TokenBucket(5, 1, clock)
    assert b.allow(4)
    assert not b.allow(3)
    assert b.available() == pytest.approx(1)
    assert b.allow(1)


def test_cost_above_capacity_is_false_not_error(clock):
    b = TokenBucket(5, 1, clock)
    assert b.allow(6) is False
    assert b.available() == pytest.approx(5)


def test_fractional_refills_accumulate(clock):
    b = TokenBucket(1, 0.1, clock)
    assert b.allow()
    for _ in range(10):
        clock.advance(1)
    assert b.allow()


def test_zero_refill_rate_never_refills(clock):
    b = TokenBucket(2, 0, clock)
    assert b.allow(2)
    clock.advance(10_000)
    assert not b.allow()


def test_clock_going_backwards_adds_nothing(clock):
    b = TokenBucket(10, 1, clock)
    assert b.allow(10)
    clock.advance(-50)
    assert b.available() == pytest.approx(0)
    clock.advance(51)  # one second after the latest time seen
    assert b.available() == pytest.approx(1)


def test_clock_backwards_does_not_remove_tokens(clock):
    b = TokenBucket(10, 1, clock)
    assert b.allow(5)
    clock.advance(-3)
    assert b.available() == pytest.approx(5)


@pytest.mark.parametrize("capacity, rate", [(0, 1), (-1, 1), (5, -0.5)])
def test_invalid_construction(clock, capacity, rate):
    with pytest.raises(ValueError):
        TokenBucket(capacity, rate, clock)


@pytest.mark.parametrize("cost", [0, -1])
def test_invalid_cost(clock, cost):
    b = TokenBucket(5, 1, clock)
    with pytest.raises(ValueError):
        b.allow(cost)


def test_uses_injected_clock_not_wall_time():
    clock = FakeClock(0)
    b = TokenBucket(1, 1, clock)
    assert b.allow()
    assert not b.allow()  # no fake time passed, so no refill even if real time did

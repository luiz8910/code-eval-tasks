import pytest

from solution import LRUCache


class FakeClock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


@pytest.fixture
def clock():
    return FakeClock()


def test_get_and_default():
    c = LRUCache(2)
    c.set("a", 1)
    assert c.get("a") == 1
    assert c.get("zz") is None
    assert c.get("zz", "fallback") == "fallback"


def test_stores_falsy_values():
    c = LRUCache(3)
    c.set("zero", 0)
    c.set("none", None)
    assert c.get("zero", "x") == 0
    assert c.get("none", "x") is None
    assert "none" in c


def test_evicts_least_recently_used():
    c = LRUCache(2)
    c.set("a", 1)
    c.set("b", 2)
    c.set("c", 3)
    assert "a" not in c and "b" in c and "c" in c


def test_get_refreshes_recency():
    c = LRUCache(2)
    c.set("a", 1)
    c.set("b", 2)
    c.get("a")
    c.set("c", 3)
    assert "a" in c and "b" not in c


def test_contains_does_not_refresh_recency():
    c = LRUCache(2)
    c.set("a", 1)
    c.set("b", 2)
    assert "a" in c
    c.set("c", 3)
    assert "a" not in c


def test_updating_existing_key_never_evicts():
    c = LRUCache(2)
    c.set("a", 1)
    c.set("b", 2)
    c.set("a", 10)
    assert len(c) == 2
    assert c.get("a") == 10 and c.get("b") == 2


def test_update_refreshes_recency():
    c = LRUCache(2)
    c.set("a", 1)
    c.set("b", 2)
    c.set("a", 3)
    c.set("c", 4)
    assert "b" not in c and "a" in c


def test_ttl_boundary_is_inclusive(clock):
    c = LRUCache(5, ttl=10, clock=clock)
    c.set("a", 1)
    clock.t = 9.999
    assert c.get("a") == 1
    clock.t = 10
    assert c.get("a") is None


def test_get_does_not_extend_ttl(clock):
    c = LRUCache(5, ttl=10, clock=clock)
    c.set("a", 1)
    clock.t = 8
    assert c.get("a") == 1
    clock.t = 10
    assert "a" not in c


def test_set_restarts_ttl(clock):
    c = LRUCache(5, ttl=10, clock=clock)
    c.set("a", 1)
    clock.t = 8
    c.set("a", 2)
    clock.t = 15
    assert c.get("a") == 2


def test_len_skips_expired(clock):
    c = LRUCache(5, ttl=5, clock=clock)
    c.set("a", 1)
    clock.t = 3
    c.set("b", 2)
    clock.t = 6
    assert len(c) == 1


def test_expired_entries_are_dropped_before_live_ones(clock):
    c = LRUCache(2, ttl=10, clock=clock)
    c.set("old", 1)       # expires at t=10
    clock.t = 5
    c.set("fresh", 2)     # expires at t=15
    c.get("old")          # "old" is now most recently used, but will expire first
    clock.t = 11
    c.set("new", 3)
    assert "fresh" in c and "new" in c


def test_delete(clock):
    c = LRUCache(2, ttl=5, clock=clock)
    c.set("a", 1)
    assert c.delete("a") is True
    assert c.delete("a") is False
    c.set("b", 2)
    clock.t = 5
    assert c.delete("b") is False


def test_no_ttl_never_expires(clock):
    c = LRUCache(1, clock=clock)
    c.set("a", 1)
    clock.t = 10**9
    assert c.get("a") == 1


@pytest.mark.parametrize("kwargs", [{"max_size": 0}, {"max_size": -3}, {"max_size": 2, "ttl": 0}, {"max_size": 2, "ttl": -1}])
def test_validation(kwargs):
    with pytest.raises(ValueError):
        LRUCache(**kwargs)


def test_many_operations_stay_consistent():
    c = LRUCache(100)
    for i in range(1000):
        c.set(i, i * i)
    assert len(c) == 100
    assert c.get(899) is None
    assert c.get(900) == 810000

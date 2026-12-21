import pytest

from solution import retry


class Flaky:
    """Fails with the given exceptions in order, then returns 'ok'."""

    def __init__(self, *errors):
        self.errors = list(errors)
        self.calls = 0

    def __call__(self):
        self.calls += 1
        if self.errors:
            raise self.errors.pop(0)
        return "ok"


def test_returns_first_success_without_sleeping():
    sleeps = []
    assert retry(lambda: 42, sleep=sleeps.append) == 42
    assert sleeps == []


def test_retries_until_success():
    fn, sleeps = Flaky(OSError(), OSError()), []
    assert retry(fn, attempts=3, sleep=sleeps.append) == "ok"
    assert fn.calls == 3
    assert sleeps == pytest.approx([0.1, 0.2])


def test_delay_is_capped():
    fn, sleeps = Flaky(*[OSError()] * 6), []
    assert retry(fn, attempts=7, base_delay=1, max_delay=5, sleep=sleeps.append) == "ok"
    assert sleeps == pytest.approx([1, 2, 4, 5, 5, 5])


def test_reraises_last_exception_object_and_no_trailing_sleep():
    last = OSError("third")
    fn, sleeps = Flaky(OSError("first"), OSError("second"), last), []
    with pytest.raises(OSError) as info:
        retry(fn, attempts=3, sleep=sleeps.append)
    assert info.value is last
    assert len(sleeps) == 2
    assert fn.calls == 3


def test_non_matching_exception_propagates_immediately():
    fn, sleeps = Flaky(KeyError("nope")), []
    with pytest.raises(KeyError):
        retry(fn, attempts=5, retry_on=(OSError,), sleep=sleeps.append)
    assert fn.calls == 1 and sleeps == []


def test_base_exceptions_are_not_retried_by_default():
    fn, sleeps = Flaky(KeyboardInterrupt()), []
    with pytest.raises(KeyboardInterrupt):
        retry(fn, attempts=3, sleep=sleeps.append)
    assert fn.calls == 1


def test_subclasses_of_retry_on_are_retried():
    fn, sleeps = Flaky(ConnectionResetError()), []
    assert retry(fn, retry_on=(OSError,), sleep=sleeps.append) == "ok"


def test_jitter_receives_the_computed_delay():
    seen, sleeps = [], []

    def jitter(d):
        seen.append(d)
        return d / 2

    fn = Flaky(OSError(), OSError())
    retry(fn, attempts=3, base_delay=0.5, sleep=sleeps.append, jitter=jitter)
    assert seen == pytest.approx([0.5, 1.0])
    assert sleeps == pytest.approx([0.25, 0.5])


def test_single_attempt_never_sleeps():
    fn, sleeps = Flaky(OSError()), []
    with pytest.raises(OSError):
        retry(fn, attempts=1, sleep=sleeps.append)
    assert sleeps == []


@pytest.mark.parametrize("attempts", [0, -2])
def test_invalid_attempts_raise_before_calling(attempts):
    fn = Flaky()
    with pytest.raises(ValueError):
        retry(fn, attempts=attempts, sleep=lambda _: None)
    assert fn.calls == 0

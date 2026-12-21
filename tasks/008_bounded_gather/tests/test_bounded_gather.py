import asyncio

import pytest

from solution import gather_limited


class Tracker:
    def __init__(self):
        self.running = 0
        self.peak = 0
        self.started = []
        self.cancelled = []

    def job(self, name, delay, result=None, error=None):
        async def run():
            self.started.append(name)
            self.running += 1
            self.peak = max(self.peak, self.running)
            try:
                await asyncio.sleep(delay)
                if error is not None:
                    raise error
                return name if result is None else result
            except asyncio.CancelledError:
                self.cancelled.append(name)
                raise
            finally:
                self.running -= 1

        return run


def run(coro):
    return asyncio.run(coro)


def test_results_follow_input_order():
    t = Tracker()
    factories = [t.job("slow", 0.05), t.job("fast", 0.0), t.job("mid", 0.02)]
    assert run(gather_limited(factories, 3)) == ["slow", "fast", "mid"]


def test_concurrency_never_exceeds_limit():
    t = Tracker()
    factories = [t.job(i, 0.01) for i in range(20)]
    assert run(gather_limited(factories, 4)) == list(range(20))
    assert t.peak == 4


def test_limit_larger_than_input():
    t = Tracker()
    assert run(gather_limited([t.job("a", 0), t.job("b", 0)], 50)) == ["a", "b"]
    assert t.peak <= 2


def test_limit_one_runs_sequentially_in_order():
    t = Tracker()
    run(gather_limited([t.job(i, 0.001) for i in range(5)], 1))
    assert t.peak == 1
    assert t.started == [0, 1, 2, 3, 4]


def test_factories_are_called_lazily():
    calls = []

    def make(i):
        def factory():
            calls.append(i)
            return asyncio.sleep(0.01, result=i)
        return factory

    async def main():
        task = asyncio.create_task(gather_limited([make(i) for i in range(6)], 2))
        await asyncio.sleep(0)
        await asyncio.sleep(0.001)
        early = list(calls)
        return early, await task

    early, result = run(main())
    assert early == [0, 1]
    assert result == list(range(6))


def test_empty_input():
    assert run(gather_limited([], 3)) == []


@pytest.mark.parametrize("limit", [0, -1])
def test_invalid_limit(limit):
    with pytest.raises(ValueError):
        run(gather_limited([], limit))


def test_first_error_cancels_running_and_skips_unstarted():
    t = Tracker()
    boom = RuntimeError("boom")
    factories = [
        t.job("slow", 1.0),
        t.job("fails", 0.01, error=boom),
        t.job("never-1", 0.0),
        t.job("never-2", 0.0),
    ]

    async def main():
        with pytest.raises(RuntimeError) as info:
            await gather_limited(factories, 2)
        assert info.value is boom
        # by the time the error surfaces, cancelled tasks have finished unwinding
        assert t.running == 0

    run(main())
    assert t.cancelled == ["slow"]
    assert "never-1" not in t.started and "never-2" not in t.started


def test_raises_the_earliest_error_in_time():
    t = Tracker()
    factories = [t.job("late", 0.05, error=ValueError("late")), t.job("early", 0.01, error=KeyError("early"))]
    with pytest.raises(KeyError):
        run(gather_limited(factories, 2))


def test_return_exceptions_collects_errors_in_place():
    t = Tracker()
    err = ValueError("bad")
    factories = [t.job("a", 0.01), t.job("b", 0.0, error=err), t.job("c", 0.0)]
    assert run(gather_limited(factories, 2, return_exceptions=True)) == ["a", err, "c"]
    assert t.cancelled == []


def test_accepts_any_iterable():
    t = Tracker()
    gen = (t.job(i, 0) for i in range(3))
    assert run(gather_limited(gen, 2)) == [0, 1, 2]


def test_is_fast_when_parallel():
    t = Tracker()
    loop_time = {}

    async def main():
        loop = asyncio.get_running_loop()
        start = loop.time()
        await gather_limited([t.job(i, 0.1) for i in range(10)], 10)
        loop_time["elapsed"] = loop.time() - start

    run(main())
    assert loop_time["elapsed"] < 0.5

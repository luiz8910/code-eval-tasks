import asyncio
from typing import Awaitable, Callable, Iterable, TypeVar

T = TypeVar("T")


async def gather_limited(
    factories: Iterable[Callable[[], Awaitable[T]]],
    limit: int,
    *,
    return_exceptions: bool = False,
) -> list:
    if limit < 1:
        raise ValueError("limit must be at least 1")
    factories = list(factories)
    results: list = [None] * len(factories)
    queue = iter(enumerate(factories))
    failed: list[BaseException] = []

    async def worker() -> None:
        for index, factory in queue:
            if failed:
                return
            try:
                results[index] = await factory()
            except Exception as exc:  # noqa: BLE001 - we re-raise or store it
                if return_exceptions:
                    results[index] = exc
                else:
                    failed.append(exc)
                    raise

    workers = [asyncio.create_task(worker()) for _ in range(min(limit, len(factories)))]
    if not workers:
        return []
    done, pending = await asyncio.wait(workers, return_when=asyncio.FIRST_EXCEPTION)
    if failed:
        for task in pending:
            task.cancel()
        await asyncio.gather(*pending, return_exceptions=True)
        for task in done:  # mark exceptions as retrieved
            if not task.cancelled():
                task.exception()
        raise failed[0]
    return results

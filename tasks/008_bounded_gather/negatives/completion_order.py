# Known-bad: respects the limit but returns results in completion order.
import asyncio


async def gather_limited(factories, limit, *, return_exceptions=False):
    if limit < 1:
        raise ValueError
    factories = list(factories)
    sem = asyncio.Semaphore(limit)
    out = []

    async def one(f):
        async with sem:
            try:
                out.append(await f())
            except Exception as exc:
                if not return_exceptions:
                    raise
                out.append(exc)

    tasks = [asyncio.create_task(one(f)) for f in factories]
    try:
        await asyncio.gather(*tasks)
    except Exception:
        for t in tasks:
            t.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        raise
    return out

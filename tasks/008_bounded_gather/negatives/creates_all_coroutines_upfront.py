# Known-bad: wraps every factory in a semaphore task immediately. The bound holds while
# awaiting, but every factory is called up front and errors do not cancel siblings.
import asyncio


async def gather_limited(factories, limit, *, return_exceptions=False):
    if limit < 1:
        raise ValueError
    sem = asyncio.Semaphore(limit)
    coros = [f() for f in factories]

    async def guarded(c):
        async with sem:
            return await c

    return list(await asyncio.gather(*(guarded(c) for c in coros), return_exceptions=return_exceptions))

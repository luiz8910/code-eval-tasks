import asyncio


async def bounded_gather(factories, limit, *, return_exceptions=False):
    """Run awaitables with at most `limit` in flight."""
    if limit < 1:
        raise ValueError("limit must be >= 1")
    sem = asyncio.Semaphore(limit)

    async def run(factory):
        async with sem:
            return await factory()

    return await asyncio.gather(*(run(f) for f in factories), return_exceptions=return_exceptions)

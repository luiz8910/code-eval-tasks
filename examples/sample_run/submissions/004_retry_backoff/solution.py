import time


def retry(fn, *, attempts=3, base_delay=0.1, max_delay=2.0, retry_on=(Exception,),
          sleep=time.sleep, jitter=None):
    if attempts < 1:
        raise ValueError("attempts must be >= 1")
    attempt = 0
    while True:
        try:
            return fn()
        except retry_on:
            attempt += 1
            if attempt >= attempts:
                raise
            delay = min(max_delay, base_delay * (2 ** (attempt - 1)))
            if jitter is not None:
                delay = jitter(delay)
            sleep(delay)

# Known-bad: sleeps after every failure, including the final one.
import time


def retry(fn, *, attempts=3, base_delay=0.1, max_delay=2.0, retry_on=(Exception,),
          sleep=time.sleep, jitter=None):
    if attempts < 1:
        raise ValueError
    last = None
    for i in range(attempts):
        try:
            return fn()
        except retry_on as exc:
            last = exc
            d = min(max_delay, base_delay * 2 ** i)
            sleep(jitter(d) if jitter else d)
    raise last

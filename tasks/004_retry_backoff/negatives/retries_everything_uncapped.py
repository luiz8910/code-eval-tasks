# Known-bad: catches BaseException regardless of retry_on and never applies max_delay.
import time


def retry(fn, *, attempts=3, base_delay=0.1, max_delay=2.0, retry_on=(Exception,),
          sleep=time.sleep, jitter=None):
    if attempts < 1:
        raise ValueError
    for i in range(attempts):
        try:
            return fn()
        except BaseException:
            if i == attempts - 1:
                raise
            d = base_delay * 2 ** i
            sleep(jitter(d) if jitter else d)

# Access log summary

On-call engineers want a quick summary of an API's access log. Implement in `solution.py`:

```python
def summarize(lines: Iterable[str]) -> dict: ...
```

Each line looks like this (one space between fields, latency in milliseconds at the end):

```
203.0.113.9 - - [21/Dec/2026:10:00:01 +0000] "GET /api/users/42?expand=1 HTTP/1.1" 200 512 37.5
```

Output:

```python
{
    "total": 3,          # valid lines
    "malformed": 1,      # lines that could not be parsed (blank lines are ignored entirely)
    "endpoints": {
        "GET /api/users/:id": {"count": 2, "error_rate": 0.5, "p95_ms": 120.0},
        ...
    },
}
```

Rules:

1. Endpoint key = `"<METHOD> <normalised path>"`. Normalise by dropping the query string
   and fragment, replacing every path segment made only of ASCII digits with `:id`, and
   removing a trailing slash (but `/` stays `/`).
2. `error_rate` = share of requests with a **5xx** status, rounded to 4 decimals.
   4xx responses are not errors here.
3. `p95_ms` = 95th percentile latency using the **nearest-rank** method: sort the values,
   take the one at position `ceil(0.95 * n)` (1-based). Return a float.
4. A line is malformed if it does not match the format, the status is not three digits
   between 100 and 599, the bytes field is not digits or `-`, or the latency is not a
   non-negative number. Malformed lines never raise; they only increase `malformed`.
5. Lines may end with `\n` or `\r\n`. Process the input in one pass; it can be a generator
   over a large file.

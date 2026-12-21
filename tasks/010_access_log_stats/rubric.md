# Rubric: 010_access_log_stats

| Criterion | 0 | 1 | 2 |
|---|---|---|---|
| Percentile | `int(0.95 * n)` index or `statistics.quantiles` interpolation | | nearest-rank exactly |
| Normalisation | keeps query strings, or replaces `v2` style segments | | digits-only segments, trailing slash rule |
| Error definition | counts 4xx | | 5xx only |
| Robustness | crashes on a bad line | | counts it as malformed |
| Memory | `list(lines)` then several passes | | single pass, keeps only per-endpoint latencies |

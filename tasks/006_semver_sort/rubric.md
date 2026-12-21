# Rubric: 006_semver_sort

| Criterion | 0 | 1 | 2 |
|---|---|---|---|
| Pre-release ordering | compares the whole pre-release as one string | | per-identifier, numeric vs alphanumeric rules |
| Release vs pre-release | `1.0.0-rc.1 > 1.0.0` | | release wins |
| Build metadata | affects ordering | | ignored |
| Validation | accepts `v1.2.3` or leading zeros | partial | spec regex or equivalent |
| Design | ad hoc string hacks | | a parsed key tuple used by both `compare` and `sorted` |

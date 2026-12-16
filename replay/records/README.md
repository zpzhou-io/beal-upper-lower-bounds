# Five searches for $(4,5,p)$

[Report §4](../../beal-upper-lower-bounds.pdf#page=7) · [Checks](../../CHECKS.md) · [Research history](../../RESEARCH_HISTORY.md) · [Chinese version](../../RESEARCH_HISTORY_ZH.md)

**All five recorded intervals were completed with no hits and no open jobs.** Each interval includes both endpoints, only odd $w$, and both signs of $z$, where $|z|=2^a w$. Select an exponent to read the corresponding original JSON file.

| $p$ | Odd $w$ | Runs | Progressions | Exact tests | Hits |
|---:|---:|---:|---:|---:|---:|
| [11](45-11.json) | 5,001–815,713 | 2 | 63,597 | 110,002 | 0 |
| [13](45-13.json) | 701–49,589 | 3 | 13,396 | 18,794 | 0 |
| [17](45-17.json) | 227–3,099 | 1 | 1,174 | 1,294 | 0 |
| [19](45-19.json) | 227–1,329 | 1 | 56 | 163 | 0 |
| [23](45-23.json) | 227–379 | 1 | 0 | 0 | 0 |
| **Total** | | **8** | **78,223** | **130,253** | **0** |

For $p=13$ the report requires only $1\,001\le w\le49\,589$. The recorded search included 150 additional odd values down to 701. For $p=23$ the preliminary filters left no progressions, so no exact tests were required. Exact tests count calls to the final integer-root test.

## Reading a record

For example, [45-11.json](45-11.json) records two runs for the same interval. The second continued the first. A saved record summarizes a search and omits the individual steps of the sieve.

| Field | Value | Meaning |
|---|---|---|
| `closed_odd_inclusive` | `[[5001,815713]]` | Completed odd interval |
| `exact_tests` | `110002` | Exact tests |
| `open` | `{}` | No pending jobs |
| `hits` | `[]` | No solutions found |

## Run times

The [driver](../run.py#L91) records the machine clock in `runs[].utc` at the start of each invocation, including resumptions. The table omits fractional seconds. The [eight log lines](../history.txt) record the corresponding summaries.

| $p$ | Run for this $p$ | Beijing time (UTC+8) | UTC |
|---:|---:|---|---|
| 13 | 1 | 2026-12-13 06:36:09 | 2026-12-12 22:36:09 |
| 11 | 1 | 2026-12-13 06:36:19 | 2026-12-12 22:36:19 |
| 17 | 1 | 2026-12-13 06:37:10 | 2026-12-12 22:37:10 |
| 19 | 1 | 2026-12-13 06:37:15 | 2026-12-12 22:37:15 |
| 23 | 1 | 2026-12-13 06:37:16 | 2026-12-12 22:37:16 |
| 11 | 2 | 2026-12-13 06:37:25 | 2026-12-12 22:37:25 |
| 13 | 2 | 2026-12-13 06:37:31 | 2026-12-12 22:37:31 |
| 13 | 3 | 2026-12-13 06:41:33 | 2026-12-12 22:41:33 |

The five JSON files match the corresponding entries in my working archive byte for byte. My file library records the creation of that archive entry at 2026-12-13 07:04:55 Beijing time (2026-12-12 23:04:55 UTC). The JSON files and log have no digital signature or independent timestamp token. The [search checksums](../SHA256SUMS) cover the JSON records. The [archive checksums](../../SHA256SUMS) cover the log. The dates come from the machine clock and the archive record.

## Check the results

From the repository root, use Python 3.10 or later to compare the archived coverage and counts with [the saved rerun](../../results/fresh/). See [replay instructions](../README.md) to repeat the full searches.

```sh
python -B run.py records
```

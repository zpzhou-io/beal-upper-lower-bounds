# Computational checks for report v1.15

Software revision 1.15.1. The revised module in replay/archive/targets.py retains the upper-bound constants and arithmetic functions used in the searches. Its unused planning routines have been removed. The five archived search records retain their original bytes. Fresh runs use the revised file and have distinct source fingerprints.

The record check compares both sets of checkpoints. It checks historical file hashes and pinned keys, then recomputes the new keys from the distributed source. With the original archive, replay/check_history.py --source PATH/odd-budget-kit.zip also recomputes the five historical keys and compares the retained arithmetic definitions. The output from this additional check is in results/source.txt.

The five searches in Section 4 were rerun from empty checkpoints using the archived inputs, the distributed search code and a freshly compiled C++ sieve. The height estimates and lower-bound theorems are mathematical inputs. The searches do not classify number fields.

The comparison covers 126 cases. The five required intervals contain 431,718 pairs of an exponent and an odd part. The recorded and rerun intervals contain 431,868 pairs because the search for exponent 13 also includes odd parts from 701 to 999.

| Exponent | Interval rerun | Progressions | Exact tests | Solutions |
|---:|:---|---:|---:|---:|
| 11 | 5001–815713 | 63,597 | 110,002 | 0 |
| 13 | 701–49589 | 13,396 | 18,794 | 0 |
| 17 | 227–3099 | 1,174 | 1,294 | 0 |
| 19 | 227–1329 | 56 | 163 | 0 |
| 23 | 227–379 | 0 | 0 | 0 |
| Total | | 78,223 | 130,253 | 0 |

The original records in replay/records/ and the new checkpoints in results/fresh/ agree on the intervals, numbers of nonempty odd parts, progression counts, total lengths, exact tests and absence of hits or unfinished work. The two sets of records describe different runs. The deliberate hits in results/audit.txt belong to synthetic tests.

The script for Appendix A checks the arithmetic of the direct obstruction in the specified octic field. The proof is in the report. No independent verification of the septic and octic field enumerations is claimed.

## Reproduction

Use Python 3.10 or later without optimization. Run the commands from the extracted directory. The last two also require NumPy and a 64-bit C++17 compiler. Only the final command repeats the five searches. Details are in replay/README.md.

~~~sh
python -B run.py integrity
python -B run.py all
python -B paper/check_octic.py
python -B run.py audit
python -B replay/replay_tail.py --name reproduce --workers 7 --seconds 0
~~~

The digests in results/report-sha256.txt identify the corresponding PDF and source files in the separate report archive.

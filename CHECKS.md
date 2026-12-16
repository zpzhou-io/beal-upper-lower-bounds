# Checking the computations

[Report](beal-upper-lower-bounds.pdf) · [Comparison table](prime_comparison.csv) · [Search records](replay/records/README.md) · [Full replay](replay/README.md#recompute-the-integer-searches-locally)

For prime exponents at least 11, the comparison and local restrictions must leave only the five intervals below. The searches must cover all five and return no solutions. The programs take the mathematical bounds as inputs. The number field enumerations cited in the last step of the proof lie outside these checks.

## Quick checks

Run this command from the repository root with Python 3.10 or later and assertions enabled. It uses only the standard library.

```sh
python -B run.py all
```

It performs three checks.

1. Recompute the [126 comparisons](check_bounds.py) and compare the entries with the published table.
2. Check that both the [original results](replay/records/) and the [saved rerun](results/fresh/) cover all five required intervals. Check their endpoints, completion status and counts, including the absence of unfinished jobs and hits.
3. Verify the [arithmetic in Appendix A](paper/check_octic.py) for the specific degree-eight field.

This command reads saved results. It does not rerun the sieve or authenticate the files. Historical drafts, logs and checksum lists are unnecessary for this check. To test the implementation or reproduce the searches, see [the instructions below](#checking-the-implementation-and-repeating-the-search).

To run the numerical comparisons or the Appendix A calculations separately, use `python -B run.py comparison` or `python -B paper/check_octic.py`.

## Which intervals were searched?

Each interval includes both endpoints, every odd value in between and both signs of the last base. The comparison requires 431,718 pairs of an exponent and an odd part. The recorded searches cover 431,868 pairs. At $p=13$ the required interval starts at 1,001, while the recorded interval extends down to 701 and covers 150 additional odd values.

| Exponent | Interval rerun | Progressions | Exact tests | Solutions |
|---:|:---|---:|---:|---:|
| 11 | 5001–815713 | 63,597 | 110,002 | 0 |
| 13 | 701–49589 | 13,396 | 18,794 | 0 |
| 17 | 227–3099 | 1,174 | 1,294 | 0 |
| 19 | 227–1329 | 56 | 163 | 0 |
| 23 | 227–379 | 0 | 0 | 0 |
| Total | | 78,223 | 130,253 | 0 |

At $p=23$ the preliminary filters eliminate every candidate before the exact test. The [original records](replay/records/) and the [rerun](results/fresh/) agree on the covered intervals, counts of nonempty odd parts and progressions, total progression lengths and exact tests. Both have zero hits and no unfinished jobs.

## Checking the implementation and repeating the search

The following commands require NumPy and a 64-bit C++17 compiler. See the [platform instructions](replay/README.md#recompute-the-integer-searches-locally) for Windows and other systems.

1. `python -B run.py audit` reconstructs the weights and progressions and runs the [implementation tests](audit/README.md). Deliberate hits in the [audit output](results/audit.txt) come from synthetic tests.
2. `python -B replay/replay_tail.py --name reproduce --workers 7 --seconds 0` runs the five searches. A new name starts a fresh run. Reusing a name resumes its local checkpoints in `replay/work/`. See the [replay guide](replay/README.md) for the status command and time limits.

The saved rerun used empty checkpoints, the archived inputs, the distributed search code and a freshly compiled C++ sieve.

## Optional archive checks

Run these separately if you want to verify the archived material.

| Command | Scope |
| --- | --- |
| `python -B run.py integrity` | Compare the two historical PDFs, the run log, the search manifest and its 27 listed files with their SHA-256 checksums. |
| `python -B run.py records` | Check the saved results, the eight run summaries, the archived input hashes and the link between the rerun records and the replay code. |

A checksum mismatch means a file differs from the copy used to prepare the manifest. Even a change to whitespace can cause this. Check the named file against the corresponding archive before drawing conclusions about the computations. The replay tools retain their input and checkpoint checks.

### What the checksums cover

The [root list](SHA256SUMS) covers the two historical drafts, [run log](replay/history.txt) and [search manifest](replay/SHA256SUMS). The latter lists the archived search code, inputs and five original records. Edits to the report, its LaTeX source, the documentation and the notebooks require no checksum updates.

The [first release](https://github.com/zpzhou-io/beal-upper-lower-bounds/releases/tag/v0.1.0) includes the [original 84 checksums](https://github.com/zpzhou-io/beal-upper-lower-bounds/blob/6f4d1377e96df52d5b0cf2887b480199563d9c2f/SHA256SUMS). The [report digests](results/report-sha256.txt) identify the PDF, LaTeX source and Appendix A script in that release.

The distributed [targets module](replay/archive/targets.py) retains the upper-bound constants and arithmetic functions used in the original runs. Removing unused planning routines changed its fingerprint. The optional `records` command verifies the archived identifiers and recomputes the new identifiers from the distributed source. With the original working archive, `python -B replay/check_history.py --source PATH/odd-budget-kit.zip` also recomputes the historical identifiers and compares the arithmetic definitions. See the [saved comparison](results/source.txt).

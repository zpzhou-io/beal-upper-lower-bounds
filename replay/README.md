# The five remaining intervals for (4,5,p)

[Report](../beal-upper-lower-bounds.pdf) · [Verification guide](../CHECKS.md) · [Five original records](records/README.md)

For $x^4+y^5=z^p$ with prime $p\ge11$, the upper and lower bounds leave five intervals to search. This directory contains the programs and records for those searches. The searches use the height estimates of 9 December 2026. The [lower-bound paper](https://github.com/zpzhou-io/fermat-odd-part-bounds/tree/a4c658df63935e236bf76c70027b8436319ff50d) gives the lower bounds in the “Required w” column. Its computations are separate from the searches here.

| To do this | Start here |
| --- | --- |
| Inspect the interval, run times and outcome for one exponent | [Guide to the five JSON records](records/README.md) and [eight run summaries](history.txt) |
| Check the original records without running the sieve | [Check the records](#check-the-records) |
| Read the search algorithm | [Bounds and filters](ranges.py), [progressions](jobs.py), [sieve](sieve.cpp), [sieve interface](engine.py) and [exact tests](jobs.py#L111) |
| Repeat the searches with fresh checkpoints | [Run the searches locally](#recompute-the-integer-searches-locally) |
| Compare the archived results with a completed rerun | [Saved rerun](../results/fresh/) and [comparison script](check_fresh.py) |

Write $|z|=2^a w$ with $w$ positive and odd. Each row covers both signs of $z$ and includes both endpoints with step two. It suffices to take $x>0$ because replacing $x$ by $-x$ preserves $x^4$. The program allows either sign of $y$.

| p | Required w | Recorded w | w with nonempty jobs | Progressions | Exact tests | Hits |
|---:|:---|:---|---:|---:|---:|---:|
| 11 | [5001, 815713] | [5001, 815713] | 3691 | 63597 | 110002 | 0 |
| 13 | [1001, 49589] | [701, 49589] | 841 | 13396 | 18794 | 0 |
| 17 | [227, 3099] | [227, 3099] | 96 | 1174 | 1294 | 0 |
| 19 | [227, 1329] | [227, 1329] | 9 | 56 | 163 | 0 |
| 23 | [227, 379] | [227, 379] | 0 | 0 | 0 | 0 |

For p = 13 the counts refer to the recorded interval, which includes 150 extra odd values. For p = 23 the outer tests and bounds leave no progression. The exact tests count visits to the integer-root test, including short blocks tested directly. They need not count distinct solutions.

## Check the records

Extract the entire source archive. Run these commands from the directory containing this file. Use 64-bit Python 3.10 or later with assertions enabled. On systems where Python is called python3 or py -3, replace python throughout.

```sh
python check_records.py
```

The default uses the standard library. It checks SHA-256 hashes, the search fingerprints, the five strict upper endpoints by rational logarithm bounds, the completed odd intervals, the absence of open jobs and hits, and the reported totals. The checkpoints in records/ contain aggregate results. They cannot by themselves verify every congruence test.

To reconstruct all 108 rows of weights and all five lists of progressions, install NumPy and run the following. The recorded runs used Python 3.12.16 and NumPy 2.3.5.

```sh
python -m pip install numpy
python check_records.py --rebuild
```

This compares each reconstructed weight with the saved value and compares the counts of nonempty odd parts, progressions and positions with the original records. It performs no enumeration within a progression. The additional script below checks the numerical rows of Corollary 4.3 in [arXiv:2510.05448v2](https://arxiv.org/abs/2510.05448v2).

```sh
python source/4.3_quartic_quintic.py
```

## Recompute the integer searches locally

Use a writable, extracted copy with a C++17 compiler on PATH. On Windows, use a 64-bit MinGW-w64 g++ with its bin directory on PATH, or an x64 Developer PowerShell with cl available. The launcher adds the directories of g++ and clang++ to the Windows DLL search path when found. The first run builds the local shared library. Keep the source files unchanged, including line endings.

```sh
python replay_tail.py --status
python replay_tail.py --workers 24 --seconds 600
python replay_tail.py --status
```

The default runs the five primes sequentially. Each receives up to 600 additional seconds in this example. The time limit stops new work and allows in-flight tasks to finish. Repeat the same command to resume, or give --seconds 0 to continue without a time limit. To restrict a run to two primes, use the following.

```sh
python replay_tail.py --p 11 13 --workers 24 --seconds 600
```

Local state goes to work/local/. For an independent run, add --name trial2 to all run and status commands. Run one writer at a time. An interruption may leave uncommitted blocks, which the next invocation recomputes. The supplied records stay in records/ and are never copied into a local run. The launcher deliberately uses the original lower endpoints to reproduce the table. A fresh status check must show NO LOCAL RECORD. Only COMPLETE reports a closed interval with no hits, no open jobs and matching job totals. The number of exact tests can depend on how unfinished blocks were divided. For a fresh comparison, run without interruption.

The status variable H is the largest odd part still unprocessed, unfinished or associated with a hit in the full domain from 1 to the upper endpoint. When the specified interval is complete, H is two less than the recorded lower endpoint. Values below that endpoint remain outside the scope of this replay.

The [scheduling notes](scheduling.md) document the handling of interruptions. For new runs, only use `replay_tail.py`. The archived `run.py` remains unchanged for fingerprint comparison. New checkpoints store the executable digest and must be resumed with the same driver. Use a new name if a local checkpoint was created by an older driver. With the default name, `python export_results.py --name local` exports completed results to `work/local/review41.zip`.

## Provenance

The archived implementation was originally used to measure search costs. Its comments retain that terminology. The eight search source files named in check_records.py and the appropriate saved weight file are hashed in the original order by run.digest. The scripts in source/ and the weight input in source/data/ come from the 9 December upper-bound supplement. The three saved weight files in raw/ cover 11, 13, and the common range starting at 17. The files in records/ are the original five Dec09-specialized-v1 checkpoints. SHA256SUMS covers these inputs, the original search code and the package marker for archive/. The verification scripts and the replay launcher leave those files unchanged. Some modules also define functions for other signatures. Their unrelated datasets are omitted.

For short tests of the compiled congruence sieve on Linux, run python engine.py. This compares 160 small modular filters against direct enumeration and tests 44 planted endpoints. The full replay remains a separate computation.

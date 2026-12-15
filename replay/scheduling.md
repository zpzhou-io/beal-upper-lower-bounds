# Order of the search and saved progress

For each odd part \(w\), each progression has indices \(0,\ldots,N-1\).
The master thread alone updates the state. In the archived [run.py](run.py),
`generate` visits the candidates in decreasing order. Before submitting the
first block for a value of \(w\), it registers **all** its progressions under
`open`. Values between two successive candidates have been discarded by
the outer screen. The justification of that screen belongs to Section 3 of the report.

## Completion of a progression

The iterator `pending` partitions the complement of the completed closed
index intervals into consecutive blocks of at most \(2^{36}\) indices.
For a resumed job it reads a snapshot of those intervals taken before the
new submissions. Subsequent completions therefore cannot alter this
partition. Each block belongs to exactly one submitted batch.
The worker returns one result per block. The master obtains the results
with `future.result()` and pairs them with the batch in submission order,
requiring equal lengths. The order in which batches finish is immaterial.

For each returned block, `merge` rejects overlap, merges adjacent intervals
and updates `next_offset` to the first missing index, or to \(N\) if all
indices are present. A value of \(w\) leaves `open` only when every
progression reaches \(N\). A reported hit remains a gap in the exclusion
even when all its indices have been processed.

At a saved boundary the completed odd parts are exactly the odd integers
between `next_w + 2` and the upper endpoint after removing the odd parts
in `open` or `hits`. The maximum of `next_w` and those gaps gives \(H\)
for the intervals in this report. No percentage enters this calculation.

## The eight archived invocations

Run `python check_history.py` in this directory. The [eight lines](history.txt)
are the lines beginning with `f 45 p ` in `logs/45-11.txt`, `logs/pilots.txt`
and `logs/extra45.txt`, in that order, from the original search archive.
Holders of the original archive can also use
`python check_history.py --source PATH/odd-budget-kit.zip` to compare
the original files with the published records and recompute the five
original search fingerprints. The five records in [records/](records/) are
byte-for-byte copies. We removed an unused planning routine and its CSV
writer from [archive/targets.py](archive/targets.py). The optional source
check compares the syntax trees of the constant table and all five retained
arithmetic functions. New local runs hash the current source. Their keys
therefore differ from the original keys. Without the original archive the
record check verifies file hashes and pinned historical fingerprints.

| Prime | Values of H at the ends of the invocations | Lower endpoint required |
|---:|:---|---:|
| 11 | 84633, 4999 | 5001 |
| 13 | 899, 713, 699 | 1001 |
| 17 | 225 | 227 |
| 19 | 225 | 227 |
| 23 | 225 | 227 |

All eight invocations returned normally. A normal return may be a timed
stop with work still to do. At such a stop the master waits for every
submitted batch to finish. The 60-second snapshots record only the
work already committed at that time, before draining the batches.

For \(p=11\) the first return had zero progressions and no open job.
The second invocation processed every nonempty progression.
For \(p=13\) the 60-second snapshot already records the full interval
\([901,49589]\) of odd parts, with just \(899\) open. Hence the entire
required interval \([1001,49589]\) lies above every subsequent gap.
No required progression had to be split between invocations for any
of the five primes.

The archived aggregate counts and hashes do not independently reconstruct
the outcome of each individual residue or integer test. They identify the
source inputs, not the historical compiled shared library.

## Interruptions in a new replay

The historical runner attempts to save state even inside its exception
handler. An exception at a point such as the advance of the cursor before
job registration could therefore serialize an intermediate state.
The original records contain no saved invocation ending with
`final=false`. The [new launcher](replay_tail.py) uses
[checkpoint_guard.py](checkpoint_guard.py) to suppress exception-handler
writes. If interrupted, resume from the previous atomic checkpoint.
Any later unsaved work will be repeated.

The launcher builds the C++ library in a fresh directory under the selected
work folder on the first computation of each invocation. It records the
library digest. Each local checkpoint binds the driver version and file
contents with SHA-256. These hashes check consistency, not authenticity.
Old unmarked or incompatible local checkpoints cannot be resumed with
this launcher. Use a different `--name` to keep them intact.
Run `python test_checkpoints.py` with NumPy to test the interruption
paths, noncontiguous resumptions, hits and altered checkpoints using
synthetic data. The tests do not call the compiled sieve.

# Checks for Section 4

Computation 4.1 concerns the **third column** of Table 2. Its verification uses the searches saved in [the five original records](../replay/records/). The checks here compare the inputs, the implementation and the records. They do not provide a second run of the full residue sieve. They assume the mathematical inequalities of the upper-bound paper.

## Reproduce the checks

Run the following at the repository root with Python 3.10 or later. The first command needs only the standard library. The second needs NumPy and a 64-bit C++17 compiler.

```sh
python run.py all
python run.py audit
```

| Check | Output and scope |
|---|---|
| [Comparison and history](comparison-and-history.txt) | All 126 prime cases, five interval inclusions, 27 input hashes, eight summaries and two timed snapshots. The five original files are the source of the 130,253 exact tests and zero hits. |
| [Weights](audit_weights.txt) | A separate rational calculation from the upper-bound weights checks the three sets of 36 rows and all twelve mixed bounds. It does not prove the upper-bound theorems. |
| [Outer filter](check_ranges.txt) | For all 357,763 odd parts discarded by the preliminary filter at 11 and 13, direct substitution gives either an unavailable valuation or a contradiction in all nine choices. Also checks lifting and 146 planted solutions. |
| [Native tests](check_native.txt) | Direct comparisons for 80 synthetic blocks and 72 planted endpoints, including sign changes, degenerate residues and the largest permitted 2-adic valuation of the second base. See the [sieve analysis](../replay/NATIVE.md). |
| [Scheduling tests](test_checkpoints.txt) | Five synthetic tests of interrupted and resumed work. The one-job cases and the deliberate hit at 23 in this file are test fixtures. No such hit occurs in the original records. See [the scheduling analysis](../replay/scheduling.md). |
| [Reconstruction](rebuild/stdout.txt) | Generation of the production progressions from the archived inputs, before the first inner sieve block. The [run manifest](rebuild/manifest.json) includes the parameters and hashes. |

The reconstruction prints a digest for each new list in descending order of $w$, with one ASCII line per progression. The comma-separated fields are $p,w,z,b$, the axis (0 for $x$, 1 for $t$), initial term, step, length and $T$. Each line ends in one LF byte. These digests let a future reader compare lists with this reconstruction. The historical records stored counts and sums of lengths, so a historical digest comparison of the ordered lists is unavailable.

## Which range was searched?

For $p=13$ the comparison requires $w\ge1001$. The first invocation finished the interval from $901$ through $49,589$. The unfinished value $899$ and the later stop at $713$ are outside the required interval. The data from all three invocations extend to $701$. This explains why the archived counts include 150 more pairs than the comparison. Restricting to the third column gives 693 nonempty odd parts and 9,822 progressions at $p=13$. The 18,794 final tests belong to the wider interval.

For $p=11$ the first invocation stopped with no nonempty progression seen. The next invocation completed all such progressions. At 17, 19 and 23 only one invocation was needed for each prime. No progression in the required intervals was split across invocations. At 23 the reconstruction itself gives zero progressions.

## Limits of the evidence

The retained output records totals and intervals, not a transcript of every index or a digest of the original executable. The original source could save an intermediate state if an exception interrupted an update. All eight recorded invocations ended normally. The new launcher keeps the archived source intact, records the digest of a fresh build and saves progress only at safe boundaries. An independent full replay, if wanted, is a separate [local command](../README.md).

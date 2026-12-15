# An approach to Beal’s conjecture via upper and lower bounds

**Research report · Work in progress** &nbsp; | &nbsp; [Report v1.15 (PDF)](beal-upper-lower-bounds.pdf) · [LaTeX source](paper/main.tex) · [Computational checks](CHECKS.md)

[What the report covers](#what-the-report-covers) · [Research history](#research-history) · [Related papers and code](#related-papers-and-computational-supplements) · [Verification](#check-the-calculations)

I study four families of generalized Fermat equations $x^r+y^s=z^p$ with signatures $(3,4,p)$, $(3,5,p)$, $(3,7,p)$ and $(4,5,p)$.

For a non-trivial primitive solution, write $|z|=2^a w$ with $w$ positive and odd. I combine bounds on exponents, valuations and heights with lower bounds on $w$ to determine the intervals to search.

For primes $p\ge 11$, the argument uses bounds on exponents, valuations and heights from [my earlier work](https://arxiv.org/abs/2510.05448v2) that depend on inter-universal Teichmüller theory (IUT).

The five finite searches in Section 4 are complete. I am sharing the arguments, programs and computation records while I continue my independent review. Comments and corrections are welcome.

## What the report covers

Theorem 4.2 uses the bounds cited above, including the local inequalities for $(4,5,p)$. The lower bounds for the odd part are independent of those height estimates.

Of the [126 cases](prime_comparison.csv) left by the exponent bounds, comparison of the upper and lower bounds excludes 98 and valuation restrictions exclude 23 more. The remaining five belong to $(4,5,p)$ with $p=11,13,17,19,23$. The [original searches](replay/records/README.md) covered both signs of $z$ and found no solutions. The [reruns](results/fresh/) reproduced the intervals and counts, including all 130,253 exact tests.

For $(4,5,11)$, Theorem 7.12 of [version 14.11 of the lower-bound paper](https://github.com/zpzhou-io/fermat-odd-part-bounds/blob/master/fermat-odd-part-bounds.pdf#page=65) gives $w\ge 5\,001$ for both signs of $z$. This matches the lower endpoint of the [recorded search interval](replay/records/45-11.json). The [full timeline](RESEARCH_HISTORY.md) describes how the lower bound developed across successive drafts.

Proposition 5.1 also uses the reduction in [Theorem 1.2(2)](https://arxiv.org/pdf/2510.05448v2#page=3) and the divisibility restrictions in [§8.3](https://arxiv.org/pdf/2510.05448v2#page=28) of arXiv:2510.05448v2. With these inputs, the remaining signatures are $(3,5,7)$ and $(4,5,7)$. For the latter, Proposition 5.2 rules out a particular octic field by Hilbert reciprocity. Section 5 explains where the remaining arguments use external field enumerations. I have yet to complete an independent verification of those enumerations.

## Research history

By **late November 2026**, I was studying how lower bounds for the odd part of $z$ could narrow the search intervals left by the height estimates. By **28 November**, I had prepared separate drafts and supporting computations for $(4,5,p)$ and $(3,5,p)$.

By **5 December 2026**, I had planned two manuscripts. One would collect the lower bounds for several signatures. The other, the present report, would compare the bounds for four families and describe the searches where the bounds overlap.

Dates in this account follow Beijing time (UTC+8). The table gives both UTC and Beijing time for five selected records.

| UTC | Beijing time (UTC+8) | Record |
| --- | --- | --- |
| 2026-12-07 21:35:25 | 2026-12-08 05:35:25 | **Embedded PDF timestamp.** A [private draft on $(4,5,11)$](history/README.md#other-drafts) records a search using the height estimates of 6 December. It covered every odd $w$ from $5\,001$ to $815\,713$ for both signs of $z$ and found no solutions. |
| 2026-12-09 12:27:48 | 2026-12-09 20:27:48 | **arXiv submission.** I submitted [arXiv:2510.05448v2](https://arxiv.org/abs/2510.05448v2). In the [paragraph after Theorem 1.2](https://arxiv.org/pdf/2510.05448v2#page=3), I outlined the approach developed in this report and noted that I was already checking the arguments and computations. |
| 2026-12-12 23:04:55 | 2026-12-13 07:04:55 | **Archive entry.** My working archive contains the [results of five searches](replay/records/README.md#run-times), including a repeat search over the same interval for $p=11$. |
| 2026-12-13 07:13:53 | 2026-12-13 15:13:53 | **Embedded PDF timestamp.** The [39-page working draft](history/statement-all.pdf) brings together lower bounds for five signatures. |
| 2026-12-13 18:25:23 | 2026-12-14 02:25:23 | **Embedded PDF timestamp.** The [62-page manuscript](history/five-signatures-v1.pdf) expands the preceding draft. |

[Full timeline in English](RESEARCH_HISTORY.md) · [Full timeline in Chinese](RESEARCH_HISTORY_ZH.md) · [Historical drafts and time records](history/README.md)

## Related papers and computational supplements

The numbering follows the [references in the report](beal-upper-lower-bounds.pdf#page=12).

| Paper | Role in this report | Companion repository |
| --- | --- | --- |
| [9] [arXiv:2503.14510v2](https://arxiv.org/pdf/2503.14510v2) | **Earlier result.** Section 8.3 of [10] uses [Corollary 4.4](https://arxiv.org/pdf/2503.14510v2#page=31) to show that at most one exponent is divisible by three. | [iut-diophantine-1](https://github.com/zpzhou-io/iut-diophantine-1) |
| [10] [arXiv:2510.05448v2](https://arxiv.org/pdf/2510.05448v2) | **Upper bounds and reduction.** Supplies the estimates used in Sections 2–4 and the reduction to four families used in Proposition 5.1. | [iut-diophantine-2](https://github.com/zpzhou-io/iut-diophantine-2) |
| [11] [Lower bounds for the odd part](https://github.com/zpzhou-io/fermat-odd-part-bounds/blob/master/fermat-odd-part-bounds.pdf) | **Lower bounds.** Section 2 uses the bounds for all four families from version 14.11. | [fermat-odd-part-bounds](https://github.com/zpzhou-io/fermat-odd-part-bounds) |
| [12] [The equation $x^2+y^3=z^{13}$](https://github.com/zpzhou-io/fermat-2-3-13/blob/master/paper/fermat-2-3-13.pdf) | **Alternative proof.** Proposition 2.1 applies Theorem 1.1 to $(y^2,x,z)$ for $(3,4,13)$. The general bound comparison already covers this case. | [fermat-2-3-13](https://github.com/zpzhou-io/fermat-2-3-13) |

The GitHub links above open the current files. The [research history](RESEARCH_HISTORY.md#16-december) links to the exact commits cited for [11] and [12].

## Check the calculations

This repository contains the [search programs](replay/), [original records](replay/records/README.md) and [rerun results](results/fresh/) for Section 4. The three checks below run without cloning the companion repositories. They take the cited bounds as mathematical inputs.

From the repository root, use Python 3.10 or later with assertions enabled. Run the integrity check before changing any files or saving notebooks.

```sh
python -B run.py integrity
python -B run.py all
python -B paper/check_octic.py
```

These commands use the standard library. They check the [distribution hashes](SHA256SUMS), the [comparison](2_prime_comparison.ipynb), the [search records](4_search_records.ipynb) and the arithmetic in Appendix A. The [audit](audit/README.md) and a [full replay](replay/README.md) are separate procedures. See [CHECKS.md](CHECKS.md) for the commands, dependencies and scope of each check. The software revision is 1.15.1.

## Acknowledgements

I am grateful to Shinichi Mochizuki for his work on inter-universal Teichmüller theory. The explicit log-volume estimates of Mochizuki, Fesenko, Hoshi, Minamide and Porowski provided a starting point for my work on upper bounds.

## Use of AI

For [9] and [10], I used generative AI extensively to polish the English and improve the exposition of my drafts. I also used it to write the code for the computational supplements and to help simplify and reorganize several proofs.

I prepared the papers on odd-part bounds [11] and on $(2,3,13)$ [12] with substantial assistance from ChatGPT. For this report, I used ChatGPT to explore ideas, develop and examine arguments, and write and review programs. ChatGPT drafted the full report under my direction and helped me compile the research history. My independent review of the report is ongoing.

## Citation and license

Please cite the [report](CITATION.cff) when using these computations. The [MIT License](LICENSE) covers my Python and C++ programs and the code cells in the notebooks. The manuscripts, their LaTeX source, explanatory text and recorded outputs are excluded from that grant.

Copyright © 2026 Zhong-Peng Zhou.

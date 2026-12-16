# An approach to Beal’s conjecture via upper and lower bounds

[Report (PDF)](beal-upper-lower-bounds.pdf) · [LaTeX source](paper/main.tex) · [Computational checks](CHECKS.md) · [Research history](#research-history) · [First release (v0.1.0)](https://github.com/zpzhou-io/beal-upper-lower-bounds/releases/tag/v0.1.0)

**This report combines my earlier work with results of other authors to give a proposed proof of Beal’s conjecture.** The reduction in [arXiv:2510.05448v2](https://arxiv.org/abs/2510.05448v2) uses a result from [arXiv:2503.14510v2](https://arxiv.org/abs/2503.14510v2) and leaves four families of equations. I compare the upper bounds for these families with [lower bounds for the odd part of the last base](https://github.com/zpzhou-io/fermat-odd-part-bounds/blob/a4c658df63935e236bf76c70027b8436319ff50d/fermat-odd-part-bounds.pdf). After applying local restrictions, only five intervals require a search. The remaining argument concerns two equations with exponent seven.

**Work in progress.** The upper bounds depend on inter-universal Teichmüller theory (IUT). I have completed all five searches and rerun them from scratch. My independent review is still in progress. In particular, I have yet to verify the degree-seven and degree-eight number field enumerations used in the last step.

## How the results fit together

Beal’s conjecture says that if $a^r+b^s=c^t$ with positive integers $a,b,c$ and integers $r,s,t\ge3$, then some prime divides all three bases. A counterexample would therefore give a *primitive* solution, with $\gcd(a,b,c)=1$. The triple of exponents is called the *signature*.

| Source | Role in the argument | Code |
| --- | --- | --- |
| [arXiv:2503.14510v2](https://arxiv.org/abs/2503.14510v2) | [Corollary 4.4](https://arxiv.org/pdf/2503.14510v2#page=31) excludes nontrivial primitive solutions of signature $(3,3,n)$ for $n\ge3$. It follows that at most one exponent in a counterexample can be divisible by three. | [iut-diophantine-1](https://github.com/zpzhou-io/iut-diophantine-1) |
| [arXiv:2510.05448v2](https://arxiv.org/abs/2510.05448v2) | [Theorem 1.2(2)](https://arxiv.org/pdf/2510.05448v2#page=3) and [§8.3](https://arxiv.org/pdf/2510.05448v2#page=28) reduce a counterexample to four families. The exponent, height and valuation bounds limit the possible solutions in each family. | [iut-diophantine-2](https://github.com/zpzhou-io/iut-diophantine-2) |
| [Lower bounds for the odd part](https://github.com/zpzhou-io/fermat-odd-part-bounds/blob/a4c658df63935e236bf76c70027b8436319ff50d/fermat-odd-part-bounds.pdf) | The lower bounds cover five signatures, including all four needed here. Their proofs are independent of the height estimates used for the upper bounds. | [Version 14.11](https://github.com/zpzhou-io/fermat-odd-part-bounds/tree/a4c658df63935e236bf76c70027b8436319ff50d) |
| [This report](beal-upper-lower-bounds.pdf) | I compare the bounds, search every remaining interval and combine the resulting exclusions with the two arguments at exponent seven. | [Checks and searches](CHECKS.md) |

### From a counterexample to four families

Suppose there is a counterexample. By replacing exponents with suitable divisors and reordering the terms, we obtain a primitive solution of $x^r+y^s=z^n$ in nonzero integers. By [Theorem 1.2(2) of arXiv:2510.05448v2](https://arxiv.org/pdf/2510.05448v2#page=3), it suffices to consider the four signatures

$$
(3,4,n),\quad (3,5,n),\quad (3,7,n),\quad (4,5,n),\qquad n\ge7.
$$

Here $n$ may be composite. The proof splits according to its prime divisors.

### If a prime $p\ge11$ divides $n$

Set $Z=z^{n/p}$, so $x^r+y^s=Z^p$. In the factorization $|Z|=2^a w$, the positive odd integer $w$ is the odd part of the new base. The [height estimates](https://arxiv.org/abs/2510.05448v2) give an upper bound on $w$, and the [odd-part estimates](https://github.com/zpzhou-io/fermat-odd-part-bounds/blob/a4c658df63935e236bf76c70027b8436319ff50d/fermat-odd-part-bounds.pdf) give a lower bound on the same $w$. If the lower bound exceeds the upper bound, no solution is possible.

Of the [126 cases](prime_comparison.csv) allowed by the exponent bounds, **98** have incompatible bounds on $w$. Valuation restrictions exclude **23** more. All **five** remaining cases have signature $(4,5,p)$, with $p=11,13,17,19,23$.

For example, when $p=11$, [Theorem 7.12](https://github.com/zpzhou-io/fermat-odd-part-bounds/blob/a4c658df63935e236bf76c70027b8436319ff50d/fermat-odd-part-bounds.pdf#page=65) gives $w\ge5\,001$ and the height estimate gives $w\le815\,713$. The [search record](replay/records/45-11.json) covers every odd integer in this interval for both signs of $Z$. Across [all five searches](replay/records/README.md), the program performed 130,253 exact tests and found no solutions. The [reruns](results/fresh/) reproduced the counts.

This proves the exclusion for $p\ge11$ under the stated bounds, including the local inequalities for $(4,5,p)$ (Theorem 4.2).

My [classification of nontrivial primitive solutions of $x^2+y^3=z^{13}$](https://github.com/zpzhou-io/fermat-2-3-13/blob/63fa0a5c1937e1906f94c4a8dd1a684d27aac8a6/paper/fermat-2-3-13.pdf) gives an alternative argument for $(3,4,13)$ by writing $y^4=(y^2)^2$. The comparison already covers this case, so the proof does not require the classification or its [code](https://github.com/zpzhou-io/fermat-2-3-13/tree/63fa0a5c1937e1906f94c4a8dd1a684d27aac8a6).

### If every prime divisor of $n$ is at most seven

In this case $n\ge7$ has a divisor in $\{3,4,5,7\}$. The divisibility restrictions in [§8.3 of arXiv:2510.05448v2](https://arxiv.org/pdf/2510.05448v2#page=28) ensure that choosing such a divisor gives three distinct exponents from this set. [Siksek and Stoll](https://arxiv.org/abs/1103.1979) exclude $(3,4,5)$. For $(3,4,7)$, writing $y^4=(y^2)^2$ gives a solution of signature $(2,3,7)$. But in the [list of solutions by Poonen, Schaefer and Stoll](https://arxiv.org/abs/math/0508174) with nonzero bases, none of the possible first coordinates is a square. Proposition 5.1 thus leaves two equations.

- **$x^3+y^5=z^7$.** [Chocian, Theorem 1.1](https://arxiv.org/abs/2609.26996v1) excludes primitive solutions with all three bases nonzero. His proof uses the degree-seven field enumeration in [Putz’s thesis](https://research.vu.nl/ws/portalfiles/portal/367784086/Thesis_CasperPutz.pdf), Theorem 3.50.
- **$x^4+y^5=z^7$.** Set $(X,Y,Z)=(y,x^2,z)$. Then $X^5+Y^2=Z^7$ and $Y$ is a square. I use Putz’s Theorem 4.33 only for square $Y$. The classification relies on degree-eight field enumerations and would force the associated algebra to be isomorphic to a specific field $L_8$. Proposition 5.2 and Appendix A of this report use the square condition and Hilbert reciprocity to rule out precisely that field.

Thus, under the stated hypotheses and the cited results, neither equation can supply a counterexample to Beal’s conjecture. The reduction to the two equations and the argument in Appendix A are independent of the field enumerations. The theorem and proposition numbers refer to [the report as first released](https://github.com/zpzhou-io/beal-upper-lower-bounds/blob/6f4d1377e96df52d5b0cf2887b480199563d9c2f/beal-upper-lower-bounds.pdf).

## Check the calculations

For a quick check, run these commands from the repository root with Python 3.10 or later. They use only the standard library.

```sh
python -B run.py integrity
python -B run.py all
python -B paper/check_octic.py
```

The commands check the archived files, the [126 comparisons](2_prime_comparison.ipynb), the [five search records](4_search_records.ipynb) and the arithmetic in Appendix A. They take the cited theorems as inputs. To repeat the integer searches, use [the replay instructions](replay/README.md). The [verification guide](CHECKS.md) explains what each command checks.

## Research history

By **late November 2026**, I was studying how lower bounds for the odd part of $z$ could narrow the search intervals left by the height estimates. By **28 November**, I had prepared separate drafts and supporting computations for $(4,5,p)$ and $(3,5,p)$.

By **5 December 2026**, I had planned two manuscripts. One would collect the lower bounds for several signatures. The other, the present report, would compare the bounds for four families and describe the searches where the bounds overlap.

Dates in this account follow Beijing time (UTC+8). The table gives both UTC and Beijing time for six selected records.

| UTC | Beijing time (UTC+8) | Record |
| --- | --- | --- |
| 2026-12-07 21:35:25 | 2026-12-08 05:35:25 | **Embedded PDF timestamp.** A [private draft on $(4,5,11)$](history/README.md#other-drafts) records a search using the height estimates of 6 December. It covered every odd $w$ from $5\,001$ to $815\,713$ for both signs of $z$ and found no solutions. |
| 2026-12-09 12:27:48 | 2026-12-09 20:27:48 | **arXiv submission.** I submitted [arXiv:2510.05448v2](https://arxiv.org/abs/2510.05448v2). In the [paragraph after Theorem 1.2](https://arxiv.org/pdf/2510.05448v2#page=3), I outlined the approach developed in this report and noted that I was already checking the arguments and computations. |
| 2026-12-12 23:04:55 | 2026-12-13 07:04:55 | **Archive entry.** My working archive contains the [results of five searches](replay/records/README.md#run-times), including a repeat search over the same interval for $p=11$. |
| 2026-12-13 07:13:53 | 2026-12-13 15:13:53 | **Embedded PDF timestamp.** The [39-page working draft](history/statement-all.pdf) brings together lower bounds for five signatures. |
| 2026-12-13 18:25:23 | 2026-12-14 02:25:23 | **Embedded PDF timestamp.** The [62-page manuscript](history/five-signatures-v1.pdf) expands the preceding draft. |
| 2026-12-15 23:27:01 | 2026-12-16 07:27:01 | **First GitHub release.** I published [v0.1.0](https://github.com/zpzhou-io/beal-upper-lower-bounds/releases/tag/v0.1.0) with [report v1.15](https://github.com/zpzhou-io/beal-upper-lower-bounds/blob/6f4d1377e96df52d5b0cf2887b480199563d9c2f/beal-upper-lower-bounds.pdf), the accompanying programs and the computation records. |

[Full timeline in English](RESEARCH_HISTORY.md) · [Full timeline in Chinese](RESEARCH_HISTORY_ZH.md) · [Historical drafts and time records](history/README.md)

## Acknowledgements

I am grateful to Shinichi Mochizuki for his work on inter-universal Teichmüller theory. The explicit log-volume estimates of Mochizuki, Fesenko, Hoshi, Minamide and Porowski provided a starting point for my work on upper bounds.

## Use of AI

In preparing [arXiv:2503.14510v2](https://arxiv.org/abs/2503.14510v2) and [arXiv:2510.05448v2](https://arxiv.org/abs/2510.05448v2), I used generative AI extensively to polish the English and improve the exposition of my drafts. I also used it to write the code for the computational supplements and to help simplify and reorganize several proofs.

I also used ChatGPT extensively in my work on [odd-part bounds](https://github.com/zpzhou-io/fermat-odd-part-bounds/blob/a4c658df63935e236bf76c70027b8436319ff50d/fermat-odd-part-bounds.pdf) and on [the signature $(2,3,13)$](https://github.com/zpzhou-io/fermat-2-3-13/blob/63fa0a5c1937e1906f94c4a8dd1a684d27aac8a6/paper/fermat-2-3-13.pdf). For this report, I used ChatGPT to explore ideas, develop and examine arguments, and write and review programs. ChatGPT drafted the full report under my direction and helped me compile the research history. My independent review of the report is ongoing.

## Citation and license

Please cite the [report](CITATION.cff) when using these computations. The [MIT License](LICENSE) covers my Python and C++ programs and the code cells in the notebooks. The manuscripts, their LaTeX source, explanatory text and recorded outputs are excluded from that grant.

Copyright © 2026 Zhong-Peng Zhou.

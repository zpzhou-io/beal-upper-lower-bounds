# An approach to Beal’s conjecture via upper and lower bounds

[Report (PDF)](beal-upper-lower-bounds.pdf) · [LaTeX source](paper/main.tex) · [Computational checks](CHECKS.md) · [Research history](#research-history) · [First release (v0.1.0)](https://github.com/zpzhou-io/beal-upper-lower-bounds/releases/tag/v0.1.0)

**This report presents an approach to Beal’s conjecture based on upper and lower bounds for generalized Fermat equations, combining my earlier work with results of other authors.** Any counterexample would give a solution in one of four families with a prime exponent $p\ge7$. For $p\ge11$, I combine upper bounds on the bases with lower bounds on the odd part of $z$ to exclude all four families under the assumptions below. For $p=7$, two equations require separate arguments.

**Work in progress.** The bounds on exponents, valuations and heights depend on inter-universal Teichmüller theory (IUT). My independent review is ongoing. In particular, I have yet to verify the degree-seven and degree-eight field enumerations used in the final two cases.

## From a counterexample to four families

For the equation $x^r+y^s=z^n$, the triple $(r,s,n)$ is the *signature*. A solution is *primitive* if $\gcd(x,y,z)=1$ and *nontrivial* if $xyz\ne0$. Beal’s conjecture asserts that there are no primitive solutions in positive integers when $r,s,n\ge3$.

[Theorem 1.2(2) of arXiv:2510.05448v2](https://arxiv.org/pdf/2510.05448v2#page=3) reduces Beal’s conjecture to four families of signatures. Choosing divisors of the exponents before applying the theorem lets us take the last exponent to be a prime $p\ge7$. After reordering the terms and adjusting signs, any counterexample would yield a nontrivial primitive integer solution of $x^r+y^s=z^p$ with signature

$$
(3,4,p),\qquad (3,5,p),\qquad (3,7,p),\qquad (4,5,p).
$$

## How the four families are treated

### Combining upper and lower bounds for $p\ge11$

**A lower bound on the odd part of $z$ can also give an upper bound on the odd part of $y$.** This reduces the number of pairs $(y,z)$ we need to consider.

Write $y=2^b t$ and $|z|=2^a w$, where $t$ is odd and $w$ is positive and odd. In [arXiv:2510.05448v2](https://arxiv.org/abs/2510.05448v2), I obtained bounds on the exponent $p$ and on the powers of primes dividing the bases. That work also gives upper bounds on weighted sums of the logarithms of the two odd parts. With $A,B>0$, a lower bound $w\ge L$ then gives

$$
A\log |t|+B\log w<C
\quad\Longrightarrow\quad
|t|<e^{C/A}w^{-B/A}\le e^{C/A}L^{-B/A}.
$$

In [my work on odd parts](https://github.com/zpzhou-io/fermat-odd-part-bounds/blob/a4c658df63935e236bf76c70027b8436319ff50d/fermat-odd-part-bounds.pdf), I obtained such lower bounds independently of the height estimates. If $L$ exceeds the largest possible $w$, the signature is excluded. Even when the bounds overlap, excluding $w<L$ removes precisely those values of $w$ for which the joint estimate allows the widest range of $t$.

For $(4,5,11)$, [Corollary 4.3](https://arxiv.org/pdf/2510.05448v2#page=18) gives $5\log |t|+33\log w<455.96$, while [Theorem 7.12](https://github.com/zpzhou-io/fermat-odd-part-bounds/blob/a4c658df63935e236bf76c70027b8436319ff50d/fermat-odd-part-bounds.pdf#page=65) gives $w\ge5\,001$. The upper bound on $|t|$ from this inequality is proportional to $w^{-33/5}$. At $w=5\,001$ it is nearly four million times as large as at $w=50\,001$.

Applying the bounds across all four families leaves only $(4,5,p)$ for $p=11,13,17,19,23$. For each remaining $w$, I use its prime factorization and the local inequalities from my earlier work to sharpen the bound on $|t|$ or rule out that $w$. The valuation bounds also restrict $a$ and $b$. The resulting [finite searches](CHECKS.md) yield no solutions.

### The prime $p=7$

[Section 8.3 of arXiv:2510.05448v2](https://arxiv.org/pdf/2510.05448v2#page=28) excludes $(3,7,7)$ because two exponents cannot both be divisible by seven. For $(3,4,7)$, writing $y^4=(y^2)^2$ would give a solution of signature $(2,3,7)$ with a square first coordinate. No such solution with nonzero bases occurs in the [classification by Poonen, Schaefer and Stoll](https://arxiv.org/abs/math/0508174).

This leaves two equations.

- **$x^3+y^5=z^7$.** [Chocian’s Theorem 1.1](https://arxiv.org/abs/2609.26996v1) excludes nontrivial primitive solutions. Its proof uses the enumeration of degree-seven fields in [Putz’s thesis](https://research.vu.nl/ws/portalfiles/portal/367784086/Thesis_CasperPutz.pdf), Theorem 3.50.
- **$x^4+y^5=z^7$.** Writing $(X,Y,Z)=(y,x^2,z)$ gives $X^5+Y^2=Z^7$ with $Y$ a square. I use Putz’s Theorem 4.33 only for square $Y$. This classification relies on degree-eight field enumerations and would force the associated algebra to be isomorphic to a particular field $L_8$. In Appendix A, I use the square condition and Hilbert reciprocity to rule out this field.

Neither the reduction to these two equations nor the argument in Appendix A uses Putz’s field enumerations.

## How the results fit together

| Source | Role in the argument | Code |
| --- | --- | --- |
| [arXiv:2503.14510v2](https://arxiv.org/abs/2503.14510v2) | [Corollary 4.4](https://arxiv.org/pdf/2503.14510v2#page=31) excludes nontrivial primitive solutions of signature $(3,3,n)$ for $n\ge3$. It follows that at most one exponent in a counterexample can be divisible by three. | [iut-diophantine-1](https://github.com/zpzhou-io/iut-diophantine-1) |
| [arXiv:2510.05448v2](https://arxiv.org/abs/2510.05448v2) | [Theorem 1.2(2)](https://arxiv.org/pdf/2510.05448v2#page=3) and [§8.3](https://arxiv.org/pdf/2510.05448v2#page=28) reduce a counterexample to four families. This work uses the exclusion of $(3,3,n)$ above and gives exponent and valuation bounds as well as joint height bounds on the bases. | [iut-diophantine-2](https://github.com/zpzhou-io/iut-diophantine-2) |
| [Lower bounds for the odd part](https://github.com/zpzhou-io/fermat-odd-part-bounds/blob/a4c658df63935e236bf76c70027b8436319ff50d/fermat-odd-part-bounds.pdf) | This manuscript establishes lower bounds for the odd part of $z$ in five families, including the four above, independently of the height estimates. | [Version 14.11](https://github.com/zpzhou-io/fermat-odd-part-bounds/tree/a4c658df63935e236bf76c70027b8436319ff50d) |
| [This report](beal-upper-lower-bounds.pdf) | I combine the bounds to exclude signatures or restrict the possible pairs $(y,z)$ for $p\ge11$. For $p=7$, I reduce the problem to two equations and use Hilbert reciprocity for $(4,5,7)$. | [Computational checks](CHECKS.md) |

My [classification of nontrivial primitive solutions of $x^2+y^3=z^{13}$](https://github.com/zpzhou-io/fermat-2-3-13/blob/63fa0a5c1937e1906f94c4a8dd1a684d27aac8a6/paper/fermat-2-3-13.pdf) gives an alternative argument for $(3,4,13)$ by writing $y^4=(y^2)^2$. The comparison already covers this case, so the proof does not require the classification or its [code](https://github.com/zpzhou-io/fermat-2-3-13/tree/63fa0a5c1937e1906f94c4a8dd1a684d27aac8a6).

## Check the calculations

From the repository root, run the following command with Python 3.10 or later. It uses only the standard library.

```sh
python -B run.py all
```

This command recomputes the [126 comparisons of bounds](2_prime_comparison.ipynb), checks the coverage and counts in both sets of [saved search results](4_search_records.ipynb) and verifies the arithmetic in Appendix A. It does not rerun the searches.

See the [verification guide](CHECKS.md) for implementation tests and the [replay instructions](replay/README.md) to repeat the searches.

## Research history

This timeline traces the independent development of my approach to Beal’s conjecture.

In late November 2026, I was studying how lower bounds for the odd part of $z$ could narrow the search ranges allowed by my earlier height estimates. By 28 November I had drafted separate studies of $(4,5,p)$ and $(3,5,p)$ with supporting computations. By 5 December I had decided to present the lower bounds for several signatures in one paper and to compare the upper and lower bounds for the four remaining families in a separate report.

| Date in Beijing (UTC+8) | Selected milestones |
| --- | --- |
| 8 Dec 2026 | My [unpublished draft on $(4,5,11)$](history/README.md#other-drafts) recorded a search over $5\,001\le w\le815\,713$ for both signs of $z$. |
| 9 Dec 2026 | I submitted [arXiv:2510.05448v2](https://arxiv.org/abs/2510.05448v2). [After Theorem 1.2](https://arxiv.org/pdf/2510.05448v2#page=3), I outlined the approach and noted that I was checking the arguments and computations. |
| 13 Dec 2026 | My working archive contains the [search results](replay/records/README.md#run-times) for $(4,5,p)$ with $p=11,13,17,19,23$. |
| 13 Dec 2026 | I brought the lower bounds for five signatures together in a [39-page working draft](history/statement-all.pdf). |
| 14 Dec 2026 | I expanded the working draft into a [62-page manuscript](history/five-signatures-v1.pdf). |
| 16 Dec 2026 | The [first release (v0.1.0)](https://github.com/zpzhou-io/beal-upper-lower-bounds/releases/tag/v0.1.0) preserves the report, programs and computation records in their original form. |

Full timeline ([English](RESEARCH_HISTORY.md) · [中文](RESEARCH_HISTORY_ZH.md)) · [Historical drafts and time records](history/README.md)

## Acknowledgements

I am grateful to Shinichi Mochizuki for his work on inter-universal Teichmüller theory. The explicit log-volume estimates of Mochizuki, Fesenko, Hoshi, Minamide and Porowski provided a starting point for my work on upper bounds.

## Use of AI

In preparing [arXiv:2503.14510v2](https://arxiv.org/abs/2503.14510v2) and [arXiv:2510.05448v2](https://arxiv.org/abs/2510.05448v2), I used generative AI extensively to polish the English and improve the exposition of my drafts. I also used it to write the code for the computational supplements and to help simplify and reorganize several proofs.

I also used ChatGPT extensively in my work on [odd-part bounds](https://github.com/zpzhou-io/fermat-odd-part-bounds/blob/a4c658df63935e236bf76c70027b8436319ff50d/fermat-odd-part-bounds.pdf) and on [the signature $(2,3,13)$](https://github.com/zpzhou-io/fermat-2-3-13/blob/63fa0a5c1937e1906f94c4a8dd1a684d27aac8a6/paper/fermat-2-3-13.pdf). For this report, I used ChatGPT to explore ideas, develop and examine arguments, and write and review programs. ChatGPT drafted the full report under my direction and helped me compile the research history. My independent review of the report is ongoing.

## Citation and license

Please cite the [report](CITATION.cff) when using these computations. The [MIT License](LICENSE) covers my Python and C++ programs and the code cells in the notebooks. The manuscripts, their LaTeX source, explanatory text and recorded outputs are excluded from that grant.

Copyright © 2026 Zhong-Peng Zhou.

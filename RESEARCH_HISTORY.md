# Research history

[Chinese version](RESEARCH_HISTORY_ZH.md) · [Research report](beal-upper-lower-bounds.pdf) · [Historical drafts and time records](history/README.md)

This account traces how I used height bounds and lower bounds for the odd part to identify the intervals that still required a search. The report uses height estimates that depend on inter-universal Teichmüller theory (IUT). My independent review of the full argument is ongoing.

**Dates are in Beijing time (UTC+8).** Whenever I give a time of day, I also give the full date and time in UTC. Several lines of work overlapped. I describe the results as stated in each manuscript. Dates of drafts and revisions refer to those versions alone.

ChatGPT helped me compile this account from my recollections, working notes, drafts, screenshots, computation logs and conversations with ChatGPT in 2026.

I have included a selection of historical materials here. Other research notes, intermediate drafts, computation records and conversations with ChatGPT remain in my private archive and are not included in this repository. I have indicated where an account rests solely on my recollection.

For the computations supporting this report, see the [verification instructions](CHECKS.md), [search results and original records](replay/records/README.md) and [rerun records](results/fresh/).

## March–October 2025

In March I submitted my first paper ([arXiv:2503.14510v1](https://arxiv.org/abs/2503.14510v1)). I recall drafting my second paper that same month. In October I submitted the second paper ([arXiv:2510.05448v1](https://arxiv.org/abs/2510.05448v1)). The reduction in that version left 2,446 signatures to consider for Beal’s conjecture, up to permutation.

## November 2026 · Four families and five signatures

### 21–23 November

I studied how to narrow the range of cases by combining explicit height bounds, reductions of the exponents and finite searches. I later stated the reduction in [Theorem 1.2(2) of the revised second paper](https://arxiv.org/pdf/2510.05448v2#page=3). When all three exponents are at least three, replacing exponents by suitable divisors and permuting them leaves four families, with $n$ an integer at least seven.

$$
(3,4,n),\qquad (3,5,n),\qquad (3,7,n),\qquad (4,5,n).
$$

For the equation $x^r+y^s=z^p$, I write $p$ for a prime and $w$ for the odd part of $|z|$, so that $|z|=2^a w$ with $w$ positive and odd. I later included $(2,3,p)$ in the paper on lower bounds. This is why that paper treats five signatures while the present report concentrates on the four families above.

During these days I studied restrictions on the odd part for $(4,5,n)$ and prepared separate drafts on $(2,3,13)$, $(2,3,17)$ and $(2,3,19)$. For $(3,4,p)$ I began to exploit the extra square condition in $y^4=(y^2)^2$ and studied the case $(3,4,23)$.

### 25–26 November

I pursued lower bounds for $(3,7,p)$, reviewed the bounds I had obtained for $(4,5,n)$ and $(3,5,n)$, and considered how to establish lower bounds independently of IUT. I also continued to revise the explicit estimates and computations in [my first paper](https://arxiv.org/abs/2503.14510v2).

### 27–28 November

I compared number field descent calculations for $(4,5,17)$ and $(4,5,19)$ with the height bounds then available. By 28 November I had prepared separate drafts on lower bounds for $(4,5,p)$ and $(3,5,p)$, together with the supporting computations.

For $(3,7,p)$ I computed spaces of Hilbert modular forms, Hecke operators and new subspaces at several levels.

### 29–30 November

I examined how the lower bounds for $(4,5,n)$ and $(3,5,p)$ could narrow the search intervals obtained from the upper bounds in [my second paper](https://arxiv.org/abs/2510.05448v2). I planned to write up this work.

I ran local computations for $(4,5,13)$, continued work on the number field descent and local restrictions for $(4,5,11)$, and assembled the lower-bound calculations for $(3,7,11)$ and $(3,7,13)$.

**I also recall** spending several days in late November and early December running searches on my computer in order of increasing $w$, mainly for $(4,5,11)$ and $(4,5,13)$. I did not record the details of those particular runs in my conversations with ChatGPT at the time. I had accumulated a large number of search programs downloaded from the ChatGPT website. When I later cleared out those programs, I also deleted most of the files associated with these runs. I can therefore no longer reconstruct the exact date and search interval of each run.

## December 2026 · Bounds and search intervals

### 2–4 December

I continued revising the valuation restrictions, explicit height bounds and upper bounds for the odd part in [my second paper](https://arxiv.org/abs/2510.05448v2). I developed and refined finite search programs for several signatures, including $(4,7,n)$ and $(5,7,n)$. For $(3,4,p)$ I checked the relevant local Frobenius traces.

### 5 December

By this date I had a plan for two manuscripts. I would collect the lower bounds for the different signatures in one paper. A separate report would compare the upper and lower bounds for the four families and describe the searches over the intervals where the bounds overlap.

I also rechecked the interval estimates, eight height bounds and the search with all three exponents at least nine in [my first paper](https://arxiv.org/abs/2503.14510v2). In parallel I continued revising Sections 5–7 of [my second paper](https://arxiv.org/abs/2510.05448v2).

### 6 December

I timed the direct search for $(3,5,11)$ and searched intervals for $(3,7,p)$ at several exponents, including $17,19,23$.

In the 6 December draft of my second paper, Corollary 4.3 on page 17 gives the bound $11\log w<149.73$ for $(4,5,11)$. I searched downwards from the largest odd part allowed by that bound. The local program reported that it had checked all 382,857 odd values in $50\,001\le w\le815\,713$ for both signs of $z$ and found no solutions. I continued at smaller values of $w$ that day.

I also continued revising and checking the finite searches and arguments in Section 8 of [my second paper](https://arxiv.org/abs/2510.05448v2).

### 7–8 December

I continued reviewing and revising [my first paper](https://arxiv.org/abs/2503.14510v2), [my second paper](https://arxiv.org/abs/2510.05448v2) and their computational supplements. I compiled the Hecke sieve results for $(3,5,p)$, wrote a draft on lower bounds for $(3,7,p)$ using the modular method, and rechecked the levels in the modular form computations for $(3,7,11)$.

By 8 December I had written a separate draft on $(4,5,11)$. Theorem 1.1 of that draft states the bound $w>5\,000$ for primitive integer solutions with $|x|,|y|,|z|>1$. Its generalized Riemann hypothesis (GRH) assumption applies only to the class group and unit computations for the pure quintic fields left uncertified in Section 3.

*Finite calculation 8.2* of the same draft records a separate computation. Using the height estimates of 6 December, I searched all odd $w$ in $5\,001\le w\le815\,713$ for both signs of $z$ and found no non-trivial primitive solutions. The integer search itself did not use the GRH assumption. Theorem 1.2 of the draft excludes all non-trivial primitive integer solutions under the hypothesis of Theorem 1.1 and the height inequalities of Section 7.

The PDF I retained for this draft carries an [embedded timestamp](history/README.md#other-drafts) of 8 December 2026, 05:35:25 Beijing time (7 December 2026, 21:35:25 UTC). The content signature covers the table of search results on page 7.

### 9 December

I submitted the revised version of my second paper ([arXiv:2510.05448v2](https://arxiv.org/abs/2510.05448v2)). In the [paragraph following Theorem 1.2 on page 3](https://arxiv.org/pdf/2510.05448v2#page=3), I outlined how to combine the height bounds and the lower bounds for the odd part in the four remaining families. The last two sentences describe the status of the work at the time.

> We then search the resulting ranges. We are now checking the arguments and computations and will present the details in a subsequent work.

### 10 December

I submitted the revised version of my first paper ([arXiv:2503.14510v2](https://arxiv.org/abs/2503.14510v2)). The submission date on arXiv is 9 December 2026 UTC, which was already 10 December 2026 in Beijing.

### Parallel work on 9–12 December

I revised the manuscript on $(2,3,13)$, particularly the twists of the modular curve and the local argument at $7$. I also continued studying lower bounds for the odd part in the general family $(2,3,p)$.

## December 2026 · The five-signature manuscript and the report

### 13 December

I cross-checked the sieve computations for $(3,4,p)$ and $(3,5,p)$ and ran further interval searches for $(3,7,p)$.

Using the height estimates of 9 December, I repeated the search over $5\,001\le w\le815\,713$ for $(4,5,11)$. The working archive from that day contains the [results of five searches](replay/records/README.md) for $(4,5,p)$ at $p=11,13,17,19,23$. The programs performed 130,253 exact tests and found no solutions in the intervals searched.

That morning I assembled [five individual drafts](history/README.md#other-drafts) and their supporting computations. I then combined them into a [39-page working draft](history/statement-all.pdf). Sections 3 and 4 present proof outlines for $(3,5,p)$ and $(3,7,p)$, respectively.

The embedded timestamp reads **13 December 2026, 15:13:53 Beijing time (13 December 2026, 07:13:53 UTC)**.

### 14 December

I brought together the work of the preceding weeks in a [62-page manuscript on lower bounds for five signatures](history/five-signatures-v1.pdf). I also saved the LaTeX source and supporting computational materials. I refer to this version as v1 after its filename, `five-signatures-v1.pdf`.

The embedded timestamp reads **14 December 2026, 02:25:23 Beijing time (13 December 2026, 18:25:23 UTC)**. Later revisions supersede both drafts. The [archive notes](history/README.md) give the file hashes and explain how the signatures and timestamps were checked and what those checks establish.

### 14–16 December

I continued reviewing and refining the lower-bound arguments for the five signatures and checking the programs and computation records. I reviewed the upper bounds, lower bounds and finite searches together as I wrote [the present report](beal-upper-lower-bounds.pdf).

By 8 December I had completed the integer search for both signs of $z$ and every odd $w$ in $5\,001\le w\le815\,713$, as recorded in *Finite calculation 8.2* of my separate draft on $(4,5,11)$. On 13 December I [repeated the search over the same interval](replay/records/README.md) using updated height estimates.

I had also run local searches for small odd parts in $(4,5,11)$. I later deleted the relevant search records while clearing out the programs, so I could not provide those results to ChatGPT when I asked it to help prepare the 39-page working draft and the 62-page first version (v1) of the paper on five signatures. At the time, I gave priority to reviewing and refining the main arguments and deferred rerunning those searches and generating the corresponding computational certificates. The bounds in those two drafts therefore reflected only the material available for writing them and did not cover all the searches I had already carried out.

In a subsequent revision, I rechecked the number field computations for small odd parts and prepared the corresponding computational certificates for the revised manuscript.

For $(4,5,11)$, [Theorem 5.1 of the 39-page working draft](history/statement-all.pdf#page=29) gives $w\ge727$, and [Theorem 6.1 of v1](history/five-signatures-v1.pdf#page=50) gives $w\ge739$. Both give $w\ge1\,031$ when $z<0$. [Theorem 7.12 of v14.11](https://github.com/zpzhou-io/fermat-odd-part-bounds/blob/a4c658df63935e236bf76c70027b8436319ff50d/fermat-odd-part-bounds.pdf#page=65) gives $w\ge5\,001$ for both signs of $z$, matching the lower endpoint of the interval I had already searched. None of these three theorem statements includes a GRH assumption. The companion repository for the lower-bound paper contains the [programs and records for Computation 7.11](https://github.com/zpzhou-io/fermat-odd-part-bounds/tree/a4c658df63935e236bf76c70027b8436319ff50d/computations/4511).

## 15–16 December 2026 · Preparing the materials for release

### 15 December

OpenAI added the manuscript [*Beal’s conjecture and primes of order three*](https://github.com/openai/math/blob/b114a055eff859a44125453ac48797b1e16702db/preprints/Beals-conjecture-and-primes-of-order-three-December-14-2026/README.md), dated 14 December 2026, to its mathematics repository. GitHub records several distinct events for this update.

| GitHub record | Beijing time (UTC+8) | UTC |
|---|---|---|
| [Original commit containing the manuscript](https://github.com/openai/math/commit/b114a055eff859a44125453ac48797b1e16702db) | 2026-12-15 15:37:17 | 2026-12-15 07:37:17 |
| [Push creating the remote branch](https://api.github.com/repos/openai/math/activity?ref=refs%2Fheads%2Fcodex%2Fupdate-12-14&activity_type=branch_creation) | 2026-12-15 15:43:28 | 2026-12-15 07:43:28 |
| [Merge commit on the main branch](https://github.com/openai/math/commit/d8a83e95f2784780115951f4e26343f0de305676) | 2026-12-15 15:46:08 | 2026-12-15 07:46:08 |

At **22:49 Beijing time on 15 December 2026 (15 December 2026, 14:49 UTC)**, I received a message telling me that OpenAI had made this manuscript available on GitHub. I was still revising the paper on lower bounds and preparing the report on upper and lower bounds. I immediately began assembling my existing manuscripts, programs and computation records for release on GitHub so that others could examine and check them.

### 16 December

I uploaded the paper on $(2,3,13)$ and the paper on lower bounds for five signatures to separate GitHub repositories, each with its supporting computations. The table gives the creation time of the `master` branch in each repository.

| Companion repository | Beijing time (UTC+8) | UTC |
|---|---|---|
| [Paper and computations for $(2,3,13)$](https://github.com/zpzhou-io/fermat-2-3-13/tree/63fa0a5c1937e1906f94c4a8dd1a684d27aac8a6) | 2026-12-16 01:43:27 | 2026-12-15 17:43:27 |
| [Paper and computations on lower bounds for five signatures](https://github.com/zpzhou-io/fermat-odd-part-bounds/tree/a4c658df63935e236bf76c70027b8436319ff50d) | 2026-12-16 03:02:46 | 2026-12-15 19:02:46 |

At **07:27:01 Beijing time on 16 December 2026 (15 December 2026, 23:27:01 UTC)**, I published the [first release of this repository (v0.1.0)](https://github.com/zpzhou-io/beal-upper-lower-bounds/releases/tag/v0.1.0). It includes [version 1.15 of the report on upper and lower bounds](https://github.com/zpzhou-io/beal-upper-lower-bounds/blob/6f4d1377e96df52d5b0cf2887b480199563d9c2f/beal-upper-lower-bounds.pdf), the accompanying programs and the computation records.

This account ends with the first release. The [commit history](https://github.com/zpzhou-io/beal-upper-lower-bounds/commits/master/) records subsequent revisions.

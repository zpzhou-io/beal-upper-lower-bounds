# Historical drafts and time records

[Research history](../RESEARCH_HISTORY.md) · [Chinese version](../RESEARCH_HISTORY_ZH.md) · [Repository home](../README.md)

I have selected two drafts to illustrate the development of the lower-bound paper. For the bounds used in the report, see [version 14.11](https://github.com/zpzhou-io/fermat-odd-part-bounds/blob/a4c658df63935e236bf76c70027b8436319ff50d/fermat-odd-part-bounds.pdf). The [computational checks](../CHECKS.md) describe how to verify the calculations in the report.

| File | Pages | Title |
|---|---:|---|
| [statement-all.pdf](statement-all.pdf) | 39 | *Odd parts in five families of generalized Fermat equations* |
| [five-signatures-v1.pdf](five-signatures-v1.pdf) | 62 | *Lower bounds for the odd part in five families of generalized Fermat equations* |

## PDF time records

| File | Event | Beijing time (UTC+8) | UTC |
|---|---|---|---|
| 39 pp. | C2PA creation | 2026-12-13 15:13:53.170513 | 2026-12-13 07:13:53.170513 |
| 39 pp. | RFC 3161 timestamp | 2026-12-13 15:13:53.388852 | 2026-12-13 07:13:53.388852 |
| 62 pp. | C2PA creation | 2026-12-14 02:25:22.660343 | 2026-12-13 18:25:22.660343 |
| 62 pp. | RFC 3161 timestamp | 2026-12-14 02:25:23.262977 | 2026-12-13 18:25:23.262977 |

**SHA-256 of the complete files**

```text
30935e7415a087dd9e4ad0cf8c1ee9203cdee865cd4fa2e288a4e11d5974abff  statement-all.pdf
17a97c0f76333b8deef7a99a6216863729ef1b3ea049cfdeb2cebf3064317979  five-signatures-v1.pdf
```

<a id="other-drafts"></a>

## Other drafts retained by the author

The following times come from the RFC 3161 tokens embedded in eight PDFs I keep in my personal archive. The first three are individual studies. The original drafts on $(3,7,p)$ and $(3,5,p)$ dated 8 December are in Chinese. The last five are drafts for the five-signature paper. Only the two PDFs listed above are distributed as historical drafts here.

| Signature | PDF | Beijing time (UTC+8) | UTC |
|---|---|---|---|
| $(3,7,p)$ | `fermat37_modular_bounds.pdf` | 2026-12-08 04:49:50 | 2026-12-07 20:49:50 |
| $(4,5,11)$ | `fermat_4_5_11.pdf` | 2026-12-08 05:35:25 | 2026-12-07 21:35:25 |
| $(3,5,p)$ | `fermat35_odd_part_proof.pdf` | 2026-12-08 06:27:07 | 2026-12-07 22:27:07 |
| $(3,4,p)$ | `fermat34.pdf` | 2026-12-13 06:58:13 | 2026-12-12 22:58:13 |
| $(3,5,p)$ | `fermat35.pdf` | 2026-12-13 07:00:04 | 2026-12-12 23:00:04 |
| $(3,7,p)$ | `fermat37.pdf` | 2026-12-13 07:02:18 | 2026-12-12 23:02:18 |
| $(4,5,p)$ | `odd45.pdf` | 2026-12-13 07:20:21 | 2026-12-12 23:20:21 |
| $(2,3,p)$ | `odd23-proof.pdf` | 2026-12-13 07:22:45 | 2026-12-12 23:22:45 |

The content signatures and document hashes of all eight PDFs were verified. The timestamp signatures verified using the supplied OpenAI TSA root, with the same trust limitation described below. In the 8 December draft on $(4,5,11)$, page 7 contains the table for *Finite calculation 8.2*. The signature covers that page. The [five JSON records](../replay/records/README.md) belong to a separate series of searches and have their own program logs.

## How to read the records

The 39-page draft describes Sections 3 and 4 as outlines. The designation *v1* for the 62-page manuscript follows its original filename and the accompanying materials. Neither title page gives an author’s name. [Theorem 5.1 of the working draft](statement-all.pdf#page=29) and [Theorem 6.1 of v1](five-signatures-v1.pdf#page=50) state the bounds for $(4,5,p)$ in the respective versions.

The timeline uses the embedded [RFC 3161](https://www.rfc-editor.org/rfc/rfc3161.html) times, dropping fractional seconds. Each token refers to the corresponding content signature. The C2PA creation action is a separate assertion by the generating service. Neither time dates the start of the research or the completion of a proof.

- **File integrity.** From the repository root, `python -B run.py integrity` checks the two historical PDFs, including their embedded credentials, against the [archive checksums](../SHA256SUMS). It also checks the run log and the files listed in the [search manifest](../replay/SHA256SUMS). This command checks file hashes only.
- **Content signature.** The credentials in the two historical PDFs identify OpenAI Media Service. The PS256 signatures, the three assertion digests in each credential and the PDF data hashes verified. The signed ranges include every page content stream and exclude the credential itself. The signing chains verified against SSL.com C2PA RSA Root CA 2025 from the [C2PA signing list](https://github.com/c2pa-org/conformance-public/blob/main/trust-list/C2PA-TRUST-LIST.json), sequence 8.
- **Timestamp trust.** Each RFC 3161 token matches the corresponding C2PA content signature. The token signature verifies when the OpenAI TSA Root CA supplied with the token is explicitly trusted. I could not establish a chain to the [public C2PA TSA Trust List](https://github.com/c2pa-org/conformance-public/blob/main/trust-list/C2PA-TSA-TRUST-LIST.json) (sequence 5). Under [C2PA 2.2, §15.8](https://spec.c2pa.org/specifications/specifications/2.2/specs/C2PA_Specification.html), a validator using that list alone disregards these timestamps when checking the validity period of the content-signing certificate.

These records document the versions and the times reported by the service. They provide no independent certification of personal authorship, first public availability or mathematical correctness.

### Release records

The time when I received the news is my own account, to the minute.

[Selected GitHub fields](github-events.json) distinguish commit dates from push events. The merge commit is dated 2026-12-15 07:46:08 UTC (2026-12-15 15:46:08 Beijing time). The separate `merged_at` field on [pull request #9](https://github.com/openai/math/pull/9) reads 2026-12-15 07:46:09 UTC (2026-12-15 15:46:09 Beijing time). The two timestamps describe different GitHub records.

### First release of this repository

GitHub records the publication of [v0.1.0](https://github.com/zpzhou-io/beal-upper-lower-bounds/releases/tag/v0.1.0) at 07:27:01 Beijing time on 16 December 2026 (15 December 2026, 23:27:01 UTC). The [release commit](https://github.com/zpzhou-io/beal-upper-lower-bounds/commit/6f4d1377e96df52d5b0cf2887b480199563d9c2f) contains [the report](https://github.com/zpzhou-io/beal-upper-lower-bounds/blob/6f4d1377e96df52d5b0cf2887b480199563d9c2f/beal-upper-lower-bounds.pdf), the accompanying programs and the computation records.

To check the files in that release, use the [original checksums for all 84 files](https://github.com/zpzhou-io/beal-upper-lower-bounds/blob/6f4d1377e96df52d5b0cf2887b480199563d9c2f/SHA256SUMS). The working branch keeps checksums for the historical drafts and search materials. Revisions to the report and its exposition leave those records unchanged.

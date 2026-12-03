# G04.6 Round 3 — Targeted citation-chain audit · 03/12/2026

Baseline: `fdb510132bc3e3b7ade14fcbbdf4915cbd79fb44`; G05 v3 blob `8710e3ef1e1f5327407ece16cc8f1d3214e4a63d`. Independent scientific review from public sources; no private records, implementation execution, or protocol change. Extends [earlier review](G04_6_SCIENTIFIC_REVIEW_20261203_VI.md). No systematic-review or exhaustive priority claim.

## Search and evidence level

Queries: Jahangirova oracle assessment improvement and subsequent empirical validation; evolutionary assertion oracle improvement; false satisfactions metamorphic testing sentiment analysis and cited follow-ups; OCR/image processing MT; missing reference standard verification bias; official EASE 2027 dates and track pages. Screened publisher and institutional abstracts, conference program records and indexed reference excerpts. Direct links below identify sources. Full papers were not systematically read. Several publisher/CFP pages returned access errors; do not treat those as screened full texts.

| Record | Evidence inspected | Consequence |
| --- | --- | --- |
| Jahangirova et al., Test Oracle Assessment and Improvement, ISSTA 2016 ([UCL](https://discovery.ucl.ac.uk/id/eprint/1493269/)) | Institutional abstract; already cited | Oracle quality as object of evaluation, FP/FN detection via generated tests and mutants, are established. |
| OASIs, ISSTA 2018 ([UCL](https://discovery.ucl.ac.uk/id/eprint/10055112/)) | Institutional abstract; already cited | Same research lineage, not an independent novelty gap. |
| Jahangirova et al., An Empirical Validation of Oracle Improvement, IEEE TSE, online 2019 ([UCL](https://discovery.ucl.ac.uk/id/eprint/10079134/), [DOI](https://doi.org/10.1109/TSE.2019.2934409)) | Institutional abstract and metadata | Two human studies, 68 participants in total. Human oracle assessment/improvement has prior empirical validation. Not evidence of effectiveness on document readers. |
| Terragni et al., Evolutionary Improvement of Assertion Oracles, ESEC/FSE 2020 ([conference record](https://2020.esec-fse.org/details/fse-2020-papers/184/Evolutionary-Improvement-of-Assertion-Oracles), [DOI](https://doi.org/10.1145/3368089.3409758)) | Conference abstract and indexed author manuscript excerpt referencing OASIs | GAssert searches assertion space to reduce both error types; evaluated on 34 Java methods across seven code bases. D4 instead withholds decisions, not assertion repair. Strong prior art against claiming new oracle improvement. |
| Jiang, Chen and Wang, On the effectiveness of testing sentiment analysis systems with metamorphic testing, IST 150 (2022) ([HKUST record](https://researchportal.hkust.edu.hk/en/publications/on-the-effectiveness-of-testing-sentiment-analysis-systems-with-m/), [DOI](https://doi.org/10.1016/j.infsof.2022.106966)) | Institutional abstract, metadata | False satisfactions despite a failing execution can distort conclusions about systems. Twenty MRs, four sentiment systems. This is particularly close to evaluation-validity motivation; not a direct MRZ or pointwise reference guard comparator. |
| ISVMT: An approach of indicator systems validation based on metamorphic testing and data mutation (2025), [DOI](https://doi.org/10.1016/j.infsof.2025.107944) | Indexed publisher excerpt citing Jiang et al. [35]; direct page inaccessible | Forward citation lead for false satisfaction; detailed method comparison not verified. |
| Metamorphic Testing of Relation Extraction Models (2023), [publisher](https://www.mdpi.com/1999-4893/16/2/102) | Indexed excerpt only | Extraction is already an MT application domain. Full comparison pending. |
| Anticipating missing reference standard data when planning diagnostic accuracy studies, BMJ 2016 ([article](https://www.bmj.com/content/352/bmj.i402)) | Indexed abstract and article excerpts | Verification bias and complete-case bias are established methodological problems. Cross-domain analogy, not evidence about eKYC performance. |
| Missing values and inconclusive results in diagnostic studies: a scoping review (2023), [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10540494/) | Indexed article excerpts | Separating missing reference standard, missing index test, and inconclusive result has established precedent. G05 should explicitly position its software-testing instantiation rather than claim the general distinction new. |

Actual chain evidence: GAssert author manuscript index explicitly refers to OASIs; ISVMT index explicitly refers to Jiang et al. These are two targeted forward citation leads, not a complete citing-paper graph. The 2016/2018/2019 oracle-assessment records also share the same author/tool lineage. Unsuccessful OCR-specific search is not evidence of absence. Full text and bibliographic verification of all references remain open.

## Implications for G05 v4

1. Include empirical oracle assessment and GAssert as direct prior work, Jiang et al. as nearest evaluation-validity challenge, and diagnostic verification bias as a short methodological analogy only.
2. Distinguish MR satisfaction from pointwise FAULT/NO_FAULT/UNKNOWN; do not equate false satisfactions to D4 false negatives without independent truth.
3. Novelty candidate remains the specific integration of a matched reference guard, finite-frame accounting, and field/precision eligibility audit. Endpoint/domain difference alone does not establish significance.
4. No evidence of superiority over a guard-equivalent baseline; no first-of-kind claim, new abstention theory, new dataset or general diagnostic-statistics claim.
5. A defensible main question is whether the proposed evaluation can identify reader-fault effects once the admissibility intervention and eligible frame are specified. A necessary condition is not proof of practical benefit.

## Exit

ROUND3_TARGETED_SCREEN_COMPLETE / NOVELTY_NOT_ESTABLISHED. Do not launch another broad screen merely to accumulate citations. Next: independent technical handoff, targeted full-text verification of the strongest unresolved overlap, decide contribution and track using [peer review](G05_V3_INDEPENDENT_PEER_REVIEW_20261203_VI.md). No new inference, experiments, C2 or IFV work.

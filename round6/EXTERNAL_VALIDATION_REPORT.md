# Testing the same review policy on new documents

**Finding.** Under an unchanged review rule, OldConf and Joint T4 retrieved different errors on receipts. Joint found one more on the IDSpace preview. The IDNet Estonia queue was empty. These exploratory tests cannot resolve a 10 percentage point advantage in either direction. There is still no verified external physical ID cohort.

## Observed Small to Medium queues

| Cohort | Documents / fields | Changes | Regressions / recoveries / changed double failures | Slots | Old / Joint hits | Old only / shared / Joint only |
|---|---:|---:|---:|---:|---:|---:|
| CORD test | 100 / 897 | 39 | 6 / 31 / 2 | 8 | 3 / 3 | 1 / 2 / 1 |
| IDSpace synthetic preview | 90 / 180 | 17 | 7 / 5 / 5 | 3 | 0 / 1 | 0 / 0 / 1 |
| IDNet synthetic EST | 100 / 200 | 0 | 0 / 0 / 0 | 0 | no queue | 0 / 0 / 0 |
| DocXPand S42 | 1,800 fields | 338 | 83 / 77 / 178 | 68 | 48 / 32 | 25 / 23 / 9 |
| MIDV C00 S42 | 33 IDs / 198 | 47 | 8 / 7 / 32 | 9 | 6 / 6 | 2 / 4 / 2 |

S42 rows are frozen comparisons from round5/CLUSTER_DEPENDENCE.json. No prior OCR was rerun. The DocXPand lead of 19.28 pp had a crossed range of −4.00 to +37.18 pp. Eight clean mobile events came from seven IDs. The field roles, nuisance factors and queue sizes differ, so a change in ranking does not identify a causal domain effect. No combined estimate or independent layout count across sources is justified.

**What review misses.** Both readers gave identical incorrect outputs in 27 CORD and 41 IDSpace fields. Different wrong outputs added another 2 and 5 cases inside the queues. These are errors against the supplied labels under exact scoring. They do not establish the cause of the mismatch. A release process testing absolute accuracy also needs an audit of unchanged values. For regression retrieval alone, no unchanged value can be a regression under the same reference.

## Uncertainty and statistical strength

We used matched draws, reselection and cutoff tie averaging under the frozen protocol. Gaps are OldConf minus Joint T4 recall.

* **CORD** yielded 6/897 events (0.67%). Five came from a single receipt and the sixth from one other receipt. Recall was 50.00% for both. Only 8,602 of 10,000 document draws had a denominator. We withheld the percentile range under the 95% validity rule. Omitting either event receipt in turn gave gaps from −20 to 0 pp. We had no reliable merchant or layout grouping.
* **IDSpace** yielded 7/180 (3.89%), one per event document in three of nine country types (ESP 3, EST 1, LVA 3). Recall was 0% versus 14.29%. The nested country-type then document range was [−57.14, +12.50] pp (9,510 valid draws, 490 without events, 512 draws with rounded budget zero including draws without events). Document-only resampling gave [−50.00, +16.67] pp (9,992 valid). Omitting one event document ranged from −16.67 to 0 pp. Country is a proxy for design. All ranges are diagnostics.
* **IDNet** had 200 correct pairs and no changes. Recall, the gap and their uncertainty are undefined. The preselected 100 positives from one layout stay fixed despite the empty queue.

The document-cluster variance of event prevalence divided by the iid field variance was 4.33 for CORD and 0.96 for IDSpace. For document i with m_i fields and r_i events, the numerator is G/(G−1) times the sum of squared (r_i − p m_i) divided by total fields squared, with G documents and pooled prevalence p. The denominator is p(1−p)/(N−1). This diagnostic measures incidence, not paired recall precision. Deletion diagnostics were added after scoring.

Even the larger new event count of seven is far below the earlier iid planning example of 321–336 independent regression events. One additional hit would move CORD recall by 16.67 pp or IDSpace by 14.29 pp. There are too few clusters with paired policy differences to validate a population model for power or Type I error. A confirmatory study remains blocked pending representative independent clusters, credible event yield and dependence estimates, a frozen sample size and prospective evaluation of full-queue reranking at the fixed review fraction. No equivalence, noninferiority or confirmatory power claim follows.

## Within-source sensitivity and measured costs

Recomputing each role queue separately changes its budget. Item prices had 19 changes, two regressions and four slots, with hits 2 vs 1. Settlement had 18 changes, four regressions and four slots, with hits 1 vs 3. Quantity had two changes and no regressions. IDSpace numbers had eight changes, three regressions and two slots (0 vs 0). Expiry had nine changes, four regressions and two slots (1 vs 1). Role hits cannot be summed to recover the pooled policy.

| Cohort | Base calls | Base wall / process CPU seconds | Extra evaluations | Probe wall / process CPU seconds |
|---|---:|---:|---:|---:|
| CORD | 1,794 | 128.78 / 128.53 | 1,014 | 73.35 / 73.26 |
| IDSpace | 360 | 26.17 / 26.16 | 442 | 36.21 / 36.19 |
| IDNet EST | 400 | 27.99 / 27.97 | 0 | 0 / 0 |

One serial pass each, CPU provider, one thread, one warm-up per reader, batch one. Base time includes both reads, probing adds 13 model evaluations per reader per disagreement in these runs. We exclude acquisition, cropping and ranking. The observations cannot estimate repeated-run latency variability. See RESULT_BY_DATASET.csv and CLUSTER_ANALYSIS.json for full precision and valid denominators.

## Provenance and limits

* Park et al., [CORD, 2019](https://github.com/clovaai/cord), [v2 test](https://huggingface.co/datasets/naver-clova-ix/cord-v2). All 100 test images had unique metadata IDs and decoded pixels. Of 2,356 annotated words, 847 fell outside allowed roles, 517 were keys and 95 failed format or vocabulary. Only annotated numeric words entered OCR. This is a cross-domain receipt task.
* Xie et al., [IDSpace](https://arxiv.org/abs/2609.03052), [template preview](https://huggingface.co/datasets/cactuslab/IDSpace). All ten public template partitions screened. We excluded 200 altered images and ten RUS documents lacking the selected number role. The 90 retained numbers and synthetic profiles were unique. No exact file match to the 1,998 available earlier image hashes. No independent mobile truth or scan link was established.
* cactuslab, [IDNet-2025](https://huggingface.co/datasets/cactuslab/IDNet-2025). We linked 5,979 positive EST images exactly to original annotations, sorted by a predeclared hash and enrolled the first 100 eligible documents. None of the 100 failed the overlap or box screens. We checked number, synthetic name/birth profile and decoded pixel equality against preview positives. The two sources can still share designs, generator and related images. This bounded sample cannot represent all IDNet or the scanned variants.

The dataset cards specify [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes comprise field selection, perspective rectification or box cropping and derivation of numeric recognition scores. Original annotations supply reference values. No predicted labels, images, personal attributes, transcriptions or weights are distributed. SOURCE_ELIGIBILITY.csv includes access and rights exclusions. DATASET_MANIFEST.json pins all 23 inputs. No public hosting was changed.

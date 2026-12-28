# Capture to crop · PROXY_ONLY

No independent linkage key was recovered for the six hidden cases or the separate marginal case. Independent links verified = 0. All seven keys are missing, so the number of ambiguous independent candidates is unknown. The public field and cluster pseudonyms have no released capture crosswalk. The available aggregate case profiles contain document type, modality and role, which cannot by themselves identify a capture in a repeated-document design. The historical source specifies private capture_idx and fidx joins, but those private tables are absent from this workspace and the inspected history. See linkage_protocol.md for the offline recovery route.

## Retrospective signature sensitivity

Group both reader rows by released field ID, requiring consistent cluster and membership flags. Use the 1,492 Shared pairs for the six hidden cases. For the separate candidate-only box, use the 152 nonshared M20-ALL pairs, because the released rows do not distinguish individual box owners. Coarsen both sides from their common four-decimal export precision to three and two decimals with Python round. No higher precision is imputed. The algorithm enumerates injective assignments by dynamic programming over fields and a bitmask of cases, counting each assignment once. It does not use outcomes to select candidates. For each candidate map count correct-to-error transitions and strict headroom decreases on the full paired scores.

| Signature | Digits | Unique cases / 6 | Injective maps | Crop regressions | Headroom decreases |
|---|---:|---:|---:|---:|---:|
| Both confidences and both headrooms | 4, 3 or 2 | 6 | 1 | 4 | 0 |
| Both confidences only | 4 or 3 | 6 | 1 | 4 | 0 |
| Both confidences only | 2 | 2 | 2,328,480 | 1–4 | 0–4 |

Four-decimal confidence alone yields the same six links despite global collisions among 1,131 fields. Each four- and three-decimal leave-one-score-out analysis agrees. At two decimals, removing one score can leave up to three ambiguous cases. See linkage_sensitivity.csv for all variants. Ranges are marginal extrema over the admissible injective maps, without probabilistic weights. They are not confidence intervals.

Three application cases classified as homoglyph confusions and one of the two case-only cases exhibit a crop regression. The remaining case-only pair agrees incorrectly, and the truncation or extra-token pair agrees correctly. No linked hidden pair shows a headroom decrease. These lexical classes concern the application error, not a determination of semantic harm or cause. Four crop regressions and four application content discrepancies refer to different subsets.

The separate marginal error has only two released v6 matching scores. Together they uniquely match a nonshared crop on which the isolated predictions improve from incorrect to correct. Its v6 confidence alone gives two candidates at four decimals. It stays outside every six-case denominator.

**Interpretation.** Excluding headroom from high-precision matching removes its direct use as both key and measured variable. Agreement is still conditional on the same archived export. Neither signature uniqueness nor rounded agreement supplies an independent identity, pixel correspondence or fault attribution.

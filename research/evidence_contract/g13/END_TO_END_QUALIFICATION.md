# G13.11-F end-to-end qualification

Vintern-1B-v3_5 with the frozen task-adapted `partial_42/step_0320` weights executed on the same two development panels. The base revision is `b98f263eab246eb5269ade64edbdca8a887dc44d` (MIT upstream card). The adapter SHA-256 is `98835d5922f968ce29681e2ec9a2b85f26e87d7ea9538fbfb701cc37cc8a6b27`. The trial used local BF16 CUDA, the predicted FastViT geometry, two 448 px tiles, greedy decoding, seed 42, a 128-token generation cap, and one invocation per image. The prompt SHA-256 is `9a5bd99ae0a3ea24c11ab4fa7a21d7bc94afb907383284242b8debd75c0e3c82`. The runtime uses PyTorch 2.7.1+cu126, Transformers 4.46.3 and PEFT 0.14.0. Native confidence and verified role grounding are unavailable. [Frozen protocol](QUALIFICATION_PROTOCOL.md) · [Exposure audit](QUALIFICATION_DELTA.md)

## Output diagnosis and bounded correction

The strict parser received 46/60 JSON objects on the primary panel. Of those, 21 objects supplied all three requested keys and additional keys outside the native V2 schema. Fourteen captures failed the JSON-object check, and two reached the generation cap. A compatibility sensitivity allowing a whole fenced JSON object and known native V2 keys recovered zero additional fields on the primary panel. A second sensitivity projected any intact JSON object to the three requested roles, discarding other keys. The rule uses only response syntax and requested field names, rejects duplicate keys, leaves missing/malformed outputs visible and uses the same recorded outputs. This is a development correction following output inspection. [Parser and checks](qualification_analysis.py) · [End-to-end aggregate](qualification_vlm_aggregate.json)

| Primary 30-ID configuration | Scan | Photo | Overall | Common gate coverage | Risk among accepted | Wrong-value fields |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Strict three-role schema | 29/80 | 23/80 | 52/160 | 18/60 | 5/18 | 12/160 |
| Known native V2 projection | 29/80 | 23/80 | 52/160 | 18/60 | 5/18 | 12/160 |
| Requested-role projection | 51/80 | 46/80 | 97/160 | 34/60 | 13/34 | 27/160 |

The strongest Vintern projection returned 97 correct fields, 27 wrong values and 36 malformed outputs. Its 13 accepted erroneous captures all had a wrong value. The all-correct rate was 14/30 scans and 10/30 photos. It had six scan-correct/photo-wrong documents and two in the reverse direction. Field regression was 13/51 scan-to-photo and 8/46 photo-to-scan. Three pairs agreed on a wrong value, and one returned two different wrong values. A cached auxiliary RapidOCR pass supplied exact standalone support for 96/97 correct values and 15/27 wrong values. This is separate OCR evidence with imperfect role attribution. The other 12 wrong values lack a matching standalone OCR token, an operational support indicator that does not establish hallucination or ground truth by itself. [GT-free evidence contract](EVIDENCE_INTERFACE.md)

The projection remained 19.375 percentage points below PP-OCRv6 overall. At a budget of 34 accepts out of 60, uniform review of surplus PP-OCRv6 accepts yields expected risk 8/51, versus 13/34 for Vintern at its observed coverage. The observed median Vintern inference time on the primary panel was 13.00 s, with peak allocated GPU memory about 2.09 GB and maximum sampled host working set about 2.04 GB. Inference is complete with zero attrition. Technical execution and the observed failure modes qualify the system for diagnostics. Its field accuracy and risk disqualify it as the competitive end-to-end comparator.

Against v6, the projected outputs recovered 19/32 v6 field errors and regressed 50/128 fields that v6 read correctly. On the exposed 20-ID panel the three variants scored 32/108, 32/108 and 64/108, respectively. The requested-role projection accepted 23/40 captures with 9/23 accepted risk and two same-wrong field pairs. Eight subjects on that panel overlapped Vintern's adapter training inventory. [Both panels and matched comparisons](qualification_vlm_aggregate.json)

## Candidate registry

| Candidate | Verified artifact and license | Result |
| --- | --- | --- |
| Vintern base | Pinned original MIT checkpoint, unadapted | Historical floor of 1/108 remains a diagnostic. [Historical pilot](RESULTS.md) |
| Vintern partial_42 | Same base with pinned task adapter | Actual strict and projected runs on both panels. Use the projected condition only as a post-hoc development diagnostic. |
| Qwen3-VL-4B-Instruct | Official Apache-2.0 revision, Q4_K_M language weights and matching visual projector | Bundled download was rejected by automatic approval review. No local model result. [Model card](https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct-GGUF) |
| PaddleOCR-VL-1.8 | Official Apache-2.0 BF16 GGUF checkpoint and visual projector | Standalone download was rejected by automatic approval review. No local model result. [Document-oriented model card](https://huggingface.co/PaddlePaddle/PaddleOCR-VL-1.8-GGUF) |

Multilingual document parsing evidence motivates eventual acquisition of a separately authorized document-specialized comparator. Equivalent field roles, a locked output adapter and the same development images remain necessary for qualification.

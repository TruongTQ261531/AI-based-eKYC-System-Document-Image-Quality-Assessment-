# EASE 2027 · Master execution

## G14 · Scientific Novelty Expansion, Prior-Art Audit & Prospective 3-Suite Validation · 16/12/2026

`ACCEPTED — MINIMUM TARGET / NOVELTY_8.20_CONSENSUS (SOLO_FLOOR_7.86) / ALL_GATES_A_TO_I_PASS / RESEARCH_SUBMISSION_HOLD`. Nhánh `research/novelty-expansion` (giữ nguyên toàn bộ G13 khóa `1,517→1,582/1,944`, `49/49` unit tests PASS). Đã thẩm định 102 công trình (`52` BibTeX, 0 DIRECT collision tồn đọng), thiết kế và thực nghiệm 3,144 trường giữ ngoài + 720 ảnh ghép cặp trên 3 bộ (`M519-TEST`, `M20-CONF` shared `1,492` & all `1,644`, và **`M519-PROSP` khóa trước tiền nghiệm**) × 5 bộ nhận dạng OCR thuộc 3 kiến trúc (`PP-OCRv4/v5/v6`, `EasyOCR`, `Tesseract v5.5`). Đóng góp chính: `NA-CODH` (định lý sụp đổ điểm cố định khung đồng nhất + cổng binary 1-truy-vấn, lặp tiền nghiệm 42/40 FPs, `+6.78/+6.70 pp`, $p_H=0.002$; $T=2$ vượt `Grid6-Ex` trên 5/5 engine; `Streaming Hybrid` vượt `Native Conf` 5/5 engine cả AUROC & AURC, $p_H \le 0.021$), `J-CODH` cho hàng đợi bất đồng 3 chiều `{C→E, E→C, E→E'}` (vượt `+21.1→+52.0 pp` trên nâng cấp cùng họ, $p_H \le 0.0028$), `Guarded UAHA` (`0.00%` vi phạm rủi ro $\alpha=0.05$ trên `PROSP`/`M20`, công bố minh bạch ngang bằng `native_conf` 30/30 CB và bộ lọc phẳng 0-truy-vấn 97.8%), và định luật biên hai chế độ trên `M20-CONF` (`75.0%–96.2%` lỗi dư không quang học + giải phẫu đủ 7 ca SE.10). 3 vòng phản biện đối kháng (9 lượt kiểm tra, 0 lỗi tồn đọng); bản thảo ACM EASE 2027 9 trang (7 nội dung + 2 tài liệu tham khảo, 0 lỗi citation/ref) đã biên dịch sạch (`main.pdf` SHA-256 `8df7b3b0...`). [Master Report](novelty_expansion/NOVELTY_EXPANSION_MASTER_REPORT.md) · [Scorecard](novelty_expansion/SCIENTIFIC_NOVELTY_SCORECARD.md) · [Gates](novelty_expansion/ACCEPTANCE_GATE_STATUS.md) · [Manuscript](paper/g14_novelty_20261215/main.tex) · [Aggregate SHA-256 `4f66d4c6...`](novelty_expansion/confirmatory_novelty_aggregate.json). Giữ `G09 RELEASE_PENDING` và `RESEARCH_SUBMISSION_HOLD` chờ chủ sở hữu phê duyệt nộp bài/công bố artifact ẩn danh.

## SE.10 · Kiểm tra sai khác số giấy tờ · 15/12/2026

`SE10_COMPLETE / SCOPED_CONTENT_CLAIM / CAUSE_UNKNOWN`. Cả 6 ảnh hồi quy ẩn trên 4 giấy tờ đều sai theo tiêu chí khớp chính xác. Trong đó 3 ảnh khác dãy số, 1 ảnh khác chuỗi chữ và số dù giữ nguyên dãy số, 2 ảnh chỉ khác hoa/thường. Chưa có căn cứ coi hai cách viết là tương đương. Ảnh sai riêng do chuyển ngưỡng cũng khác chuỗi chữ và số dù giữ nguyên dãy số. Cả 7 chỉ có token khớp dự đoán theo phép kiểm đã định. Hai lượt chạy khớp từng byte, 12/12 kiểm thử đạt. [Kết luận](g13/extension/se_testing/SE10_RESULTS.md) · [Số liệu](g13/extension/se_testing/se10_validation.json). Dừng tại đây. Giữ SE.09 HOLD, G09 RELEASE_PENDING và RESEARCH_SUBMISSION_HOLD.

## SE.10 + External Artifact · 15/12/2026

`CLOUD_SCOPE_AND_RUNNER_READY / LOCAL_CHECKPOINT_AUDIT_REQUIRED / AGGREGATE_V2_SE08R_CLI_VERIFIED / EXTERNAL_RELEASE_PENDING`. SE10 candidate kiểm đúng 6 hidden + 1 marginal, 720 matrices reconciliation, frozen adapter replay 14 lượt, phân biệt literal content/format và token support, không claim causal binding, không OCR. [Protocol](g13/extension/se_testing/SE10_SEMANTIC_VALIDITY_20261215.md) · [Runner](g13/extension/se_testing/se10_semantic_audit.py). Artifact v2 7 file, 20 fixed + 9 feasible matched tables, 11 infeasible, JS harness 2 lượt/8 mutation rejects; Node CLI v2 cloud thật 2 lượt khớp byte và Git blobs, không public release. [Readiness](g13/extension/minimal_artifact/EXTERNAL_ARTIFACT_USABILITY_20261215.md) · [Candidate](g13/extension/minimal_artifact/candidate_v2/README.md). Chỉ Codex chạy audit local và chốt claim; Node smoke đã xác minh phần mới, không cần lặp nếu không đổi package; giữ SE09 HOLD, G09 RELEASE_PENDING, RESEARCH_SUBMISSION_HOLD. Không paper hoặc nghiên cứu mới.

## SE.09.1 · Kiểm tra cục bộ · 14/12/2026

`HOLD_PREFLIGHT_ONLY`. EasyOCR 1.7.2 và CRAFT khớp nguồn. Thiếu cả hai trọng số Latin và cả hai cấu hình đều lỗi khi nạp `fi_char.txt`. Còn 367 ứng viên theo metadata, chưa xác minh được 324 cặp độc lập. Nếu loại cả ảnh đã cache thì Latvia chỉ đủ 2/36 ID, tối đa 290/324. Dừng trước smoke OCR và khóa giao thức. Không thay model, đổi ngôn ngữ hay phân bổ lại mẫu. [Quyết định](g13/extension/se_testing/SE091_DECISION.md) · [Biên nhận](g13/extension/se_testing/se091_receipt.json). G09 RELEASE_PENDING và RESEARCH_SUBMISSION_HOLD giữ nguyên.

## SE.09 · Independent replication feasibility · 14/12/2026

`FEASIBILITY_COMPLETE / CONDITIONAL_GO_ONE_LOCAL_PREFLIGHT / HOLD_INDEPENDENT_REPLICATION_EXECUTION`. Chọn EasyOCR Latin Gen1→Gen2 theo upstream v1.7.2, khác họ PP-OCR, cùng detector CRAFT; pinned official assets chưa tải/smoke. Project từng dùng EasyOCR English nên không claim family mới; cần fresh exposure inventory. 324 ID/648 captures dự kiến từ 9 type trong MIDV-2020, ceiling 418 toàn bộ còn ngoài roster G13 (không phải verified availability); 45 dev IDs cũ, 1476 reader executions dự kiến nếu được phép chạy. [Feasibility + preflight](g13/extension/se_testing/SE09_INDEPENDENT_REPLICATION_FEASIBILITY_20261214.md) · [Receipt](g13/extension/se_testing/se09_feasibility.json). Chỉ preflight local trước, không inference trên cohort mới, không paper, không G09 release. Sửa lỗi diễn giải SE08R 197→202 ID cũ, aggregate bất biến.

## SE.08-R · Kết quả thực nghiệm · 14/12/2026

`SE08R_LOCAL_COMPLETE / GO_SCOPED_EMPIRICAL_EVIDENCE / NO_GO_FURTHER_EXPANSION`. Đã xác minh 720 checkpoint ghép cặp. Node CLI khớp kết quả kỳ vọng và replay RQ1–RQ3 khớp SHA-256 chuẩn hóa LF. Chuyển ngưỡng nhận thêm 30 ảnh sai khi chỉ xét confidence, 16 với gate chung và 1 khi yêu cầu đủ trường. Cả ba giữ thêm 34 ảnh đúng. Gate chung kết hợp đủ trường vẫn nhận 6 ảnh bị sai số giấy tờ sau nâng cấp, thuộc 4 ID. Cả 6 qua ngưỡng mới. [Kết quả](g13/extension/se_testing/SE08R_RESULTS.md) · [Xác minh](g13/extension/se_testing/se08r_validation.json). G09 RELEASE_PENDING và RESEARCH_SUBMISSION_HOLD giữ nguyên.

## SE.08-R · Scientific quality strengthening · 14/12/2026

`CLOUD_BOUND_COMPLETE / LOCAL_EXACT_REPLAY_REQUIRED / MATERIAL_NOVELTY_RISK_REMAINS`. User ưu tiên chất lượng project, tạm dừng paper. Cận aggregate mới: 3–6/7 hidden common-gate regressions còn tồn tại dưới conditional complete presence; không replay/CI, khác RQ2. Confirmation đã exposed; không mở lại thuật toán. [Protocol + handoff](g13/extension/se_testing/SE08R_EMPIRICAL_ROBUSTNESS_20261214.md) · [Receipt](g13/extension/se_testing/se08r_hidden_presence_bounds.json) · [Local candidate](g13/extension/se_testing/se08r_cached_replay.py). Codex cần cache local cho exact stack, strong hidden, workload và original analysis replay/Node CLI. Không OCR, model, data mới, paper, human tasks hay release. G09 RELEASE_PENDING và RESEARCH_SUBMISSION_HOLD giữ nguyên.

## SE.07 · Final scientific integration / ACM author-review build · 14/12/2026

`AUTHOR_REVIEW_ACM_BUILD_COMPLETE / FINAL_REVIEW_REQUIRED / MATERIAL_NOVELTY_RISK_REMAINS / RESEARCH_SUBMISSION_HOLD`. G13 source riêng [main.tex](paper/g13_20261214/main.tex), tích hợp RQ1–RQ3 + SE.03–06, 6 tables/9 refs; actual ACM build 5 pages tổng, refs từ trang 5, 0 undefined refs/cites và overfull; source blobs khớp bản build. Không kéo dài bài cho đủ 10 trang. [SE.07](paper/g13_20261214/SE07_INTEGRATION_REVIEW_20261214.md) · [build receipt](paper/g13_20261214/build_receipt.json). Tiếp theo một lượt final peer review & EASE compliance (novelty/significance, references, CFP, Data Availability, anonymous release/author verification); không mở nghiên cứu mới. G09 RELEASE_PENDING và HOLD giữ nguyên.

## SE.06 · Minimal artifact readiness · 14/12/2026

`AGGREGATE_CANDIDATE_READY / FULL_REPLAY_NOT_VERIFIED / RELEASE_PENDING / RESEARCH_SUBMISSION_HOLD`. G13-only candidate gồm input aggregate rút gọn, verifier offline, expected results, README/Data Availability dự thảo; tái tính RQ1–RQ3, CI primary từ histogram/type counts, SE.03/05 bounds. Không bootstrap/rerank từ raw scores, không inference, không phát hành ZIP hay dữ liệu. Fresh harness: đúng 4 file allowlist, kết quả lặp lại giống nhau, 8/8 mutation bị từ chối, 0 pattern hits; [receipt nội bộ](g13/extension/minimal_artifact/internal_validation_receipt.json). Chưa chạy Node CLI thật. P1.5 giảm thiểu nhưng chưa đóng vì full replay và release/anonymity chưa xác minh. [SE.06](g13/extension/minimal_artifact/SE06_ARTIFACT_READINESS_20261214.md) · [Candidate](g13/extension/minimal_artifact/candidate/README.md). Tiếp theo một lượt tích hợp bài và ACM build; Codex nếu cần kiểm tra cache/pins local. G09 và HOLD giữ nguyên.

## SE.05 · EASE reviewer risk resolution · 13/12/2026

`COMPLETE_BOUNDED_SCIENTIFIC_REVIEW / GO_SCOPED_EMPIRICAL_PAPER_PREPARATION / MATERIAL_NOVELTY_RISK_REMAINS / RESEARCH_SUBMISSION_HOLD`. Đối chiếu SIGSOFT General/Benchmarking và claim ledger. Phân tích aggregate mới: confidence-only 30 lỗi marginal; nếu giao với common quality/schema gate, 11–22 lỗi và 33–34 correct marginal (cận xác định, không CI/replay); full presence upper 3. Không khẳng định vượt 2 pp với stack. Giữ 3 đóng góp thực nghiệm, giải quyết giới hạn claim, novelty/significance còn rủi ro; dừng mở rộng nghiên cứu không phục vụ RQ. [Báo cáo](g13/extension/se_testing/SE05_EASE_REVIEWER_RISK_RESOLUTION_20261213.md) · [Receipt](g13/extension/se_testing/se05_stacked_gate_bounds.json). Tiếp theo tối thiểu artifact readiness ẩn danh và một lượt tích hợp/build bài; Codex chỉ nếu phụ thuộc local. Không phát hành ZIP/G09, không sửa manuscript ở milestone này, không OCR/holdout/human task.

## SE.04 · Semantic regression selector feasibility · 13/12/2026

`COMPLETE_FEASIBILITY_AUDIT / NO_GO_NEW_SELECTOR_ON_CURRENT_EVIDENCE / GO_SCOPED_EMPIRICAL_CONTRIBUTION / RESEARCH_SUBMISSION_HOLD`. Tái đếm development 100 captures: 2 correct→missing, 0 correct→wrong-value, 0 capture correct→error; một wrong-value tồn tại cả hai reader. Weak gate: 6 decision flips bắt 2/2 newly harmful, random cùng ngân sách kỳ vọng 0,141/2; strong hidden endpoint 0 positives. Abstract enumeration 10.000 tổ hợp xác nhận semantic-diff + decision-change union là necessary-condition filter thông thường, không phải thuật toán mới hay real OCR benchmark. RiskBlend trực tiếp trùng hướng cross-version fusion. Dừng đầu tư selector nếu chưa có independent version pairs và semantic residual; không tự mở SE.05/Codex. [Báo cáo](g13/extension/se_testing/SE04_SEMANTIC_SELECTION_FEASIBILITY_20261213.md) · [Receipt](g13/extension/se_testing/se04_feasibility_audit.json). G13, holdout, G09 RELEASE_PENDING giữ nguyên; không manuscript/presentation.

## SE.03 · Decision-policy requalification · 13/12/2026

`GO_SCOPED_EMPIRICAL_CONTRIBUTION / HOLD_ALGORITHMIC_NOVELTY / RESEARCH_SUBMISSION_HOLD`. Đối chiếu Xu 11/12/2026 và hướng dẫn UiPath cho thấy threshold requalification/decision churn đã có prior art. Tái đếm ma trận khóa G13: 6/6 policy có newly harmful admission khi quyết định không đổi; combined gate 7/13 bị bỏ sót nếu chỉ chọn 45 decision flips (6/13 phát hiện với oracle giả định). Sampling tham chiếu 193/555 stable accepts có xác suất >=95% thấy ít nhất một trong 7 lỗi đã biết, không phải bảo đảm prospective. Chỉ là phân tích aggregate hậu nghiệm, không claim thuật toán. Tiếp theo chỉ thẩm định khả thi selector độc lập với ground truth dưới baseline mạnh và ngân sách oracle bằng nhau; dừng đầu tư nếu thiếu version pairs/residual. [Báo cáo](g13/extension/se_testing/SE03_DECISION_POLICY_REQUALIFICATION_20261213.md) · [Receipt](g13/extension/se_testing/se03_decision_audit.json). Không OCR, holdout, manuscript, production; G09 RELEASE_PENDING giữ nguyên.

## SE testing · External historical fault evidence · 13/12/2026

`GO_BOUNDED_EMPIRICAL_SE / HOLD_ALGORITHMIC_NOVELTY / NO_GO_GENERIC_CONTRACT_METHOD`. Đã xác minh Docling PR #5031 trước/sau và chạy 8 cấu hình source-slice bằng Pillow: PNG hợp lệ 8/8, DPI thiếu 4/4 trước bản vá, đúng 4/4 sau; local contract bắt đủ, relational không tăng detection. Không chạy OCR hay toàn hệ thống Docling. #3030 chỉ báo cáo; #3839 có test xfail upstream, chưa xác nhận fixed pair. AIFaultBench index 771 IDs, 653 reproducible flags, 83 vừa reproducible vừa has_fix; chưa đủ subset OCR trực tiếp. Không phát triển thuật toán chung; tiếp theo đối chiếu research gap về requalification của decision policy khi AI component thay đổi, tận dụng G13 đã khóa. [Kết quả](g13/extension/se_testing/SE_HISTORICAL_FAULT_GATE_20261213.md). Không manuscript, holdout, production edits; G09 RELEASE_PENDING / RESEARCH_SUBMISSION_HOLD giữ nguyên.

## SE testing · Composition baseline · 13/12/2026

`GO_ORDINARY_CONTRACT_BASELINE / HOLD_NEW_CHANGE_AWARE_METHOD / NO_GO_GENERIC_NOVELTY_CLAIM`. Đã chạy thực tế 24 checkpoint fixtures: 3/19 lỗi được phát hiện bởi envelope/hash, 10/19 thêm local checks, 19/19 thêm relational checks thông thường, 0/5 false alarms. Chạy 96 combinations trên mã runner thật với upstream stubs (51 output signatures, 96 mock calls, 0 OCR), tất cả quyết định như kỳ vọng. Không phải 19 lỗi tự nhiên hoặc chứng minh novelty. Audit bảy file production/test chỉ thấy một commit baseline; SmartGear/Keeper trực tiếp liên quan, full reproduction cần cloud credentials/dependencies chưa đáp ứng. Dừng phát triển thuật toán chung chung trên fixture này, chỉ mở nếu có corpus lỗi/phiên bản thực thi và residual phân biệt prior art. [Kết quả](g13/extension/se_testing/SE_COMPOSITION_RESULTS_20261213.md) · [Aggregate](g13/extension/se_testing/se_composition_summary.json). Không mở holdout, không sửa production hoặc G13, không manuscript/presentation. G09 RELEASE_PENDING / RESEARCH_SUBMISSION_HOLD giữ nguyên.

## G13 · Identifier contract · 13/12/2026

`HOLD_RU_ID_V1 / NO_GO_LOCAL_RECOVERY`. Đã kiểm tra B0–B3 trên 100 ảnh đã phơi lộ. Cả 10 tham chiếu Nga đều có bốn dấu cách ở mỗi ranh giới nhóm số, ngoài ba dạng cho phép. Không tính accuracy chuẩn hóa trên toàn bộ tập. Kết quả nguyên văn giữ 237/268 trường đúng, 82 lượt nhận đúng và 1 lượt nhận sai. Không phát sinh số giấy tờ hay ảnh hoàn chỉnh mới. 90 ảnh ngoài phạm vi giữ nguyên. [Kết quả](g13/extension/independent_ocr/IDENTIFIER_CONTRACT_RESULTS.md) · [Aggregate](g13/extension/independent_ocr/identifier_contract_aggregate.json).

## G13 · Identifier contract compatibility · 13/12/2026

`KEEP_NO_GO_TESTED_OCR_FALLBACK / GO_BOUNDED_CONTRACT_REPAIR / NOVELTY_UNESTABLISHED`. Xác minh 28f2f8d: 0/15 exact number recovery; không lặp OCR sweep. Audit mã nguồn phát hiện combined-domain adapter loại khoảng trắng, schema cấm khoảng trắng nội bộ, scorer giữ nguyên khoảng trắng reference; do đó 10/10 số Russian có reference chứa khoảng trắng không thể vừa exact-correct vừa qua gate cũ. Kiểm thử mô hình audit 512 cách đặt dấu cách, 511 xung đột, 3 dạng canonical được chấp nhận; không phải kết quả OCR mới. Full-frame union 2 exact Albanian + 2 relaxed Russian; crop đặc quyền 3 + 6, không phải runtime recovery. Tiếp theo chỉ sửa contract có phạm vi loại giấy tờ trên cache development, giữ endpoint gốc, báo riêng literal/canonical và đánh giá cùng endpoint. Không mở thêm OCR, holdout, dữ liệu, khảo sát hoặc viết paper/presentation. [Audit](g13/extension/independent_ocr/IDENTIFIER_CONTRACT_AUDIT_20261213.md) · [Reproduce](g13/extension/independent_ocr/identifier_contract_audit.cjs). G13 confirmatory, G09 RELEASE_PENDING và RESEARCH_SUBMISSION_HOLD giữ nguyên.

## G13 · Independent OCR · 13/12/2026 · Hoàn tất

`NO_GO_TESTED_OCR_FALLBACK`. Đã gỡ blocker tài nguyên, chạy 260 lượt toàn ảnh (2 timeout) và 25 lượt crop oracle trên development. Không phục hồi đúng số nào trong 15 ảnh thuộc 10 ID. Đối chứng giữ 237/268 trường đúng, nhận 82 ảnh đúng và 1 ảnh sai. Một số cấu hình nhận thêm 1–2 ảnh sai. [Kết quả](g13/extension/independent_ocr/RECOVERY_RESULTS.md) · [Aggregate](g13/extension/independent_ocr/recovery_aggregate.json). Giữ G09 RELEASE_PENDING và RESEARCH_SUBMISSION_HOLD.

## G13 · Independent OCR · Kiểm tra kết quả local · 13/12/2026

`BLOCKED_LOCAL_OCR_ASSETS / PENDING`. Đã đạt 12/12 kiểm tra hình học. Không tìm thấy Tesseract CLI, eng.traineddata và rus.traineddata trên máy. Chưa chạy OCR trên ảnh G13. Chưa đo khả năng phục hồi 15 số giấy tờ còn thiếu. [Kết quả](g13/extension/independent_ocr/LOCAL_RESULTS.md)

## G13 · Independent OCR & document-number recovery · 13/12/2026

Theo yêu cầu owner: **DỪNG manuscript, presentation, ACM build và chuẩn bị nộp bài**; giữ tài liệu cũ, không giao tác vụ WP-D.2. Ưu tiên cải thiện kết quả thực nghiệm, năng lực hệ thống, novelty/gap có chứng cứ và external validity. Đã xác minh Tesseract có sẵn trong cloud, chạy 24 OCR calls trên 8 bảng chữ tổng hợp phi giấy tờ; 12 kiểm tra hình học đạt, 3/8→6/8 hỗ trợ hai literal khi dùng lựa chọn góc theo confidence (không phải accuracy G13). Hướng mới là kiểm tra 15 omission document number, tách nhận dạng/segmentation/orientation khỏi role binding bằng reader độc lập và đối chứng thông thường. Cần Codex vì ảnh development chỉ có local; chỉ dùng Tesseract đã có sẵn, không tải model hoặc dữ liệu mới, không mở holdout. [Protocol và kết quả preflight](g13/extension/independent_ocr/INDEPENDENT_OCR_RECOVERY_PROTOCOL.md) · [Code](g13/extension/independent_ocr/tesseract_preflight.py). Algorithmic novelty chưa xác lập; không tái mở hướng đã NO-GO. G09 RELEASE_PENDING và RESEARCH_SUBMISSION_HOLD giữ nguyên.

## G13 WP-D · WP-C.2 integration / current method closure · 13/12/2026

`NO_GO_FURTHER_METHOD_INVESTMENT_ON_THIS_SIGNAL / RESEARCH_SUBMISSION_HOLD`. Xác minh ba1765d; đối chiếu aggregate cùng 7 loại giấy tờ / 70 captures: PP-OCRv6 + completeness 52 đúng/1 lỗi, +extrema 62/1, dual-reader B5 21/0. Đây là tổng mô tả, không phải kiểm chứng độc lập hoặc so sánh matched-workload đã đo. Không mở thêm phương pháp trên tín hiệu hiện tại. Đã tích hợp WP-C.2 vào manuscript và C8 claim ledger, kiểm metadata tài liệu gần nhất. Tiếp theo: ACM author-review build, kiểm tra trang/citation và red-team release-safe; không chạy OCR hay mở cache holdout. `G09 RELEASE_PENDING` giữ nguyên. [Integration](g13/extension/WP_C2_INTEGRATION_AND_METHOD_DECISION_20261213.md) · [Manuscript](g13/extension/G13_RESEARCH_MANUSCRIPT_AUTHOR_DRAFT_20261213.md) · [Claim ledger](g13/extension/WP_D_CLAIM_EVIDENCE_AND_RELEASE_CHECK_20261213.md).

## G13 WP-C.2 · 13/12/2026

`NO_GO_FURTHER_METHOD_INVESTMENT_ON_THIS_SIGNAL`. WP-C.2 hoàn tất trên hai panel development đã phơi lộ. Đã tái tạo đầy đủ aggregate Vintern và xác minh biên nhận mới giống từng byte. Trên 7 loại giấy tờ dev30, B0/B1 nhận 20 ảnh đúng và 11 ảnh sai. B3 còn 4 ảnh sai trên 3 ID. B4/B5 nhận 13/42 ảnh, không còn ID lỗi và loại 7 ảnh đúng so với B0. Trên pilot20, B5 nhận 8/28 ảnh, không có lỗi quan sát được. Vintern chỉ dùng để chẩn đoán. [Kết quả WP-C.2](g13/extension/cross_architecture/WP_C2_RESULTS.md) · [Biên nhận](g13/extension/cross_architecture/cross_architecture_dev_receipt.json). Giữ nguyên `G09 RELEASE_PENDING / RESEARCH_SUBMISSION_HOLD`.

## G13 WP-C.1 / WP-D · 13/12/2026

`NO_GO_COMPETITIVE_INDEPENDENT_CONFIRMATION_NOW / GO_BOUNDED_CACHED_ARCHITECTURE_DIAGNOSTIC / HOLD_NEW_METHOD_CLAIM`. Đã rà tài nguyên hiện hữu, ứng viên MIDV-SH chỉ ở mức catalog (chưa xác minh nguồn gốc), không tải model/data. Tái đếm VLM dev30: 15/27 wrong values có auxiliary literal support; 13 ảnh lỗi được nhận, ít nhất một có mọi wrong field được hỗ trợ, nhưng chưa biết residual sau full contract và literal/role checks. Vintern vẫn không đạt comparator cạnh tranh, không native confidence. WP-C.2 chỉ chạy diagnostic cache cũ B0–B5, không claim xác nhận ngoài. WP-D đã có bản thảo G13 author-review và claim ledger, xác minh CFP chính thức; chưa ACM build, chưa release hoặc nộp. `G09 RELEASE_PENDING / RESEARCH_SUBMISSION_HOLD` giữ nguyên. [WP-C.1](g13/extension/WP_C1_INDEPENDENT_FEASIBILITY_20261213.md) · [Manuscript](g13/extension/G13_RESEARCH_MANUSCRIPT_AUTHOR_DRAFT_20261213.md) · [Claim ledger](g13/extension/WP_D_CLAIM_EVIDENCE_AND_RELEASE_CHECK_20261213.md).

## G13 WP-A · Strong baseline & robustness · 13/12/2026

`WP_A_AGGREGATE_COMPLETE / NO_GO_NEW_ALGORITHM_ON_CURRENT_SIGNAL`. Trên 100 captures development, phép ghép logic giữa các aggregate khóa cho thấy completeness hoặc completeness+extrema làm hiệu ứng chuyển ngưỡng cũ từ 6/5 pp xuống đúng 1 pp ở hai split (cùng một capture Finnish ID có giá trị sai). Với 83 captures qua gate sau extrema (82 đúng, 1 lỗi), ngân sách nhận 80 có cận 0–1 lỗi; 90 không khả thi nếu giữ gate. Các khoảng coverage sau repair+confidence là cận từ margins, không phải replay mới. Không mở holdout, không đổi G13 confirmatory. Tiếp theo: thẩm định khả thi một đánh giá độc lập đủ quyền và đủ mạnh, đồng thời cập nhật claim ledger/manuscript; không tự mở thuật toán mới. `G09 RELEASE_PENDING / RESEARCH_SUBMISSION_HOLD` giữ nguyên. [Kết quả WP-A](g13/extension/WP_A_ROBUSTNESS_RESULTS_20261213.md) · [Audit tái lập](g13/extension/wp_a_robustness_audit.cjs).

## G13 Extension · Đối chứng gán vai trò ngày · 11/12/2026

`NO_GO_METHOD_CONVENTIONAL_SUFFICIENT`. Trên cache 50 ID, quy tắc ngày sớm nhất và muộn nhất điền đúng 22 trường ngày mục tiêu, khôi phục đủ 10 ảnh trên 6 ID và phát sinh 0 lượt nhận ảnh lỗi. Độ phủ tăng từ 73/100 lên 83/100. Đối chứng nhãn và hình học không điền được giá trị nào. [Kết quả đối chứng](g13/extension/role_assignment/ROLE_ASSIGNMENT_RESULTS.md)

## G13 Extension · Kiểm tra bỏ sót trường trên cache · 11/12/2026

Khớp replay trên 50 ID, 100 ảnh và 268 trường đủ điều kiện mỗi reader. PP-OCRv6 bỏ sót 52 trường. Tập typed có giá trị đúng cho 36, trong đó 26 còn nhiều ứng viên. Overlay completeness giảm ảnh lỗi được nhận từ 13 xuống 1 ở mỗi reader và giữ toàn bộ lượt nhận đúng. Hai receipt local đã lưu. [Kết quả kiểm chứng](g13/extension/LOCAL_VALIDATION_RESULTS.md)

## Work Package 2 · Confirmatory gate requalification · 11/12/2026

Khóa cohort, ngưỡng và code tại `740859c` trước suy luận. Đóng đủ 720 checkpoint cặp, 1.944 quan sát trường trên mỗi reader, bảo toàn cùng ảnh chỉnh hình. Hai lượt chấm cho JSON tổng hợp giống hệt. Endpoint chính là +4,17 điểm phần trăm, với khoảng 95% từ 2,89 đến 5,45 trên cùng đầu ra PP-OCRv6. Đã bàn giao để rà soát độc lập. [Kết quả xác nhận](g13/CONFIRMATORY_RESULTS_20261211.md)

## EASE · Work Package 1B — scientific scope & prospective protocol · 11/12/2026

`CONDITIONAL_GO_CONFIRMATORY_PREPARATION` / `RESEARCH_SUBMISSION_HOLD`. Đối chiếu prior art xác định đóng góp là empirical extension về gate requalification, không claim thuật toán mới. Recount trên cùng target output: chuyển ngưỡng source quantile-80 thay vì chọn riêng target tạo thêm 14/11 admissions, trong đó 6/5 có lỗi (hai cách chia development). Khóa thiết kế endpoint excess admitted-error prevalence trên cùng target output, margin nghiên cứu 2 pp, kế hoạch 360 physical IDs (36/type) dựa trên precision cấp cụm, chỉ chạy sau khi xác minh quyền, acquisition, roster, ngưỡng và hashes. Không tải model mới, không huấn luyện, không khảo sát, không mở lại EAC-MT. Gói 2: Codex preflight và một confirmatory run theo protocol nếu tất cả kiểm tra đạt; dừng nếu acquisition/lineage/rights blocker. Chưa có kết quả confirmatory, chưa thay manuscript. [Scientific decision and protocol](g13/EASE_GATE_CONFIRMATORY_PROTOCOL_20261211.md).

## Work Package 1 · Gate requalification · 11/12/2026

Đã tái lập 50 ID, 100 ảnh và 268 quan sát trường trên mỗi reader. Độ chính xác tăng từ 209/268 lên 215/268. Cổng quality và schema vẫn cho qua 13 ảnh có lỗi, gồm 2 ca mới và 2 ca được giải quyết. Đã lưu so sánh ngưỡng confidence và kiểm kê tài nguyên. [Bàn giao thực nghiệm](g13/GATE_TRANSFER_RESULTS_20261211.md)

## G13.12 · EAC-MT empirical validation · 10/12/2026

Hoàn tất graph GT-free và đánh giá 50 ID đã phơi nhiễm trên hai reader modular. So khớp 200 checkpoint, 200 bất biến hoán vị token và 100 kiểm tra đổi chiều cặp. Không phát sinh lượt OCR. Ở ngân sách 15/50, EAC-MT không tăng recall so với B9 ở cả hai cách chia cụm. Đối chứng chọn trong fold chính bắt nhiều hơn một cặp lỗi trên mỗi reader. Tương tác dương bằng 0, và ablation theo mô hình, nhãn vai trò và loại vùng MRZ không hỗ trợ kết luận ưu thế. `NO_GO_METHOD_INCREMENT` và `G14_HOLD`. [Quy trình](g13/EAC_MT_PROTOCOL.md) · [Kết quả](g13/EAC_MT_RESULTS.md)

## G13.12 · EAC-MT design & prototype · 10/12/2026

Cloud design checkpoint `DESIGN_AND_SYNTHETIC_CORE_READY`: prior-art overlap (ExtractConf, ConfBench, FiReIQ, grounding, graph KIE, NIST) đã được ghi nhận; ứng viên đóng góp là incremental role-competitive pair interactions so với matched-budget strong fusion và role-aware controls. Prototype Python core commit 16d308e, synthetic self-test PASS và Git blob đã đối chiếu với file đã chạy. Chưa có graph integration trên raw cache, chưa train/evaluate risk ranking, chưa có kết quả vượt baseline. `GO_G13_12_PROTOTYPE_INTEGRATION`, `NOVELTY_UNESTABLISHED`, `SUPERIORITY_NOT_TESTED`, `G14_HOLD`. [Specification](g13/G13_12_EAC_MT_DESIGN.md) · [Core](g13/eac_mt_core.py).

## G13.11-E–G · Strong baseline qualification · 10/12/2026

Hoàn tất hai panel phát triển với 100 ảnh scan/photo. PP-OCRv6 chạy đủ 100 ảnh, đạt 128/160 trên panel chính và coverage 51/60 với 8/51 ảnh được nhận có lỗi. RapidOCR đạt 124/160 và coverage 48/60 với 9/48 ảnh được nhận có lỗi. Vintern chạy đủ 100 ảnh, đạt 52/160 ở parser nghiêm ngặt và 97/160 ở phép chiếu trường hậu kiểm. Phép chiếu có 27 trường sai giá trị và ba cặp cùng sai trên panel chính. Fallback Cyrillic thêm 15 lượt OCR và khôi phục 0 trường. `GO_G13_12_NARROWED_SCOPE`, với hai cấu hình modular đủ điều kiện nghiên cứu phát triển và end-to-end chỉ đủ điều kiện chẩn đoán. [E](g13/MODULAR_QUALIFICATION.md) · [F](g13/END_TO_END_QUALIFICATION.md) · [G](g13/SCIENTIFIC_READINESS.md)

## G13.11 · Independent audit, statistical correction, lineage & MRZ ablation · 08/12/2026

Hoàn tất đúng phạm vi G13.11-A/B/C/D (không tải model hay chạy inference mới) và dừng bàn giao cho rà soát khoa học độc lập. G13.11-A xác minh khớp hash/parity toàn bộ `100` ảnh và `160` checkpoint, `100/100` bất biến hoán vị token, đa dạng 5 điều kiện chụp trên panel `30` ID và quy toàn bộ `3/3` `wrong_value` về nhánh fallback `fin_id` `id_number`. G13.11-B hiệu chỉnh phân cụm theo ID (`DEFF = 1,47–1,76`, `N_eff = 34,1–40,8`), McNemar cấp ID `p = 0,0625`, Cochran cluster CI `[-13,33; -1,67] pp`, `AURC = 0,187` (`p_beats_random = 1,000`) và Bayesian assurance `96,3%` ở `N = 384`. G13.11-C quét `314` tệp và `1.000` template xác nhận `192` đã phơi nhiễm / `30` dev (`0` chồng lấn) / `778` chưa chạm, duy nhất `1` lỗi nhãn tác giả (`lva_passport` thiếu `number`). G13.11-D tách độc lập MRZ: `viz_only` đạt `73,1%` dev (`75,0%` cache) và `viz_mrz_cross_check` nâng `combined` dev từ `8/60 (13,3%)` lên `14/60 (23,3%)` (`0/14` lỗi). Giữ nguyên chưa tích hợp manuscript. [Báo cáo G13.11](g13/G13_11_AUDIT_AND_ABLATIONS.md) · [Checkpoint](g13/HANDOFF.md)

## G13.10 · Scientific signal recovery & independent dev pilot · 07/12/2026

Đã hoàn tất G13.10-B/C/D/E/F mà không sửa parser gốc hay bằng chứng G11/G12. Trên cache 20 ID (`modular_2079243aed8e`), `field_adapter.py` đạt `85/108 (78,7%)` (`date_compat` đơn lẻ `0/108`, `role_binding` `33/108`, `combined_strict` `53/108`). Sau khi khóa hash giao thức G13.10-D, đã thu thập có biên và chạy OCR+oracle thật trên `30` ID độc lập (`60` ảnh, `0` trùng lặp trong `192` ID đã phơi nhiễm; `778` ID còn nguyên, `1` mẫu `lva_passport` thiếu nhãn `number` từ tác giả nên còn `80` cặp/`160` trường). Kết quả độc lập: `original` `1/160 (0,6%)`, `combined_strict` `82/160 (51,2%)`, `combined_domain` `124/160 (77,5%)` (`81,2%` scan, `73,8%` photo, `-7,50 pp` CI `[-12,50; -3,70]`, `6/65 = 9,2%` hồi quy scan→photo, `5/30` ID chỉ lỗi trên photo). Các cổng đơn để lọt lỗi (`quality` `20/59 = 33,9%`, `confidence` `2/19 = 10,5%`, `schema` `1/40 = 2,5%`), `combined` đạt `8/60 (13,3%)` (`0/8` lỗi), `two-capture agreement` `2/30 (6,7%)` và `same_wrong = 0/80`. Oracle GT-quad đạt `121/160 (75,6%)` với `+2` sửa / `-5` hồi quy và `1` ca harmful `combined` mới (`1/12`). `C1/C4/C5` đạt `SUPPORTED_BY_DEVELOPMENT`, `C2` `PARTIALLY_SUPPORTED`, `C3` `UNSUPPORTED` (core-only fallback). Quyết định: `CONDITIONAL_GO` (`GO_CORE_ONLY` path cho `N >= 384`, giữ ngoài manuscript cho tới khi chốt `C3` và giới hạn tính mới). [Kết quả G13.10](g13/G13_10_RESULTS.md) · [Ma trận đóng góp](g13/CONTRIBUTIONS.md) · [Tái lập](g13/HANDOFF.md)

## G13 · Cross-capture development feasibility · 07/12/2026

Đã xác minh và chạy 20 giấy tờ mẫu MIDV-2020 ghép scan–photo. Độ chính xác modular 0/54 trên mỗi phương thức và combined coverage 0/40. 98/108 trường có literal đúng trong token OCR, nhưng đầu ra gán trường nằm ở sàn. Vintern chạy đủ 40 ảnh và có một cặp trường discordant. GT quad khôi phục 0/108 lỗi, kể cả kiểm độ nhạy theo hướng góc gốc. `NO_GO_INSUFFICIENT_SIGNAL` cho confirmatory run của các cấu hình đã thử. [Kết quả và quyết định](g13/RESULTS.md) · [Tái lập](g13/HANDOFF.md)

## G11 · PDF author-review v01 và kiểm kê tái lập · 07/12/2026

Build local từ nguồn nguyên byte tại `9c303e9`. Đã render và xem 10/10 trang, gồm 9 trang nội dung và một trang chỉ references. Giải quyết 27/27 citations. Thông tin tác giả và metadata ẩn danh. Markdown và TeX lệch receipt GitHub cũ nhưng khớp receipt related-work local sau đó. Receipt mới gắn đúng revision. Kiểm kê synthetic-only và hash đã hoàn tất. `NOVELTY_NOT_ESTABLISHED`, `RESEARCH_SUBMISSION_HOLD` và `G09 RELEASE_PENDING` giữ nguyên. [Xác minh PDF](paper/g11_author_review_20261207/VERIFICATION_VI.md) · [Kiểm kê tái lập](paper/g11_author_review_20261207/REPRODUCIBILITY_INVENTORY_VI.md)

## G12-R4.5 · Đóng pilot cơ chế Docling · 07/12/2026

Đã ghép 12 output với archive, khớp 216/216 cờ EM và tái lập affine đến 0,00499 px. Pilot đã khóa, thực thi và cho kết quả byte-identical khi chạy lại. Hai parser đều thiếu số giấy tờ ở cả sáu cặp dù literal có trong OCR. Một role ngày sinh của cùng bằng lái nhạy với phép xoay hộp clean khi dùng parser theo dòng ở hai reader, nhưng chuẩn hóa skew không khôi phục. Không có KIE độc lập hay tái lập thuận nghịch ở endpoint chính. Đóng nhánh Docling. `NOVELTY_NOT_ESTABLISHED` và `RESEARCH_SUBMISSION_HOLD` giữ nguyên. [Kết quả và giới hạn](g12_r4/DOCLING_PILOT_RESULTS_20261207.md)

## G12-R4 · Kết quả thực nghiệm khả thi có mục tiêu · 07/12/2026

DocXPand trả đúng 96 MiB đầu release và chưa tới ảnh tài liệu. Runtime OCR/KIE import thành công, bốn asset khớp hash. Nhánh xác nhận dừng ở `BLOCKED_BY_EVIDENCE`, 0 reader call và 0 lượt fit. Thiết kế benchmark giữ cố định 3.446 ảnh test. Đối chứng cùng cỡ 16.261 train và 1.130 validation khớp scene cho 58 ca overlap. Nới scene khôi phục 1.892 ca, đổi số dòng ở 1.506 scene train. Hiệu ứng model chưa đo. `NOVELTY_NOT_ESTABLISHED` và `RESEARCH_SUBMISSION_HOLD` tiếp tục áp dụng. [Báo cáo và biên nhận](g12_r4/TARGETED_RESOLUTION_20261207.md)

## G12-R4 · Bằng chứng độc lập và tính mới · 07/12/2026

Đợt tiếp tục xác minh split DocXPand tách mẫu còn 1.214 dòng, đủ 15 lớp và 790 mặt đủ ba trường, nhưng 600/790 là passport. Phương án giữ test và purge cả train/validation bảo toàn 15 lớp với phân tách mẫu và scene. Báo cáo OCR của pipeline ngoài có 88 cải thiện và 0 hồi quy trong 266 trường trên tuning suite, thiếu token/hộp. IDSpace EST preview có 0 join scan–template trên 10 ca dương. R4.4 còn thiếu dữ liệu xác nhận. [Nghiệm thu đợt tiếp tục](g12_r4/CONTINUATION_20261207.md)

Đã kiểm đủ 24.994 nhãn DocXPand v1.0.0. Split tách được 5.027 scene nhưng 4.157 cặp front/back cùng UUID nằm khác tập. Thành phần document–scene lớn nhất có 20.680 dòng, nên không thể giữ mọi dòng và ba cỡ split gốc mà đồng thời tách cả scene lẫn document. Kết quả thực nghiệm trên release được hỗ trợ, hiệu ứng lên điểm mô hình chưa đo. Native docTR và OCR-D đã giải quyết chuyển hệ tọa độ, nên remap không còn là claim mới. Chưa đủ cổng xác nhận OCR→KIE. `NOVELTY_NOT_ESTABLISHED` và `RESEARCH_SUBMISSION_HOLD`. [Quyết định và phản biện](g12_r4/SCIENTIFIC_DECISION.md)

## G12-R3 · Kiểm chứng hồi quy xuyên tầng · 07/12/2026

Tái lập parser trên 440 ảnh mẫu/110 ID từ cache với 0 lượt OCR mới. Đổi riêng tọa độ khôi phục 17/17 lỗi trên mẫu hai cột. Trên test có 16 lỗi khi đổi đồng thời completion và parser, gồm 2 trường trọng yếu, dù từng thay đổi đơn giữ kết quả đúng. Cách ưu tiên xuyên tầng hòa đối chứng ghép cặp trong cả 20 phép so sánh ở ngân sách 20%. Kết quả cơ chế có giá trị trong phạm vi mẫu đã xem. Tính mới cấp phương pháp và đánh giá xác nhận vẫn chờ bằng chứng độc lập. [Kết quả và biên nhận](g12_r3/VALIDATION_VI.md)

## G12-R2 · Kiểm khả năng đảo kết luận bằng dữ liệu ngoài · 07/12/2026

`NOT_READY_BLOCKED` cho đánh giá xác nhận eKYC. R2 tìm được một lỗi reference có thể đối chiếu đến biểu đồ gốc và giải thích vì sao phân nhóm MMLongBench-Doc đếm chồng 7 câu. Cả sáu cặp trong bốn hệ thống giữ dấu trên archive 1.082 hàng và trên bản Hugging Face 1.091 hàng dưới các sửa đổi membership đã nêu. Baseline chấm lại và cận cho outcome thiếu giải thích kết quả. Phát hiện thực nghiệm giới hạn theo release được xác minh; tính mới cấp phương pháp chưa đạt. Duy trì `GO_PREPARATORY_ONLY`, `NO_GO_SUPERIORITY`, `RESEARCH_SUBMISSION_HOLD` và P5B `INFEASIBLE`. [Kết quả và đối thủ gần nhất](g12_r2/FINDINGS_VI.md) · [Biên nhận](g12_r2/receipt.json)

## G12-R1 · Exact paired bounds và khả năng áp dụng · 06/12/2026

`CONTINUE_RESEARCH_WITH_CHECKPOINT`. Pin baseline `98ce57e`. Exactness của mô hình hữu hạn đã kiểm trên 310 instance, 1.290 truy vấn ghép và 2.580 báo cáo được kiểm SMT. G11 dev replay xác nhận cận ghép hẹp hơn marginal subtraction trong bốn so sánh, trong đó hai endpoint trên eligible frame cùng bằng zero. A/B có reduction về FAQ và fractional optimization. C còn là hướng chẩn đoán với bằng chứng synthetic. D có tiền lệ thực nghiệm mạnh về scorer reranking. Chưa có paired source frame đủ quyền và truth độc lập cho G12 confirmatory. Giữ G11, frozen D4, `GO_PREPARATORY_ONLY`, `NO_GO_SUPERIORITY`, `RESEARCH_SUBMISSION_HOLD` và P5B `INFEASIBLE`. [Checkpoint](g12_raven/README.md) · [Gate](g12_raven/DATA_AND_GATE.md)

## G11 · Benchmark kiểm soát và bản thảo Paper B · 06/12/2026

`EXECUTED_FULL` cho endpoint tổng hợp đã khóa. 192 profile, 7.680 hàng, 5.760 cặp và 1.920 thiếu đầu ra. D4 và typed MRZ độc lập khớp 5.760/5.760 verdict. LMDX trùng tỷ lệ tổng nhưng khác 1.152 verdict. Không có contrast định trước nào xác lập superiority. Kiểm đếm độc lập PASS và 226 test liên quan đạt. Bản G11 ẩn danh 10 trang và 27 tài liệu tham khảo. `RESEARCH_SUBMISSION_HOLD`, `NO_GO_SUPERIORITY`, P5B `INFEASIBLE`, G09 `RELEASE_PENDING` vẫn áp dụng. U1–U3 còn giới hạn về ý nghĩa tăng thêm, hiệu quả tự nhiên và giá trị ngoại suy. [G11 results và gates](experiments/g11_20261206/RESULTS.md) · [Bản thảo](paper/B_MANUSCRIPT_G11_20261206.md)

## Final Delta Verification & Revised Manuscript Build · 05/12/2026

**PASS** phạm vi delta và bản dựng ẩn danh cho tác giả. Nguồn bb87e88 khớp blob 566becc, checkpoint origin/main 7f7480b. Đã kiểm 9 trang và 22 references. PDF local có SHA-256 `0ca5620db41ba661e27aa08a63bb1136e136ab5224576f44ae99fee66da9e458`, bản 8 trang trước còn khớp hash. P5B INFEASIBLE, GO_PREPARATORY_ONLY, NO_GO_SUPERIORITY, G09 RELEASE_PENDING và RESEARCH_SUBMISSION_HOLD tiếp tục áp dụng. Vẫn chưa có căn cứ cho novelty, natural efficacy hoặc external model validity. [Delta verification và receipt](paper/EASE_2027_FINAL_DELTA_VERIFICATION_20261205.md)

## Final Reviewer Issue Resolution · 05/12/2026

Đã xử lý nội dung P0.1–P0.2 và C1–C7 từ báo cáo reviewer 2949377 trong [manuscript](paper/B_MANUSCRIPT_SCIENTIFIC_FINALIZATION_20261204.md) tại bb87e88, [issue map và handoff](paper/EASE_2027_REVIEWER_ISSUE_RESOLUTION_20261205.md) tại ed99e1d. Bổ sung joint cell law, clustering, seed, runtime, issuance, decision rule và provenance; Data Availability sau Conclusion; giữ title, abstract, RQ1–RQ3, bốn bảng định lượng, 22 nguồn, dataset, comparator, kết quả khóa. Không chạy lại thí nghiệm hoặc mở rộng scope. AI Usage & Provenance và G05.6 giữ đã chốt. Bản PDF 8 trang trước là phiên bản cũ, chưa kiểm PDF mới. Việc tiếp theo duy nhất về kỹ thuật: Codex kiểm delta và build một bản versioned, chỉ sửa lỗi cụ thể nếu cần; tác giả đọc bản cuối và quyết định nộp. Weak Reject 13/25 là đánh giá lịch sử của PDF cũ, không tự nâng điểm. U1–U3 chưa giải quyết trong phạm vi. REVIEWER_REPORTING_REVISION_COMPLETE / DELTA_BUILD_PENDING / RESEARCH_SUBMISSION_HOLD / NOVELTY_NOT_ESTABLISHED / NOT_SUBMISSION_READY; các trạng thái blocked/deferred và quyết định khác giữ nguyên. Các mục phía dưới là lịch sử.

## G10 · Bản đọc cuối của tác giả · 05/12/2026

Đã đối chiếu RQ1–RQ3 và build bản ẩn danh tám trang từ nguồn tích hợp. Tác giả đọc PDF và quyết định về đóng góp, track và việc nộp. RESEARCH_SUBMISSION_HOLD. [Ma trận, checklist và receipt](paper/g10_final_20261205/REVIEW.md)

## Scientific Gap Closure & EASE 2027 Readiness · 05/12/2026

Kế hoạch hiện hành chỉ phục vụ Research Paper B, giữ RQ1–RQ3, dataset, comparator và kết quả khóa. Không triển khai A–F, S01–S10 hoặc SE01–SE06 thành nhánh độc lập; không phát sinh công việc thu thập bằng chứng từ con người. [Rà năm tiêu chí và kế hoạch rút gọn](paper/EASE_2027_SCIENTIFIC_GAP_CLOSURE_20261205_VI.md) tại 489035c; [manuscript đã chỉnh](paper/B_MANUSCRIPT_SCIENTIFIC_FINALIZATION_20261204.md) tại c07e0a9. G05.6 kiểm chứng độc lập đã hoàn thành tại 9b6392f, không giao lại. AI Usage & Provenance giữ trạng thái đã chốt. Soundness và transparency có căn cứ trong phạm vi; Novelty chưa xác lập, Significance còn hạn chế. Tiếp theo: Codex kiểm chứng delta và build ứng viên ẩn danh theo G10; ChatGPT chỉ xử lý lỗi cụ thể phát hiện; tác giả đọc bản cuối và quyết định nộp. Không lặp review/thí nghiệm chỉ để tăng điểm. RESEARCH_SUBMISSION_HOLD / NOT_SUBMISSION_READY; các trạng thái blocked/deferred và quyết định khác giữ nguyên. Các mục phía dưới là lịch sử.

## Scientific Finalization & Manuscript Integration · 04/12/2026

Đã tạo [bản thảo tích hợp cho tác giả đọc](paper/B_MANUSCRIPT_SCIENTIFIC_FINALIZATION_20261204.md) tại 768381e và [claim-to-evidence / handoff](paper/SCIENTIFIC_FINALIZATION_HANDOFF_20261204_VI.md) tại 36edf91. Bốn bảng kết quả định lượng và ba RQ giữ nguyên; sửa mẫu số, missingness, bổ sung đối chiếu endpoint và nguồn prior art. Đóng góp giới hạn ở chẩn đoán tính hợp lệ của thiết kế đánh giá; AI Usage & Provenance đã chốt trong phạm vi audit. Bản G05 v4 và G10 v4 giữ nguyên. G05.6 không tích hợp vào kết quả chính; Codex có thể hoàn thành kiểm chứng độc lập đang được phân công, không mở thí nghiệm mới. Tác giả xem bản tích hợp, đánh giá ý nghĩa khoa học và chọn track; Codex chỉ build phiên bản mới khi nội dung được chốt. INTEGRATED_AUTHOR_REVIEW_CANDIDATE / RESEARCH_SUBMISSION_HOLD / NOVELTY_NOT_ESTABLISHED / NOT_SUBMISSION_READY. Các trạng thái blocked/deferred và quyết định khác giữ nguyên. Các mục phía dưới phản ánh các mốc lịch sử.

## G05.6 · Kiểm chứng kỹ thuật độc lập · 04/12/2026

Node local tái tạo JSON đúng từng byte. Bộ kiểm độc lập khớp 384 ô confusion và 28 cặp bị loại. Nếu tích hợp vào bài, ghi rõ B2 và C cùng bỏ ngỏ 336/1.224 truy vấn khi thiếu ràng buộc tương quan. Giữ phạm vi minh họa ký hiệu và RESEARCH_SUBMISSION_HOLD. [Receipt và giới hạn kết luận](paper/g05_6_20261203/TECHNICAL_VERIFICATION_20261204.md)

## Paper B · Sau G05.7 và kiểm tra G10 · 03/12/2026

G05.6 và G05.7 đã hoàn thành trong phạm vi ghi nhận. Bản G10 v4 sáu trang còn khớp receipt. AI Usage & Provenance đã chốt theo xác nhận của chủ dự án ngày 03/12/2026 (`OWNER_CONFIRMATION_CONFIRMED`, `DRAFT_AI_DISCLOSURE_OWNER_ACCEPTED`, giữ nguyên UNKNOWN và giới hạn chứng cứ). Không cần quy trình xác nhận bổ sung cho phạm vi audit này. Chủ dự án còn đọc PDF và quyết định đóng góp, track; kiểm tra khai báo cuối theo nội dung bản thảo thực tế. Các quyết định khác giữ nguyên trạng thái. Khi chốt nội dung, dùng bibliography đã hiệu chỉnh và sửa câu về missingness trước lần build tiếp theo. Các mốc bên dưới là lịch sử. [Kiểm tra bản thảo](paper/g10_v4_20261203/QA.md) · [Nguồn gốc sử dụng AI](paper/g10_v4_20261203/PROVENANCE.md) · [Audit kho và thứ tự ưu tiên](paper/g10_v4_20261203/READINESS.md)

## G10 v4 · 03/12/2026

Bản ACM ẩn danh G05 v4 đã biên dịch và kiểm tra 6 trang. Đối chiếu 144/144 cặp checked/flat cùng state và grade; kiểm 12.596 cấu hình toán học, 74.612 cách phân bổ. Chủ dự án rà cách diễn đạt mẫu số, ý nghĩa khoa học và phương án release trước quyết định nộp. [Handoff, math audit và bibliography](paper/g10_v4_20261203/HANDOFF.md)

## Paper B · 03/12/2026

G04.6 xác minh 144/144 cặp checked/flat cùng state và grade. G10 đã biên dịch bản kỹ thuật ẩn danh bốn trang từ G05 v2. G09 giữ RELEASE_PENDING. G05 v3 đã có trên main; bước kế tiếp là tích hợp bản đó vào G10; owner quyết định phương án phát hành và ẩn danh cho đúng ZIP. [Handoff, claim matrix và receipts](paper/technical_20261203/HANDOFF.md)

## EASE 2027 · G05 v2 và rà metadata C2 hoàn tất · 02/12/2026

Đã đối chiếu đủ 31/31 ghi chú C2 với grant và các cột quan sát đã khóa. Mỗi ghi chú nêu phần thiếu chứng cứ và UNKNOWN. Kết quả lưu nội bộ. [G05 v2](paper/B_MANUSCRIPT_G05_V2_20261202.md) đối chiếu sáu nguồn toàn văn theo phương pháp và endpoint, bổ sung giới hạn baseline guard tương đương. RQ1–RQ3 và các bảng kết quả giữ theo artifact đã lưu, gồm 0/37 tương thích. DRAFT_TECHNICAL_CORE / NOT_SUBMISSION_READY, novelty chưa xác lập. Registry vẫn 0 approved reference, chuỗi ký mới DEFERRED / NOT_REQUIRED_FOR_CURRENT_MANUSCRIPT. [Audit](paper/G04_NEAREST_METHODS_AUDIT_20261202_VI.md) · [Biên nhận](human_gate/receipts/authority_prep_20261129/g05_v2_and_c2_metadata_completion_20261202.json)

## EASE 2027 Research Paper · Phạm vi thu gọn theo claim-to-evidence · 02/12/2026

Research Paper B giữ RQ1 cơ chế D4 trên controls, RQ2 cận và kết quả P5B có điều kiện, RQ3 chẩn đoán tương thích 0/37 (11 lệch ô nguồn, 26 lệch precision). Rà 31 ca C2 trong grant metadata phục vụ nội bộ và không là điều kiện của các claim hiện có. Journal vẫn 0 candidate, 0 event và 0 approved reference. REVIEW_PROPOSED, ADJUDICATED và OWNER_APPROVED là DEFERRED / NOT_REQUIRED_FOR_CURRENT_MANUSCRIPT. Chưa tìm thấy G05 v2 riêng để đối chiếu. Mục mới này điều phối các bước hiện hành. [Rà phạm vi và nguồn bằng chứng](paper/G05_MANUSCRIPT_SCOPE_AUDIT_20261202_VI.md)

## Human Gate · Journal production khởi tạo và checkpoint đã chốt · 02/12/2026

Chủ dự án phê duyệt checkpoint ban đầu. Journal production riêng khởi tạo với 0 candidate, 0 event. Replay hai lượt đối chiếu head khởi tạo và hash snapshot với checkpoint local. Cấu hình xác minh hoạt động; 0 approved reference. Đã kiểm lại grant C2 31 ca. 61 test mục tiêu đạt và demo synthetic tách khỏi cấu hình live. [Biên nhận](human_gate/receipts/authority_prep_20261129/reference_production_initial_checkpoint_20261202.json)

## Human Gate · Đủ 28 quyết định IFV và grant C2 hợp lệ · 02/12/2026

Đã kiểm đủ 28/28 quyết định ký, không trùng ca. Khớp packet, grant, chữ ký, thời điểm ký và hash căn cứ. Có 27 UNRESOLVED và 1 REJECT, 0 reference được duyệt. Grant C2 đã kiểm hợp lệ trên 31 ca, chưa tìm thấy ghi chú trong thư mục nhận dự kiến. Đã tạo bảng đối chiếu các trường bất đồng/UNKNOWN. Protocol registry đã duyệt. Checkpoint vẫn chờ journal thực tế. [Biên nhận](human_gate/receipts/authority_prep_20261129/ifv_round1_completed_c2_access_verified_20261202.json)

## Human Gate · Duyệt phạm vi C2 và protocol registry · 02/12/2026

Chủ dự án duyệt đúng 31 ca C2 để rà soát nội bộ trên máy organizer, tối đa 14 ngày. Công cụ grant gắn dữ liệu tối thiểu với hai batch đã ký, D10, scope và khóa adjudicator mới. Grant chờ chữ ký OWNER-CLOSURE. Chủ dự án duyệt protocol registry theo nguồn đã ghim và giữ journal. Checkpoint chưa chỉ định, 0 reference được duyệt. 69 test mục tiêu đạt. [Biên nhận](human_gate/receipts/authority_prep_20261129/c2_scope_and_registry_protocol_20261202.json)

## Human Gate · Grant IFV thay thế đã ký và một quyết định đã xác minh · 02/12/2026

Grant gắn khóa ADJUDICATOR mới đã xác minh đủ 28 ca. Đã đối chiếu một quyết định UNRESOLVED với packet gốc, chữ ký, hiệu lực và hash căn cứ. Còn 27 ca trong grant chưa có quyết định đã ký. Không thay nhãn. Reference registry vẫn 0 approved reference. [Biên nhận](human_gate/receipts/authority_prep_20261129/ifv_replacement_grant_first_verified_decision_20261202.json)

## Human Gate · Đã chỉ định khóa ADJUDICATOR thay thế · 02/12/2026

Chủ dự án xác nhận trực tiếp fingerprint thay thế. Cấu hình local chỉ thay vị trí ADJUDICATOR. Bốn vị trí còn lại khớp và đăng ký cũ bị từ chối bởi trust hiện hành. Tái kiểm closure IFV 46 ca và hai batch C2-37 đạt. Grant thay thế cho 28 ca với thời hạn 14 ngày chờ chữ ký thật của OWNER-CLOSURE. [Biên nhận](human_gate/receipts/authority_prep_20261129/ifv_adjudicator_rotation_activation_20261202.json)

## Human Gate · Chuẩn bị thay khóa ADJUDICATOR · 02/12/2026

Khóa ADJUDICATOR hiện có chưa mở được trong lần ký IFV. Đăng ký khóa thay thế đã qua proof of possession, phân biệt với năm khóa hiện hành. Đã soạn grant mới cho đúng 28 ca và giữ bốn tệp căn cứ. Bước ký thử dừng ở preview. Chờ chủ dự án xác nhận fingerprint và ký grant mới. [Biên nhận](human_gate/receipts/authority_prep_20261129/ifv_adjudicator_rotation_draft_20261202.json)

## Human Gate · Hai batch C2 đã xác minh, IFV mở được 28 ca · 02/12/2026

Hai envelope C2-37 đã qua xác minh production, đủ 37 ca mỗi batch. Đã lập hồ sơ dự kiến 31 ca phân xử C2 chờ chủ dự án rà và grant riêng. Chủ dự án xác nhận quyền kiểm soát khóa của ba vai trò ngoài owner khi họ có mặt. Đã kiểm lại toolkit IFV và grant có hiệu lực, mở đúng 28 ca, 0 quyết định IFV tại thời điểm kiểm. Protocol approval và journal checkpoint chưa cấu hình, 0 approved reference. [Biên nhận](human_gate/receipts/authority_prep_20261129/c2_signed_batches_and_ifv_custody_20261202.json)

## Human Gate · Khôi phục toolkit IFV Round 1 · 02/12/2026

Đã tái xác minh 5 registration theo hồ sơ chỉ định, closure với ba frozen view và grant IFV trên 28/46 ca (13 DISAGREEMENT, 15 UNRESOLVED). Toolkit mới kiểm SHA-256 hồ sơ quyền, chữ ký, fingerprint, hạn 14 ngày và chỉ cho phép REJECT/UNRESOLVED trong 28 ca. Windows PowerShell 5.1 mở đúng 28 ca. 120 test mục tiêu đạt. Gói được lưu riêng, trạng thái giao và ký quyết định là BLOCKED_CUSTODY vì tệp khóa ba vai trò ngoài owner hiện diện trên máy organizer. Chờ chủ dự án xác minh lại quyền kiểm soát độc lập. [Biên nhận](human_gate/receipts/authority_prep_20261129/ifv_readiness_recovery_20261202.json)

## Human Gate · Grant IFV đã xác minh và gói giao riêng · 02/12/2026

Đã kiểm chữ ký, binding phạm vi 28 ca và thời hạn của grant IFV. ZIP giao riêng đã chuẩn bị, gồm hướng dẫn trực tiếp. Đã kiểm CRC, ACL và CLI trong ZIP mở đúng 28 ca. Chờ chủ dự án giao cho adjudicator đã chỉ định. Chưa giao hoặc tiếp nhận quyết định phân xử ở lượt này. [Biên nhận](human_gate/receipts/authority_prep_20261129/ifv_access_release_package_20261202.json)

## Human Gate · Gói ký, grant IFV chưa ký và hồ sơ registry · 01/12/2026

IFV đã rà ba view của 46 ca, đề xuất grant giới hạn 13 DISAGREEMENT và 15 UNRESOLVED. Handoff và grant draft đã kiểm binding, chờ quyền và chữ ký của chủ dự án. Toolkit adjudicator chỉ chứa công cụ. C2-37 có hai ZIP riêng từ draft 37 ca của từng reviewer. Đã kiểm membership, CRC, byte và ACL. Chưa nhận hai envelope nên chờ lập danh sách ca C2 và grant riêng. Đã chuẩn bị hồ sơ xem xét protocol approval và journal checkpoint. Chưa kích hoạt registry, 0 approved reference. 48 test mục tiêu đạt. [Biên nhận](human_gate/receipts/authority_prep_20261129/adjudication_and_batch_handoff_20261201.json)

## Human Gate · Production Authority, IFV và draft G03.5B · 01/12/2026

Chủ dự án xác nhận người giữ khóa, fingerprint, vai trò và tính độc lập/xung đột lợi ích của người phân xử. Đã chỉ định năm khóa trong cấu hình local cho IFV/G03.5B. IFV Round 1 PRODUCTION_SIGNATURE_VERIFIED bằng chữ ký hiện có trên 46 ca. G03.5B đã tạo hai draft 37 ca theo D10 v2, chờ từng reviewer ký. Có 0 batch đã ký được xác minh, 0 quyền phân xử đã cấp và 0 approved reference. Hồ sơ IFV và C2 chuẩn bị riêng. Protocol approval và journal checkpoint còn thiếu. 48 test mục tiêu đạt. [Biên nhận](human_gate/receipts/authority_prep_20261129/production_designation_ifv_g03_5b_20261201.json)

## Human Gate · D10 đã ký, roster đủ năm đăng ký · 01/12/2026

D10 C2-37 v2 và amendment đã xác minh lại offline, khớp bốn hash minh chứng. Ngày hiệu lực 01/12/2026 và hết hiệu lực từ 01/12/2027 theo giờ Bangkok. Hai bản lưu và hai bản cách ly khớp SHA-256 intake. ACL hiện tại chỉ cấp owner và SYSTEM. Hai vị trí intake cũ đã trống. Việc xử lý nháp do chủ dự án xác nhận. Đã kiểm proof of possession của 5/5 khóa phân biệt và tái tạo khớp roster draft. Production vẫn 0 authority, chờ owner chỉ định riêng. IFV Round 1 OFFLINE_VERIFIED / PENDING_TRUST. CLI G03.5B dừng ở trust, 0 proposal production và 0 approved reference. [Biên nhận tái kiểm](human_gate/receipts/authority_prep_20261129/d10_custody_and_roster_recheck_20261201.json)

## Human Gate · Amendment D10 và thu đăng ký khóa · 30/11/2026

Đã chuẩn bị amendment riêng cho 74 phiếu C2-37 trên 37 ca/18 giấy tờ, giới hạn ở phân tích mô tả nguồn nội bộ. Hai lần giao do owner khai, 0/2 xác minh độc lập, ZIP/UI thực tế giữ UNKNOWN. Amendment chờ owner ký. Thử ACL trên thư mục NTFS trống đạt, còn chờ duyệt áp dụng thật và xử lý hai bản intake. D10 v2 chờ amendment đã ký, bằng chứng bảo vệ và ngày hiệu lực. Toolkit sạch đã kiểm, 2/5 đăng ký hợp lệ, 0 production authority. IFV Round 1 giữ OFFLINE_VERIFIED / PENDING_TRUST. G03.5B v2 đã kiểm tổng hợp, 0 proposal production, 0 reference. Tám ca Hy Lạp HOLD. D4 giữ 0/37 compatible, GO_PREPARATORY_ONLY và NO_GO_SUPERIORITY. [Bàn giao](C2_37_DELIVERY_AMENDMENT_AND_AUTHORITY_20261130_VI.md) · [Biên nhận](human_gate/receipts/authority_prep_20261129/delivery_amendment_preparation_20261130.json)

## Human Gate · Chữ ký IFV và chuẩn bị G03.5B · 30/11/2026

IFV Round 1 OWNER_SIGNATURE_CREATED / OFFLINE_VERIFIED. Envelope khớp frozen closure, cutoff và ba view. Production PENDING_TRUST, 2/5 đăng ký khóa công khai có proof of possession. G03.5B có adapter chữ ký batch C2-37 và D10 attestation. 150 test mục tiêu đạt, CLI production từ chối trước khi đọc phiếu. D10 đã có mẫu cuối chờ minh chứng giao nhận, lưu giữ đã kiểm và chữ ký. 0 proposal production, 0 reference. [Biên bản và trình tự bàn giao](HUMAN_GATE_HANDOFF_20261130_VI.md)


## C2-37 · Đối chiếu giao nhận và lưu giữ D10 · 30/11/2026

Chủ dự án đã xác nhận hai lần giao và chính sách lưu 12 tháng từ ngày hiệu lực. Đã khớp hash hai phiếu gốc và hai manifest local. Phiên bản thực tế đã giao còn chờ bằng chứng. ACL của hai tệp hiện tại có quyền rộng hơn phạm vi vai trò đã chọn. Ngày hiệu lực và việc triển khai biện pháp bảo vệ đang chờ. [Kết quả đối chiếu](C2_37_D10_VI.md)


## C2-37 · Phạm vi D10 được chủ dự án chấp thuận · 30/11/2026

Chủ dự án cho phép dùng hai lần nộp C2-37 hiện có để phân tích mô tả nguồn nội bộ trên 37 ca/18 giấy tờ và công bố số liệu tổng hợp đã khử định danh cùng mã, fixture và receipt an toàn. Phiên bản giao nhận, quyền xem phiếu gốc và kế hoạch lưu giữ còn chờ. Hai lần nộp giữ CONTENT_VALIDATED_ONLY. GO_PREPARATORY_ONLY, NO_GO_SUPERIORITY. [Quyết định và giới hạn công bố](C2_37_D10_VI.md)

## C2-37 · Phiếu R02 ngày 30/11/2026

R02 nộp đủ 37/37 ca C2-37 trên 18 giấy tờ. Đã đối chiếu đủ danh sách ca, thứ tự, hash item và trích dẫn hai phía với queue niêm phong. R02 và R03 đều ở CONTENT_VALIDATED_ONLY, tổng cộng 74 phiếu cho cùng 37 ca. Chưa xác minh đúng phiên bản giao diện R02 đã dùng. D10 và xác thực thẩm quyền còn chờ. Có 0 proposal xác thực từ lần nộp này và 0 reference đã duyệt. [Biên nhận R02](human_gate/receipts/c2_37_20261123/r02_return_20261130.json)

## G09 · Gói tái lập độc lập · 29/11/2026

G09_CORE_READY / PASS_TECHNICAL. ZIP ứng viên local có 63 tệp. Đã chạy từ bản giải nén sạch ngoài repo trên Windows với Python 3.11 và Node 22. G07A đã đối chiếu và 29 test đạt từ ZIP. Ba đối chứng integrity trả exit 1. Full G02 và G06 legacy nằm ngoài phạm vi ZIP, D4/P5B kiểm từ kết quả lưu. Release chờ quyết định về attribution, ẩn danh và quyền. [Báo cáo và receipt](replication/g09_20261129/G09_REPORT_20261129_VI.md)

## G07A · Preflight chỉ đọc · 29/11/2026

PASS_TECHNICAL trên fixture tổng hợp. Local đạt 90 test và 4 subtest. GitHub Actions xác nhận 29/29 test G07A trên commit `d7566a4`. 37 ca/18 cụm được giữ nguyên khi kiểm cặp và đếm tái sử dụng. G07B và production G03.6 tiếp tục bị chặn. [Báo cáo và blocker](G07A_PREFLIGHT_20261129_VI.md) · [Receipt xác minh](human_gate/receipts/g07a_20261129/validation.json)

## G06 v2 · Tái lập kỹ thuật độc lập · 29/11/2026

G02 chạy 269 phép kiểm công khai. G03 v1 chạy 43 kiểm Node và G03 v2 chạy 17 unittest Python. Đối chiếu Python/JavaScript cho 128 panel synthetic khớp 2.688 metric và toàn bộ 12.032 giá trị vô hướng trong phạm vi chung. G03.5A và tương thích trường/nguồn đạt 61 test cùng 4 subtest. G06 v2 đạt thêm 3 test. GitHub Actions CPU trên main đã qua với commit `42618ad`. [Receipt CI](cloud_g01_g03/receipts/g06_v2_20261129/ci.json) Full Evidence Contract nằm ngoài đợt replay này. G07A có thể tiếp tục ở phạm vi preflight chỉ đọc và synthetic. GO_PREPARATORY_ONLY, NO_GO_SUPERIORITY, P5B INFEASIBLE, TASK 6B/7B BLOCKED. [Báo cáo, receipt và workflow](cloud_g01_g03/G06_V2_REPORT_20261129_VI.md)

## G05 · Research B technical-core draft · 29/11/2026

Added a separate English [G05 manuscript](paper/B_MANUSCRIPT_G05_20261129.md)
using constructed controls, archived simulations and public technical audit
receipts only. Fresh public-row recount: 579 checks, zero failures, 72 controls
at two tiers; no frozen evaluator rerun or full regression claimed. The draft
reports the withdrawal mechanism, the conditional P5B infeasibility result and
0/37 structural compatibility from G04.5 without interpreting them as real
comparative effectiveness. DRAFT_TECHNICAL_CORE / NOT_SUBMISSION_READY;
novelty not established. No reviewer submissions, new inference, training,
private data or human decisions used. All existing gates unchanged.
Next independent tasks: G04 nearest-method review, G06 v2 replay, G09 and G10.

## C2-37 · D10 rights reassessment · 29/11/2026

The documented FTP release supports reliance on CC BY-SA 2.5 for the proposed
private non-Greek review, subject to its terms and an owner decision. No
additional external permission requirement was identified. Greek candidates
remain on HOLD. The revised owner record is unsigned and gates remain pending.
[Evidence and recommendation](C2_37_D10_REASSESSMENT_20261129.md)

## Production authority, Round 1 và D12 · 29/11/2026

Đã xuất draft IFV Round 1 từ ba view niêm phong. Toolkit offline chuẩn bị năm
slot cho bốn vai trò, ký closure và mở phân xử theo grant đã ký. Production
trust hiện rỗng. Round 1 chờ chữ ký và quyền phân xử. Chủ dự án chọn Research
Papers có điều kiện cho D12. C2-37 tiếp tục mô tả nguồn trên panel lịch sử,
với 0/37 ca tương thích frozen D4. [Hồ sơ và checklist](HUMAN_GATE_AUTHORITY_PREP_20261129_VI.md)

## C2-37 · D11 ngày 28/11/2026

Chủ dự án đã chấp thuận quy tắc exposure và dự án đã ghi thành hồ sơ D11.
Kiểm tra local đối chiếu 37 ca với 18 giấy tờ có dấu vết trong nghiên cứu
trước đây và ghi 148 liên kết nguồn trước/sau. Exposure trực tiếp ở cấp
ca và từng nguồn còn chưa xác định trong lần kiểm này. Phiếu R03 giữ
`CONTENT_VALIDATED_ONLY` và còn chờ quyền sử dụng để đối chiếu khai báo.
[Quyết định D11 và phạm vi xác minh](C2_37_D11_EXPOSURE_POLICY_VI.md)


## C2-37 · D10 ngày 28/11/2026

Đã ghi nhận quyết định có điều kiện của chủ dự án. Đã xác minh năm digest
nhóm bản niêm phong và đối chiếu hai workspace local có HTML cập nhật.
Chờ xác nhận phiên bản đã giao, căn cứ phân phối và cách triển khai lưu trữ.
Chữ ký và ngày hiệu lực còn chờ. R03 giữ `CONTENT_VALIDATED_ONLY`. Quyền tiếp
cận, lưu trữ và phát hành đều đang chờ. [Hồ sơ D10](C2_37_D10_VI.md)


## C2-37 · Kiểm tra phiếu R03 ngày 28/11/2026

Nhận một JSON gộp của R03 cho C2-37. Cả **37/37 phiếu trên 18 giấy tờ** khớp
danh sách đã khóa và qua kiểm tra schema, mã ca, digest của mục và hash bằng
chứng trước/sau. Bản HTML local có tính năng xuất gộp và lưu nháp, khác hash
của bản HTML trong manifest. Phần biểu mẫu tĩnh khớp bản gốc và bản gốc khớp
manifest. Phiếu đã qua kiểm tra cấu trúc. Hồ sơ D10 về quyền tiếp cận và lưu phiếu
còn chờ, registry production có 0 đề xuất đã xác thực từ lô này và 0 reference
được duyệt. [Biên nhận](human_gate/receipts/c2_37_20261123/r03_return_20261128.json)
· [D10 C2-37](C2_37_D10_VI.md)

Panel vẫn có 0/37 ca tương thích với D4 ở trường và precision đã khóa.
C2-37 tiếp tục theo hướng mô tả nguồn và giữ NO_GO_SUPERIORITY.
[Kiểm tra tương thích](G04_5_C2_37_COMPATIBILITY_AUDIT_VI.md)

## C2-45 · Hồ sơ kiểm chứng con người ngày 22/11/2026

Đã chuẩn bị và kiểm hai gói C2-45 trên 24 ID, mỗi gói 45 phiếu trống. Đối chiếu 110 candidate/40 ID cho kết quả 0 đủ điều kiện. Chữ ký Round 1, D10, hai proposal và phân xử còn chờ. [Kết quả và hồ sơ bàn giao](C2_45_HUMAN_EVIDENCE_GATE_VI.md)

## Sau P6 · 22/11/2026

P6 DONE. Round 1 CLOSED_BY_OWNER_DECISION, agreement COMPLETE, chữ ký SIGNATURE_PENDING, adjudication PENDING, 0 reference được duyệt. Đã đối chiếu ảnh và vùng cho 110/110 candidate trên 40 ID. Có 45 candidate/24 ID đạt tiêu chí hình học và 0 candidate đủ tám điều kiện. GO_PREPARATORY_ONLY và NO_GO_SUPERIORITY. [Quyết định D1–D3](ROUND1_CLOSURE_20261122_VI.md) · [Kiểm chứng kỹ thuật C2](C2_QUALIFICATION_VI.md)

## P6 · 21/11/2026

Hoàn tất đối chiếu 24 nhóm P2, 12 adapter và 44 bảng đánh giá liên kết. Xác nhận tái sử dụng ảnh và giữ UNKNOWN cho pretraining ngoài. D4 đã có bảng phân tầng 144 cặp theo tier và endpoint. Giữ GO_PREPARATORY_ONLY và NO_GO_SUPERIORITY. [Audit checkpoint](P6_CHECKPOINT_LEAKAGE_AUDIT_VI.md) · [Characterization](P6_D4_CHARACTERIZATION_VI.md) · [Claim ledger](P6_CLAIM_TO_EVIDENCE_MATRIX.md)

## P5B · 21/11/2026

Hoàn tất 55.200 cohort mô phỏng. Cả ba phương pháp có kết luận `INFEASIBLE` ở cả hai pha theo tiêu chí đã ghi trên main trước khi chạy. [Quyết định và kiểm chứng](P5B_STATISTICAL_CALIBRATION_VI.md)

## P5 · 21/11/2026

Đã mô phỏng 151 điểm trên 14 bộ giả định. Chỉ hai bộ đạt mục tiêu power riêng tại mức giảm FAR 10 điểm; chưa bộ nào đạt đồng thời các yêu cầu power và hiệu chuẩn của P5. Không có lượt đọc ảnh mới. [Kết quả, tác động guard và trần tài nguyên](P5_STATISTICAL_FEASIBILITY_VI.md)

## Checklist P0–P4 · 21/11/2026

Đã tái lập D4 từ baseline `dd2e109`, kiểm lại P1/P2 và hoàn thiện thiết kế v3 cùng ledger cho các claim hiện tại. Ba ngưỡng và năm trần đã được chủ dự án chọn. Chưa có scientific lock hoặc quyền chạy prospective. [Nghiệm thu và biên bản](CHECKLIST_P0_P4_20261121.md)

## Audit P2 · 21/11/2026

Đã kiểm kê ảnh lịch sử, đối chiếu hash file và pixel, tìm nhóm gần trùng và đánh giá tám điều kiện trên từng cặp C2. D4 đã hoàn tất kiểm chứng development. AUTHOR, R02 và R03 đã hoàn thành hai pha. Round 1 đang mở và scientific gate vẫn là `NO_GO_SUPERIORITY`. [Bảng kết quả, giới hạn và lệnh tái lập](P2_AUDIT_VI.md)

## Khảo sát ngày 20/11/2026

Cả tác giả, R02 và R03 đã nộp đủ hai pha. Trên 42 ca chính, R02 và R03 khớp kết luận về giá trị ở 32 ca, khớp kết luận về quan hệ giữa hai ảnh ở 34 ca. Round 1 đang mở, chờ quyết định của chủ dự án về chốt vòng và phân xử. [Biên bản R03 pha 2](R03_PHASE2_REVIEW_INTAKE_20261120.md)

## Mốc kỹ thuật · 20/11/2026 — D4 P1 development

[Bản bàn giao tổng thể](../../PROJECT_HANDOFF_20261120_VI.md) là điểm vào khi
nhận việc. Từ mốc P0, D4 checked v2 vs MRZ-metadata-asserted đã được triển khai
trong adapter riêng, không sửa policy đóng băng. **72 constructed controls,
144 paired evaluations, 288 arm evaluations; 144 checked regressions chính xác;
8 ca/16 tier pairs chỉ divergence tại treatment, 0 divergence ngoài treatment.**
Replay lịch sử 46 ca không có approved reference nên semantic pointwise/relation
đều UNKNOWN; structure NO_FAULT theo parser. Full suite **579 tests + 6 subtests
PASS**. Receipts và outputs: [D4 development](execution/master_01/d4_development_20261117/).

Đây là development/software evidence, không phải superiority, dữ liệu mới,
human truth, cohort prospective hoặc bằng chứng chi phí end-to-end. Model calls,
training, annotation mới, approved references và prospective observations đều
bằng 0. R02 đã hoàn tất hai pha; R03 vẫn pending; Round 1 OPEN.
**GO_PREPARATORY_ONLY; NO_GO_SUPERIORITY; Research chưa sẵn sàng nộp.**
P2 pixel/lineage/C2 audit và các quyết định D1–D12 còn lại chưa khép.
Các mục bên dưới là snapshot lịch sử tại thời điểm ghi; không ghi đè receipts cũ.

Mốc mới nhất **17/11 — [R02 pha 2 hoàn tất 46/46](R02_PHASE2_REVIEW_INTAKE_20261117.md)**.
Pha 1 và pha 2 đều có 2 người hoàn tất: tác giả + R02; 1 người ngoài dự án theo
xác nhận organizer, không tự xác minh độc lập. Đã giữ raw bytes, niêm phong
đáp án theo pha 1 của R02 và tính agreement trước phân xử trên cùng 46 ca.
Primary pointwise khớp 30/42 (κ=0,5862), relation 33/42 (κ=0,6619); có 1 ca
binary pointwise đối nghịch. R02 ghi nhận A TP/FN=4/5, B3=9/0, C2 0/9 binary.
**432 tests + 6 subtests PASS**, 3.645 tệp cũ nguyên vẹn; verifier độc lập
kiểm 18 bảng agreement, 216 method panels và 12 bảng cảnh báo. Không đổi
phiếu, guard, mô hình hoặc báo cáo tác giả; không inference/training.
Round 1 OPEN, R03 PENDING, adjudication/approved references = 0;
**NO_GO_SUPERIORITY**, chưa mở TASK 6B/7B. [Receipt](execution/master_01/reviewer_intake_20261117_r02_phase2/README.md).
Các mốc bên dưới giữ ý nghĩa lịch sử, gồm cả những dòng từng chờ R02 pha 2.

Mốc **17/11**: [B continuation](B_CONTINUATION_REPORT_20261117.md) hoàn tất phần
chuẩn bị P0–P4 theo deep-research handoff. **411 tests + 6 subtests PASS**, 2.741
file frozen được bảo toàn. Strict intake kiểm cả 3 ZIP đã phát; workflow phê
duyệt/phân xử chỉ chạy synthetic, production approved = 0. Audit 22.861 JSON xác
nhận 192/1.000 instance đã exposure, 808 unknown; C2 1.100 candidate/0 eligible.
Accounting vẫn 492 nhóm/823 cells; 384 sizing scenarios chỉ là minh họa. Có
[protocol v2](B_PROSPECTIVE_PROTOCOL_DRAFT_v2_20261117.md), [outline/readiness](paper/B_EASE_READINESS_20261117.md)
và [D1–D12](B_OWNER_DECISIONS_20261117.md). Round 1 OPEN, R02 pha 2/R03 chờ;
`GO_PREPARATORY_ONLY`, `NO_GO_SUPERIORITY`, không inference/training hoặc TASK6B/7B.
Mỗi mốc được đồng bộ main; các con số/thời điểm bên dưới giữ ý nghĩa lịch sử.

Mốc B mới **16/11**: [Oracle Reliability & Abstention](B_ORACLE_RELIABILITY_20261116.md)
đã hoàn tất P0/P1/P2: policy v2 riêng, 58 control logic, replay 46 ca lịch sử,
336 tests + 6 subtests PASS; verifier độc lập tái tính 492 nhóm metric.
Tier chặt hơn giảm coverage nhưng vẫn có FP do hai nguồn cùng sai; chưa có
superiority. 0 inference/training/phiếu mới. [Protocol B](B_PROSPECTIVE_PROTOCOL_DRAFT.md)
là DRAFT_ONLY; Round 1 vẫn mở, R02 pha 2/R03 còn chờ. MIDV đã kiểm license/schema,
ít nhất 148 instance/10 loại có exposure lịch sử; chưa chọn cohort mới.
**NO_GO_SUPERIORITY**, không mở TASK 6B/7B. Các mốc bên dưới giữ nguyên lịch sử.

Mốc tiếp nhận R02 **16/11**: [86/86 mục pha 1 đã niêm phong](R02_REVIEW_INTAKE_20261116.md),
1 người ngoài dự án theo xác nhận organizer; đính chính role riêng, không sửa
phiếu. Đã tính agreement tác giả/R02 (21/86 mục bất đồng ít nhất một tiêu chí),
tạo ZIP pha 2 riêng 46 ca/30 ảnh. R02 pha 2 và R03 chưa nộp. **23 tests PASS**,
2.493 tài sản lịch sử giữ nguyên, báo cáo tác giả replay chính xác; không có
inference/training, gold hoặc GO mới. GitHub dùng **main duy nhất**; phần nhắc
branch progress và chưa có phiếu ngoài trong các mốc cũ bên dưới là lịch sử.

Mốc readiness 16/11: [phân tích và kết quả](READINESS_ANALYSIS_20261116.md),
[tìm kiếm phương pháp](METHODS_EVIDENCE_MAP_20261116.md). Đã chạy 255 cấu hình nguồn,
164 injected control và 118 ca parser thực trên 5 phiên bản mã. Bản sửa 118/118,
bản cũ 42/118; chỉ 2 lỗi lịch sử đã biết. A/flat khớp 64/64 primary control nhưng
có 11 ngoại lệ ở miền boundary; không claim tương đương phổ quát. Có verifier
stdlib tái chạy 596 parser calls. Không inference/training/phiếu mới; scientific
gate vẫn NO_GO_SUPERIORITY. [Receipt mốc](execution/master_01/readiness_20261116/README.md).
Các số test và trạng thái ở những mốc cũ bên dưới thuộc lịch sử riêng của chúng.
Kiểm cuối mốc readiness: **260 Python + 6 subtests PASS**, 460 tài sản không đổi;
[PDF Emerging 3 trang](paper/output/pdf/emerging_20261116.pdf) đã kiểm trực quan,
[gói replay](paper/readiness_replay_20261116.zip) chạy độc lập sau giải nén.

Mốc tiếp tục không chờ feedback **16/11/2026** đã hoàn tất
[reference controls](REFERENCE_CONTROLS_20261116.md): 252 lượt injected, 131 so sánh
khác nhau/13 cặp pixel; prototype reference-bound và baseline cùng thông tin có
kênh field trùng nhau. Đã làm rõ thêm false alarms của union và lỗi do reference
sai dùng chung. **245 Python + 6 subtests và 15 JavaScript PASS.** Không có inference,
training hoặc JSON reviewer mới. Phiếu cũ, source A/B3 và hai ZIP đang gửi giữ nguyên.
[Kết quả](execution/master_01/reference_stress_20261116/run_01/results.md).
[Kiểm cuối và bảo toàn](execution/master_01/reference_stress_20261116/completion_manifest.json).
Các số của mốc đầu ngày bên dưới giữ nguyên như lịch sử.

Cập nhật **16/11/2026**: đã triển khai [ba hướng A exploratory](A_DEVELOPMENT_20261116.md),
replay trên 132 lượt đóng băng và chuẩn bị [hai ZIP reviewer độc lập](REVIEWER_HANDOFF_VI.md).
A_change_union TP/FN pointwise 4/3 so với A cũ 2/5; A_dual 7/0 có kênh field
trùng B3, không là lợi ích mới vượt B3. Chưa có người ngoài trả phiếu, inference
hoặc training mới. Code, aggregate và tiến độ được đồng bộ theo
[chính sách GitHub](../../PROJECT_SYNC_POLICY.md) trên nhánh progress; main chưa gộp.
[Receipt catch-up](execution/master_01/development_20261116/catchup_sync.json).

Review cá nhân đã hoàn tất **86/86 ô pha 1 và 46/46
ca pha 2**. Đã nhập, niêm phong và replay nguyên trạng phiếu pha 2. Trạng thái
**COMPLETE_SINGLE_REVIEW_UNADJUDICATED**: 1 tác giả đánh giá, 2 phiên bản export
pha 1 và 1 export pha 2. Trong 42 primary: 26 có nhãn pointwise, 21 có nhãn
relation; 0 UNREVIEWED. Hậu kiểm có 17 cờ literal/15 primary. TASK 6B/7B giữ
NO-GO cho superiority. [Kết quả 15/11](IFV_RESULTS_VI.md) · [Hậu kiểm](execution/master_01/ifv_20261115/analysis.md).
[Trạng thái hiện tại](IFV_REVIEW_STATUS.md) · [Bước tiếp theo](IFV_REVIEW_GUIDE.md) ·
[Kế hoạch đến EASE 2027](EASE2027_ROADMAP_VI.md). Các đoạn ngày 09, 11 và
13, 14 và 15/11 bên dưới là snapshot lịch sử, không phải trạng thái hiện tại.

Checkpoint `master_01`, ngày local 09/11/2026. Phần development và chuẩn bị đã chạy. **IFV WAITING_FOR_HUMAN_REVIEW. TASK 6B/7B NO-GO. Manuscript ở mức draft.** Worktree local `research-document-recovery` trên `main`, HEAD `f5d130d93525e7633053edc03e6d9f6edeba7a6f`. Evidence Contract nằm trong mục untracked có sẵn. Không có tracked/staged diff. Worktree mentor sạch khi tiếp nhận.

Cập nhật 11/11/2026 tiếp tục đúng các TASK 6A, 7A, 8 và 9 bên dưới. Người dùng đã hoãn IFV. Phần việc độc lập với nhãn đã được hoàn thiện trong phạm vi hiện có. **0 inference hoặc training mới trong lượt tiếp tục này.** [Manifest lượt tiếp tục](execution/master_01/continuation_20261111/completion_manifest.json)

```mermaid
graph TD
  I[Kiểm kê và khóa phạm vi phát triển] --> H1[Pha 1 IFV thật]
  I --> D[Đối chiếu A với baseline mạnh]
  I --> F[Control M1–M7]
  I --> S[6A: exposure, schema và thống kê dự thảo]
  I --> P[9: nháp manuscript]
  H1 --> H2[Pha 2 IFV thật]
  H2 --> M[Đánh giá độc lập, có nhóm không cảnh báo]
  F --> B[Pilot can thiệp stage trên development]
  D --> G{Quyết định GO mới}
  M --> G
  B --> G
  S --> G
  S --> V[7A: replay và kiểm thống kê bằng fixture]
  G --> L[6B: tạo và khóa confirmatory]
  L --> T[7B: inference confirmatory]
  V --> T
  T --> R[9: kết quả và readiness]
  P --> R
```

## Nhật ký thực thi

| ID | Mục tiêu / dependency | Trạng thái | File thay đổi và artifact | Test / model calls thực tế | Giới hạn và bước tiếp |
|---|---|---|---|---|---|
| M0 | Phục hồi từ local, đọc kế hoạch và kiểm artifact TASK 0–5.5 | PASS | [Intake code](master/intake.py), [receipt](execution/master_01/intake.json), [sau thực thi](execution/master_01/preservation_after.json) | Đọc lại tài liệu 695 dòng, đối chiếu 93 cache envelope, 23 tài sản checkpoint. 2.746 file và 6 log inference cũ khớp hash sau lượt. 0 calls | Không thấy Python/Uvicorn/Node nghiên cứu khi kiểm tên process. GPU owner bị giới hạn quyền. Server loopback phục vụ QA đã đóng |
| IFV | Giữ mù pha 1, khóa thật rồi mới mở pha 2 | PASS tooling, WAITING_FOR_HUMAN_REVIEW dữ liệu | [Report code](master/ifv_report.py), [trạng thái](execution/master_01/ifv_waiting.json), [Browser receipt](execution/master_01/ifv_browser_attempt.json), [phiếu đã có](local/task55_blind_review_v1/index.html) | 7 JavaScript test, gồm lưu/export/nạp draft, asset binding và thứ tự mở output trong fixture. Kiểm reporter bằng Python. 0 calls | 0 phiếu thật. 31 ảnh, 86 ô pha 1 và tối đa 46 ca pha 2. Timeout UI thật. User xuất JSON và gửi đường dẫn. Một người chấm chỉ dùng mô tả pilot |
| DIAG | Đối chiếu A/B0–B3/A_flat và ablation, cần audit đã có | PASS | [Diagnosis](A_B3_CAUSAL_DIAGNOSIS.md), [Coverage](CONTRACT_COVERAGE_MATRIX.md), [Methods](METHOD_DIFFERENCE_REPORT.md), [replay](execution/master_01/method_decision_replay.json) | Đối chiếu trên 120 verdict chính và 12 diagnostic. 0 calls | 42 khác biệt do precondition gốc. A không có alarm riêng trên panel. 41 B3-only chưa biết là đúng hay sai. Đợi IFV |
| MUT | Fault injection M1–M7 và oracle kiểm độc lập, dùng fixture | PASS development | [Code](master/faults.py), [results](AUTOMATED_FAULT_INJECTION_REPORT.md), [log](execution/master_01/faults_01.log) | 14 ca, 13 valid, 7 lỗi seeded quan sát. A và B3 cùng 5/5 structured fields. 0 calls | JSON và attribution có checker riêng. Chưa xác nhận lỗi tự nhiên hoặc coverage trên lịch sử bug |
| A+B / 8A | Can thiệp M2 trên cùng input, cần control và quota | PASS pilot, exploratory | [Runner](master/propagation.py), [Protocol](FAILURE_PROPAGATION_PROTOCOL.md), [Stage results](STAGE_INTERVENTION_RESULTS.md), [Value analysis](A_PLUS_B_VALUE_ANALYSIS.md) | 12 request, 2 dùng cache cũ và 10 CPU mới. 0 calls khi replay. Có receipt M3 gắn raw payload. 0 GPU | 3 ID, 1 reader, crop chủ động. 4 trường đúng→sai sau crop đều mất nguồn; trường đích vốn sai 3/3. Cần independent cause và flat stage baseline cùng thông tin cho claim mạnh |
| TRAIN | Chọn SUT đủ cho RQ | NO-TRAIN | [Quyết định](NO_TRAIN_DECISION.md) | 0 training. Các reader cũ đã ghim | Nếu cần transfer thì dùng checkpoint đã có trước, theo design cân bằng |
| 6A | Exposure, schema, SAP và preflight, cần metadata cho phép | PASS draft | [Design](CONFIRMATORY_PREPARATION_6A.md), [Exposure](execution/master_01/exposure_audit_final.json), [prelock](execution/master_01/prelock_readiness_v2.json), [SAP](STATISTICAL_ANALYSIS_DRAFT.md) | 14 nhóm metadata. Test ảnh khác bytes trùng pixel, overlap các trục và draft guard. 0 calls | Pixel và alias lịch sử có lỗ hổng. Pretraining unknown. Cần dữ liệu độc lập, nhãn, adequacy và quyết định mới |
| 6B | Khóa test xác nhận sau GO | BLOCKED | [Gate](REVISED_GO_NO_GO.md), [amendment](MASTER_RESEARCH_AMENDMENT.md) | 0 calls | Chưa có GO, verified endpoint, specimen manifest mới, đủ cụm hoặc lock. Không có test output mới được mở |
| 7A | Cache/resume, thống kê, replay và báo cáo | PASS tooling | [Hướng dẫn](TASK7_REPLAY_AND_REPORTING.md), [stats](master/statistics.py), [Python log](execution/master_01/master_python_03.log), [UI log](execution/master_01/master_ui.log) | 28 Python, 7 JS qua. Paired bootstrap, sign flip, Holm và CI/NA thử bằng fixture. Replay 0 calls | CI và metric IFV thực để NA, không lấy synthetic sizing làm power quan sát |
| 7B | Chạy confirmatory theo lock 6B | BLOCKED | [Gate 6A](execution/master_01/prelock_readiness_v2.json) | 0 calls | Đợi GO hợp lệ và lock trước khi chạy |
| 9A | Nháp manuscript, bảng claim, tài liệu tái lập, CFP | PASS draft | [Manuscript](paper/MANUSCRIPT_DRAFT.md), [BibTeX](paper/references.bib), [Claim ledger](paper/CLAIM_TO_EVIDENCE.md), [Replication](paper/REPLICATION_PLAN.md), [Checklist](paper/SUBMISSION_READINESS.md) | Kiểm CFP chính thức và nguồn BibTeX. Không có inference cho viết paper | Confirmatory results để placeholder. Cần định dạng ACM và audit ẩn danh trước nộp |
| 9B | Paper readiness và chọn track với bằng chứng | BLOCKED | [Checklist](paper/SUBMISSION_READINESS.md) | 0 calls | Research Track là mục tiêu. Short/RENE có điều kiện về mức đóng góp và bằng chứng. Chưa quyết định chuyển track hay nộp |

Các lượt thất bại được giữ. Lượt đọc stage receipt đầu sai khóa runtime; sửa riêng hậu kiểm, replay không gọi model. Lần mô phỏng sizing đầu không serialize NumPy integer; bản `_v2` có regression test. Tổng lượt này **10 CPU, 0 GPU, 0 training**. Các lượt cache/replay không tính vào inference mới. [Manifest bàn giao](execution/master_01/delivery_manifest.json)

## Nối lại từ checkpoint này

1. Mở lại worktree `D:/laptrinhcuatao/Ekyc/versions/research-document-recovery`. Kiểm `git status --short` và HEAD. Đọc file này, [bảo toàn cuối lượt](execution/master_01/preservation_after.json) và [preflight](execution/master_01/prelock_readiness_v2.json). Không cần chạy lại intake, TASK 5 hoặc stage execute đã có. Dùng receipt cache và replay của checkpoint này.
2. Cả hai pha cá nhân đã khóa. Đọc [kết quả](IFV_RESULTS_VI.md), [gate mới](REVISED_GO_NO_GO.md) và [protocol prospective](POST_IFV_PROTOCOL_DRAFT.md); không tiếp tục chờ phiếu đã nhận hoặc sửa snapshot theo output.
3. Dùng bản niêm phong pha 2 theo [hướng dẫn replay](IFV_REVIEW_GUIDE.md). Giữ báo cáo chính và sensitivity hậu kiểm riêng; không lấy withholding làm nhãn đã phân xử.
4. Chuẩn bị independent reference, endpoint và adequacy cho claim phù hợp, rồi quyết định GO mới. Chỉ sau đó mới tạo/khóa confirmatory. A+B giữ exploratory. [Phương án](MASTER_RESEARCH_AMENDMENT.md) · [Các điều kiện 6A](CONFIRMATORY_PREPARATION_6A.md)

Nguồn checkpoint cũ gồm [báo cáo phục hồi](RECOVERY_STATE.md), [gate](REVISED_GO_NO_GO.md) và [audit](TASK5_5_AUDIT.md).

## Phần hoàn thiện thêm ngày 11/11/2026

| TASK | Việc thực sự hoàn thiện | Kiểm chứng và trạng thái còn lại |
|---|---|---|
| 6A | Validator nhận diện hai path Windows cùng file, chặn nội dung author mâu thuẫn trong một ID và trùng semantic key sau chuẩn hóa. Kiểm hash binding của draft, exposure và manifest stage với receipt | Fixture thử path alias, content conflict, file thay hash và file thiếu. Metadata exposure cũ khớp receipt. Gate giữ BLOCKED. [Binding](execution/master_01/continuation_20261111/draft_binding_verification.json) |
| 7A | Reporter giữ đủ frame đã chọn khi pha 1 partial. Snapshot, reviewer và mẫu số được đối chiếu trước join. CI cần đủ cụm từng phía, số đếm phải nguyên, sign-flip phải một vector. Score replay kiểm digest nội dung và hash config ReaderSpec | 28 bài Python liên quan đã PASS. Các ca test nhãn nằm trong bộ nhớ fixture, không có phiếu người được tạo. [Log](execution/master_01/continuation_20261111/regressions_01.log) |
| 8 | Hoàn thiện so sánh flat/source-trace trên output đã cache, không mở thêm thí nghiệm | Trùng 24/24 giải thích trường và 4/4 trường suy giảm. Cả stage-diff và graph có 3/3 hit ở M2 trên crop chủ động. Natural root-cause accuracy giữ NA. Phần so sánh đã thiết kế hoàn tất; chưa có lợi ích riêng để mở rộng thêm. [Kết quả](execution/master_01/continuation_20261111/stage_baselines.json) |
| 9 | Có nguồn ACM review, diagram và tables. Có ZIP tái lập local gồm source A/B0/B2/B3/A_flat, output development giả lập và script kiểm độc lập | Sau giải nén, tiến trình Python riêng tái hiện 660 quyết định trên 132 ca. Kiểm thay file bị từ chối. TeX source qua kiểm môi trường, brace, sáu citations và scan định danh. PDF còn BLOCKED do máy thiếu compiler. [Archive](paper/candidate_20261111_02.zip) · [ACM source](paper/main.tex) |

Các file code được sửa là [exposure](master/exposure.py), [prelock](master/prelock.py), [statistics](master/statistics.py), [IFV report](master/ifv_report.py), [stage analysis](master/stage_analysis.py) và [lock schema](master/test_lock_draft.schema.json). File thêm cho phần việc đã có gồm [regression tests](tests/test_continuation_regressions.py), [đóng gói artifact](master/replication.py), [entry point verify](paper/verify_results.py), [nguồn ACM](paper/main.tex) và ZIP trên. Các protocol draft và tài liệu kết quả đã được cập nhật tại chỗ. Danh sách hash đầy đủ nằm trong manifest lượt tiếp tục. Bản byte cũ của các file sửa được giữ trong backup local.

Hai lỗi gặp khi hoàn thiện artifact đã được sửa và giữ chứng cứ. Adapter gói thử đầu truyền thừa graph cho B2, nên candidate đầu bị chặn. Candidate thứ hai giữ chữ ký graph-free và qua replay. Kiểm nguồn TeX phát hiện lỗi escape khi ghi file, đã ghi lại đúng nguồn và kiểm lại. Compiler TeX hiện chưa có nên không tuyên bố PDF đã compile hoặc kiểm layout. [Build log đầu](execution/master_01/continuation_20261111/replication_build_01.log) · [Candidate đạt](execution/master_01/continuation_20261111/candidate_20261111_02_receipt.json) · [TeX source checks](execution/master_01/continuation_20261111/acm_source_verification.json)

### Phần còn chờ và điểm resume

- IFV được hoãn theo yêu cầu của người dùng. Natural precision, recall, FAR, adjudication và triage time tiếp tục chờ phiếu thật. Không cần người dùng đánh giá ngay để hoàn tất các sửa lỗi ở lượt này.
- TASK 6B và 7B tiếp tục chờ GO mới, claim đủ phân biệt với baseline mạnh, specimen độc lập và nhãn có provenance. Bộ lock draft cùng code kiểm hash không cấp GO.
- TASK 9 còn compile/kiểm layout khi có TeX compiler, xác minh quyền phát hành và kiểm ẩn danh cuối trước khi xuất bản. ZIP hiện là candidate cục bộ đã kiểm scorer.
- Sau khi người dùng hoàn thành pha 1, dùng importer và snapshot SHA tại [IFV_REVIEW_GUIDE](IFV_REVIEW_GUIDE.md), rồi mới mở pha 2. Sau khi có phiếu pha 2 hợp lệ, dùng reporter hiện tại. Reporter mới vẫn nhận đúng đường dẫn `output_observations.json` đã niêm phong và giữ các ca chưa chấm trong UNREVIEWED. Các thí nghiệm đã hoàn thành tiếp tục dùng cache/receipt.

Dừng tại đây vì các phần độc lập trong phạm vi còn thiếu đã được xử lý. Công việc tiếp theo phụ thuộc nhãn thật, quyết định khoa học hoặc tài nguyên TeX. Không có branch, worktree hoặc workflow mới được tạo.

## Tiếp nhận phiếu thật ngày 13/11/2026

| Task ID | Mục tiêu / dependency | Trạng thái | Files changed / artifacts | Tests thực tế / model calls | Giới hạn / bước kế tiếp |
|---|---|---|---|---|---|
| 5.5 IFV import | Nhập JSON người dùng, đối chiếu packet và SHA | PASS import, PARTIAL observations | Export gốc và snapshot dưới `local/`; [intake](execution/master_01/ifv_20261113/intake.json), [readiness](execution/master_01/ifv_20261113/phase1_readiness.json) | 35 asset phiếu gốc khớp hash; nạp/xuất lại giữ đủ 86 câu trả lời; 0 calls | 19/86 đủ schema. Không cấp gold label, readability certificate hoặc tính độc lập |
| 5.5 IFV completion | Làm rõ thông tin còn thiếu, giữ nháp đã nhập | PASS logic, visual QA BLOCKED | `task55/review_core.js`, `review_ui.js`, `review_template.html`, `review_resume.py`; [phiếu tiếp tục](local/task55_blind_review_resume_ea62dbfc37a8/index.html) | 20 Python và 10 JavaScript PASS; [logs](execution/master_01/ifv_20261113/). Công cụ browser chặn `file:`; chưa kiểm trực quan | Thêm nguồn/vị trí cho 66 ô và sửa hai mâu thuẫn đã báo, tổng 67 ô trên 29 ảnh |
| 7A / gate | Kiểm tính đủ trước join output | PASS guard, BLOCKED phase 2 | `phase1_readiness.json` | Chỉ 1/46 cặp đủ hai quan sát; hàm gate từ chối pha 1 thiếu. 0 output packet, 0 labels pha 2, 0 model calls | Không dùng một cặp hoặc phần thiếu để suy ra precision/FAR/recall; chờ export bổ sung |
| 9 manuscript | Cập nhật độ phủ nhãn thật và giới hạn | UPDATED draft | `paper/MANUSCRIPT_DRAFT.md`, `paper/main.tex`, `paper/CLAIM_TO_EVIDENCE.md` | Chỉ thêm số liệu tiếp nhận đã kiểm, chưa có confirmatory | Không thay RQ hoặc diễn giải khác biệt A/B3 là lợi ích đã chứng minh |

Phát hiện lỗi sử dụng: nút “Xuất phiếu đã đánh giá” trước đây cho phép tải phiếu
partial mà không nêu đủ rõ điều còn thiếu; lỗi từng trường cũng chưa hiện ngay
khi render/nạp lại. Bản giao diện tiếp tục hiển thị lỗi tại từng trường, cho
chuyển nhanh ảnh thiếu và phân biệt xuất hoàn chỉnh với xuất một phần. Không
thay điều kiện validator, sample, oracle hoặc checkpoint. Asset của phiếu cũ
được giữ nguyên để đối chiếu hash; bản tiếp tục dùng cùng packet/ảnh và vùng nháp riêng.

Điểm resume: mở phiếu tiếp tục ở hướng dẫn, giữ cùng mã reviewer và bổ sung
các quan sát còn thiếu. Gửi JSON mới. Importer sẽ tạo snapshot mới; chỉ khi
pha 1 đủ thông tin mới gọi `open-stage2`. Sau phiếu pha 2 thật, dùng reporter
đã có để tính hai endpoint và xem lại GO/NO-GO. Bản export partial đã nhận vẫn
được giữ làm lịch sử; không chạy lại inference hoặc gán nhãn thay người.

## Tiếp tục ngày 14/11/2026

| Mốc | Kết quả thực tế | Bằng chứng / giới hạn |
|---|---|---|
| 5.5 pha 1 cá nhân | COMPLETE, SEALED: 86/86 ô, 31 ảnh | [Receipt](execution/master_01/ifv_20261114/phase1_readiness.json). Giữ nguyên từng câu trả lời; phiếu partial cũ vẫn giữ riêng |
| 5.5 pha 2 | READY: 46 ca = 42 primary + 4 diagnostic; 0 ca thiếu quan sát | Sửa đường dẫn ảnh theo đúng thư mục người chấm. Kiểm 92 liên kết/hash, 30 ảnh được dùng. Snapshot khóa trước khi truy cập cache |
| Review usability | Hiển thị đủ chữ nguồn và dòng MRZ; sao lưu nháp; xuất đủ hoặc xuất partial có thông báo | Backend từ chối draft làm nhãn thật. Browser chặn mở `file:` nên chưa kiểm trực quan; kiểm logic và hash báo riêng |
| Kiểm hồi quy | PASS: 187 Python + 6 subtests; 12 JavaScript | [Python](execution/master_01/ifv_20261114/python_tests_final.log) · [UI](execution/master_01/ifv_20261114/ui_tests.log). Chạy fixture tạm trong `local/qa14` để giữ đúng vùng xuất của generator; các lượt lỗi cấu hình trước đó vẫn giữ log |
| Giới hạn nguồn | 12 quan sát có chi tiết cần giữ bất định; 0/10 ca C2 đạt đồng thời điều kiện đọc rõ và backup theo guard hiện có | Kiểm nhất quán từ dữ liệu đã nhập, không tự sửa MRZ, đổi loại nguồn hoặc gán lỗi OCR. Không nới guard để tăng mẫu số |
| 9A và tiến độ | Đồng bộ nháp Markdown/ACM và claim ledger; đối chiếu CFP chính thức ngày 14/11 | [Roadmap](EASE2027_ROADMAP_VI.md). Research là mục tiêu; chưa có kết quả pha 2 hoặc GO mới |

Không có inference hay training mới. Trạng thái kiểm thử và bảo toàn cuối lượt
nằm tại [completion manifest](execution/master_01/ifv_20261114/completion_manifest.json).

## Luồng kỹ thuật độc lập khi chờ pha 2 · 14/11/2026

Lượt IFV phía trên có 0 inference; lượt kỹ thuật sau đó đã chạy **hai luồng
document inference thật trên thẻ tổng hợp** tại bản ứng dụng gốc. Không dùng
phiếu IFV, không thay parser hoặc reader của worktree nghiên cứu. Đã sửa hai
lỗi tách trường, kiểm trước–sau 8/12 → 12/12 ca token tổng hợp và chạy bộ
backend/API **113 PASS**, frontend camera **15 PASS**. Có kiểm manifest 21.050
ảnh và split theo ID trong bộ backend. 16 tài sản model không đổi; 0 training.

[Chi tiết công việc độc lập](INDEPENDENT_WORK_STATUS.md) ·
[Receipt](execution/master_01/independent_20261114/completion_manifest.json).
Các lượt kiểm API đầu bị kẹt ở socketpair của event loop Windows trong môi
trường hạn chế; lượt cho phép kết nối nội bộ đã qua cả bộ kiểm. Kết quả hai
thẻ tổng hợp là smoke kỹ thuật, không bổ sung nhãn lỗi IFV hoặc metric OCR
độc lập. Natural fault precision/FAR và confirmatory tiếp tục chờ đúng đầu vào.

## Hoàn tất review và phân tích ngày 15/11/2026

| Công việc | Kết quả / artifact | Giới hạn |
|---|---|---|
| Import pha 2 | 46/46 khớp packet/snapshot; export gốc và niêm phong dưới local; [intake](execution/master_01/ifv_20261115/intake.json) | 1 tác giả, chưa adjudicate; 0 câu trả lời đổi |
| Báo cáo 7A | [Replay chính](execution/master_01/ifv_descriptive_ece01b67a2f6af39.md): pointwise A 2/0/5/19, B3 7/3/0/16; relation A 2/0/0/19, B3 2/3/0/16 | 26/42 và 21/42 có nhãn; CI không đủ cụm; 4 diagnostic bất định |
| Hậu kiểm | [Code](master/ifv_analysis.py), [analysis](execution/master_01/ifv_20261115/analysis.md): 17 cờ/15 primary, giữ nguyên labels. Withholding hậu kiểm làm 3 FP B3 biến mất | Không thay bảng chính, không tự phân xử, không kết luận A hơn B3; 12/14 cảnh báo A chưa kết luận |
| Hướng tiếp theo | [Protocol prospective](POST_IFV_PROTOCOL_DRAFT.md), [gate](REVISED_GO_NO_GO.md), roadmap/manuscript/claim ledger đã cập nhật | NO-GO cho superiority 6B/7B; tiếp tục reference validity và coverage characterization |

Lượt này có 0 inference/training mới. Mọi phiếu và log inference cũ được
bảo toàn; kiểm thử, gói tổng hợp và hash cuối lượt nằm trong
[completion manifest](execution/master_01/ifv_20261115/completion_manifest.json).

## Development và bàn giao reviewer · 16/11/2026

| Mốc | Đầu ra đã có | Giới hạn / bước tiếp |
|---|---|---|
| A development | [Kế hoạch](execution/master_01/development_20261116/variant_plan.json), [hai panel](execution/master_01/development_20261116/variant_results.md), reader/contract slices và decision digest | Thiết kế sau pilot, 0 model calls; A_dual ghép B3 field/A relation; không thay frozen A hoặc chọn reference sau output |
| Reviewer handoff | Offline ZIP R02/R03, 31 ảnh/86 mục mỗi gói; phase-2 builder buộc seal riêng của người đó và bỏ author hint | 0 người mới thực nhận; không public ZIP ảnh/raw review. Tác giả không cần lặp lại phiếu |
| Chất lượng review | Kiểm omission/output, ghi chú khi literal lệch; công cụ raw agreement/kappa/alpha có missing/constant guards | Kiểm logic không tự sửa nhãn hoặc tạo gold. Agreement thực và phân xử còn chờ phiếu độc lập |
| Đồng bộ | [Catch-up đã push](execution/master_01/development_20261116/catchup_sync.json), source ứng dụng được lưu dưới engineering; AGENTS và sync policy ghi yêu cầu cho mọi mốc | Nhánh progress công khai, main chờ PR. Không coi public development repo là supplement ẩn danh đã duyệt |

Đọc [NEXT_ACTIONS](NEXT_ACTIONS.md) để tiếp tục reference/adequacy. Kết quả kiểm thử
và bảo toàn của mốc này nằm trong
[completion manifest](execution/master_01/development_20261116/completion_manifest.json).

## Kiểm toán D10 ngày 23/11/2026

Đã nối 24/24 ảnh với manifest Smart Engines FTP. Hai workspace nguyên gói ở mức BLOCKED_RIGHTS do thiếu căn cứ quyền cho mẫu Hy Lạp (8 ca / 6 giấy tờ). Chủ dự án có thể xin xác nhận hoặc xét riêng phiên bản 37 ca / 18 giấy tờ sau kiểm quyền và lập digest mới. Hiện 0/45 được cấp, lưu phiếu mới đang chờ. GO_PREPARATORY_ONLY, NO_GO_SUPERIORITY, P5B INFEASIBLE và TASK 6B/7B blocked. [Phiếu trình chủ dự án](D10_OWNER_APPROVAL_PACKET_VI.md) · [Receipt](D10_AUDIT_VERIFICATION.json)

## C2-37 · 23/11/2026

PREPARED_TECHNICAL_37. Đã chuẩn bị và đối chiếu 2 × 37 form trên 18 ID, giữ nguyên C2-45. [Receipt kỹ thuật](human_gate/receipts/c2_37_20261123/verification.json). 0/37 được phép cấp, chưa có truth mới. GO_PREPARATORY_ONLY, NO_GO_SUPERIORITY, P5B INFEASIBLE, TASK 6B/7B BLOCKED.

# Các bước tiếp theo sau IFV cá nhân

## G14 · Hoàn tất mở rộng tính mới khoa học (EASE 2027) · 16/12/2026

`ACCEPTED — MINIMUM TARGET / ALL_15_DELIVERABLES_COMPLETE / OWNER_SUBMISSION_REVIEW_READY`. Toàn bộ thí nghiệm có thể chạy hợp lệ trên tập dữ liệu được cấp quyền (`MIDV-2020`, `MIDV-500/2019`) và 5 bộ OCR cục bộ đã hoàn tất (`10/10` + `49/49` unit tests PASS; 3 vòng phản biện đối kháng đóng sạch 100% lỗi; bản thảo ACM 9 trang đã biên dịch sạch tại [build_receipt.json](paper/g14_novelty_20261215/build_receipt.json)). Bước tiếp theo thuộc thẩm quyền chủ sở hữu: (1) rà soát bản thảo [main.tex](paper/g14_novelty_20261215/main.tex) và tuyên bố AI Use / Data Availability theo CFP EASE 2027 trước khi gỡ `RESEARCH_SUBMISSION_HOLD`; (2) đóng gói bản xác minh ẩn danh (loại trừ ảnh giấy tờ và cache cục bộ) nếu dự kiến nộp artifact; (3) tùy chọn mở rộng hướng `8.5–9.0+` ở giai đoạn sau bằng VLM trích xuất tài liệu không có confidence hoặc tập giấy tờ thực tế ngoài MIDV nếu được cấp quyền tài nguyên mới. [Master Report](novelty_expansion/NOVELTY_EXPANSION_MASTER_REPORT.md) · [Checkpoint](novelty_expansion/CONTINUATION_CHECKPOINT.md).

## SE.10 · Kiểm tra sai khác số giấy tờ · 15/12/2026

`SE10_COMPLETE / SCOPED_CONTENT_CLAIM / CAUSE_UNKNOWN`. Cả 6 ảnh hồi quy ẩn trên 4 giấy tờ đều sai theo tiêu chí khớp chính xác. Trong đó 3 ảnh khác dãy số, 1 ảnh khác chuỗi chữ và số dù giữ nguyên dãy số, 2 ảnh chỉ khác hoa/thường. Chưa có căn cứ coi hai cách viết là tương đương. Ảnh sai riêng do chuyển ngưỡng cũng khác chuỗi chữ và số dù giữ nguyên dãy số. Cả 7 chỉ có token khớp dự đoán theo phép kiểm đã định. Hai lượt chạy khớp từng byte, 12/12 kiểm thử đạt. [Kết luận](g13/extension/se_testing/SE10_RESULTS.md) · [Số liệu](g13/extension/se_testing/se10_validation.json). Dừng tại đây. Giữ SE.09 HOLD, G09 RELEASE_PENDING và RESEARCH_SUBMISSION_HOLD.

## SE.10 + External Artifact · 15/12/2026

`CLOUD_SCOPE_AND_RUNNER_READY / LOCAL_CHECKPOINT_AUDIT_REQUIRED / AGGREGATE_V2_SE08R_CLI_VERIFIED / EXTERNAL_RELEASE_PENDING`. SE10 candidate kiểm đúng 6 hidden + 1 marginal, 720 matrices reconciliation, frozen adapter replay 14 lượt, phân biệt literal content/format và token support, không claim causal binding, không OCR. [Protocol](g13/extension/se_testing/SE10_SEMANTIC_VALIDITY_20261215.md) · [Runner](g13/extension/se_testing/se10_semantic_audit.py). Artifact v2 7 file, 20 fixed + 9 feasible matched tables, 11 infeasible, JS harness 2 lượt/8 mutation rejects; Node CLI v2 cloud thật 2 lượt khớp byte và Git blobs, không public release. [Readiness](g13/extension/minimal_artifact/EXTERNAL_ARTIFACT_USABILITY_20261215.md) · [Candidate](g13/extension/minimal_artifact/candidate_v2/README.md). Chỉ Codex chạy audit local và chốt claim; Node smoke đã xác minh phần mới, không cần lặp nếu không đổi package; giữ SE09 HOLD, G09 RELEASE_PENDING, RESEARCH_SUBMISSION_HOLD. Không paper hoặc nghiên cứu mới.

## SE.09.1 · Kiểm tra cục bộ · 14/12/2026

`HOLD_PREFLIGHT_ONLY`. EasyOCR 1.7.2 và CRAFT khớp nguồn. Thiếu cả hai trọng số Latin và cả hai cấu hình đều lỗi khi nạp `fi_char.txt`. Còn 367 ứng viên theo metadata, chưa xác minh được 324 cặp độc lập. Nếu loại cả ảnh đã cache thì Latvia chỉ đủ 2/36 ID, tối đa 290/324. Dừng trước smoke OCR và khóa giao thức. Không thay model, đổi ngôn ngữ hay phân bổ lại mẫu. [Quyết định](g13/extension/se_testing/SE091_DECISION.md) · [Biên nhận](g13/extension/se_testing/se091_receipt.json). G09 RELEASE_PENDING và RESEARCH_SUBMISSION_HOLD giữ nguyên.

## SE.09 · Independent replication feasibility · 14/12/2026

`FEASIBILITY_COMPLETE / CONDITIONAL_GO_ONE_LOCAL_PREFLIGHT / HOLD_INDEPENDENT_REPLICATION_EXECUTION`. Chọn EasyOCR Latin Gen1→Gen2 theo upstream v1.7.2, khác họ PP-OCR, cùng detector CRAFT; pinned official assets chưa tải/smoke. Project từng dùng EasyOCR English nên không claim family mới; cần fresh exposure inventory. 324 ID/648 captures dự kiến từ 9 type trong MIDV-2020, ceiling 418 toàn bộ còn ngoài roster G13 (không phải verified availability); 45 dev IDs cũ, 1476 reader executions dự kiến nếu được phép chạy. [Feasibility + preflight](g13/extension/se_testing/SE09_INDEPENDENT_REPLICATION_FEASIBILITY_20261214.md) · [Receipt](g13/extension/se_testing/se09_feasibility.json). Chỉ preflight local trước, không inference trên cohort mới, không paper, không G09 release. Sửa lỗi diễn giải SE08R 197→202 ID cũ, aggregate bất biến.

## SE.08-R · Kết quả thực nghiệm · 14/12/2026

`SE08R_LOCAL_COMPLETE / GO_SCOPED_EMPIRICAL_EVIDENCE / NO_GO_FURTHER_EXPANSION`. Đóng SE.08-R. Giữ đóng góp thực nghiệm trong phạm vi hai reader và bộ dữ liệu đã đánh giá. Không mở nghiên cứu thuật toán mới trên các ca đã phơi lộ. Chưa có cặp nâng cấp độc lập để kiểm tra khả năng khái quát. [Quyết định](g13/extension/se_testing/SE08R_RESULTS.md) · [Tái lập](g13/extension/se_testing/SE08R_REPLAY.md). G09 RELEASE_PENDING và RESEARCH_SUBMISSION_HOLD giữ nguyên.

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

`HOLD_RU_ID_V1 / NO_GO_LOCAL_RECOVERY`. Đóng thử nghiệm cục bộ. Không áp dụng RU-ID-v1 hoặc nới quy tắc sau khi xem tham chiếu. Không mở rộng OCR. Giữ nguyên kết quả G13 đã khóa, G09 RELEASE_PENDING và RESEARCH_SUBMISSION_HOLD. [Kết quả](g13/extension/independent_ocr/IDENTIFIER_CONTRACT_RESULTS.md) · [Aggregate](g13/extension/independent_ocr/identifier_contract_aggregate.json).

## G13 · Identifier contract compatibility · 13/12/2026

`KEEP_NO_GO_TESTED_OCR_FALLBACK / GO_BOUNDED_CONTRACT_REPAIR / NOVELTY_UNESTABLISHED`. Xác minh 28f2f8d: 0/15 exact number recovery; không lặp OCR sweep. Audit mã nguồn phát hiện combined-domain adapter loại khoảng trắng, schema cấm khoảng trắng nội bộ, scorer giữ nguyên khoảng trắng reference; do đó 10/10 số Russian có reference chứa khoảng trắng không thể vừa exact-correct vừa qua gate cũ. Kiểm thử mô hình audit 512 cách đặt dấu cách, 511 xung đột, 3 dạng canonical được chấp nhận; không phải kết quả OCR mới. Full-frame union 2 exact Albanian + 2 relaxed Russian; crop đặc quyền 3 + 6, không phải runtime recovery. Tiếp theo chỉ sửa contract có phạm vi loại giấy tờ trên cache development, giữ endpoint gốc, báo riêng literal/canonical và đánh giá cùng endpoint. Không mở thêm OCR, holdout, dữ liệu, khảo sát hoặc viết paper/presentation. [Audit](g13/extension/independent_ocr/IDENTIFIER_CONTRACT_AUDIT_20261213.md) · [Reproduce](g13/extension/independent_ocr/identifier_contract_audit.cjs). G13 confirmatory, G09 RELEASE_PENDING và RESEARCH_SUBMISSION_HOLD giữ nguyên.

## G13 · Independent OCR · 13/12/2026 · Dừng tại quyết định khoa học

`NO_GO_TESTED_OCR_FALLBACK`. Không tích hợp fallback Tesseract. Chỉ 2 ID có số khớp chính xác trong OCR toàn ảnh mà bộ gán trường bỏ sót. Kết quả bỏ khoảng trắng trên crop Nga chỉ dùng chẩn đoán. Không mở rộng dữ liệu, không đổi scorer hoặc kết quả G13 đã khóa. [Bàn giao](g13/extension/independent_ocr/SCIENTIFIC_HANDOFF.md).

## G13 · Independent OCR · Kiểm tra kết quả local · 13/12/2026

`BLOCKED_LOCAL_OCR_ASSETS / PENDING`. Tạm dừng tại bước kiểm tra tài nguyên. Chưa đủ bằng chứng để quyết định GO hoặc NO-GO. Giữ nguyên giao thức và các mốc đối chứng. [Bàn giao](g13/extension/independent_ocr/SCIENTIFIC_HANDOFF.md)

## G13 · Independent OCR & document-number recovery · 13/12/2026

Theo yêu cầu owner: **DỪNG manuscript, presentation, ACM build và chuẩn bị nộp bài**; giữ tài liệu cũ, không giao tác vụ WP-D.2. Ưu tiên cải thiện kết quả thực nghiệm, năng lực hệ thống, novelty/gap có chứng cứ và external validity. Đã xác minh Tesseract có sẵn trong cloud, chạy 24 OCR calls trên 8 bảng chữ tổng hợp phi giấy tờ; 12 kiểm tra hình học đạt, 3/8→6/8 hỗ trợ hai literal khi dùng lựa chọn góc theo confidence (không phải accuracy G13). Hướng mới là kiểm tra 15 omission document number, tách nhận dạng/segmentation/orientation khỏi role binding bằng reader độc lập và đối chứng thông thường. Cần Codex vì ảnh development chỉ có local; chỉ dùng Tesseract đã có sẵn, không tải model hoặc dữ liệu mới, không mở holdout. [Protocol và kết quả preflight](g13/extension/independent_ocr/INDEPENDENT_OCR_RECOVERY_PROTOCOL.md) · [Code](g13/extension/independent_ocr/tesseract_preflight.py). Algorithmic novelty chưa xác lập; không tái mở hướng đã NO-GO. G09 RELEASE_PENDING và RESEARCH_SUBMISSION_HOLD giữ nguyên.

## G13 WP-D · WP-C.2 integration / current method closure · 13/12/2026

`NO_GO_FURTHER_METHOD_INVESTMENT_ON_THIS_SIGNAL / RESEARCH_SUBMISSION_HOLD`. Xác minh ba1765d; đối chiếu aggregate cùng 7 loại giấy tờ / 70 captures: PP-OCRv6 + completeness 52 đúng/1 lỗi, +extrema 62/1, dual-reader B5 21/0. Đây là tổng mô tả, không phải kiểm chứng độc lập hoặc so sánh matched-workload đã đo. Không mở thêm phương pháp trên tín hiệu hiện tại. Đã tích hợp WP-C.2 vào manuscript và C8 claim ledger, kiểm metadata tài liệu gần nhất. Tiếp theo: ACM author-review build, kiểm tra trang/citation và red-team release-safe; không chạy OCR hay mở cache holdout. `G09 RELEASE_PENDING` giữ nguyên. [Integration](g13/extension/WP_C2_INTEGRATION_AND_METHOD_DECISION_20261213.md) · [Manuscript](g13/extension/G13_RESEARCH_MANUSCRIPT_AUTHOR_DRAFT_20261213.md) · [Claim ledger](g13/extension/WP_D_CLAIM_EVIDENCE_AND_RELEASE_CHECK_20261213.md).

## G13 WP-C.2 · 13/12/2026

`NO_GO_FURTHER_METHOD_INVESTMENT_ON_THIS_SIGNAL`. Dừng đầu tư phương pháp mới trên tín hiệu này. B5 còn 0 ID lỗi trên dev30, dưới ngưỡng sàng lọc 5 ID. Chỉ ngân sách 10 ảnh khả thi cho mọi gate trên dev30, không có mức chung trên pilot20. Mục C8 của WP-D đã có [bàn giao WP-C.2](g13/extension/cross_architecture/SCIENTIFIC_HANDOFF.md). Không dùng Vintern để xác nhận độc lập hiệu ứng chuyển ngưỡng. Không mở thêm dữ liệu hay đổi kết quả G13 đã khóa. Giữ nguyên `G09 RELEASE_PENDING / RESEARCH_SUBMISSION_HOLD`.

## G13 WP-C.1 / WP-D · 13/12/2026

`NO_GO_COMPETITIVE_INDEPENDENT_CONFIRMATION_NOW / GO_BOUNDED_CACHED_ARCHITECTURE_DIAGNOSTIC / HOLD_NEW_METHOD_CLAIM`. Đã rà tài nguyên hiện hữu, ứng viên MIDV-SH chỉ ở mức catalog (chưa xác minh nguồn gốc), không tải model/data. Tái đếm VLM dev30: 15/27 wrong values có auxiliary literal support; 13 ảnh lỗi được nhận, ít nhất một có mọi wrong field được hỗ trợ, nhưng chưa biết residual sau full contract và literal/role checks. Vintern vẫn không đạt comparator cạnh tranh, không native confidence. WP-C.2 chỉ chạy diagnostic cache cũ B0–B5, không claim xác nhận ngoài. WP-D đã có bản thảo G13 author-review và claim ledger, xác minh CFP chính thức; chưa ACM build, chưa release hoặc nộp. `G09 RELEASE_PENDING / RESEARCH_SUBMISSION_HOLD` giữ nguyên. [WP-C.1](g13/extension/WP_C1_INDEPENDENT_FEASIBILITY_20261213.md) · [Manuscript](g13/extension/G13_RESEARCH_MANUSCRIPT_AUTHOR_DRAFT_20261213.md) · [Claim ledger](g13/extension/WP_D_CLAIM_EVIDENCE_AND_RELEASE_CHECK_20261213.md).

## G13 WP-A · Strong baseline & robustness · 13/12/2026

`WP_A_AGGREGATE_COMPLETE / NO_GO_NEW_ALGORITHM_ON_CURRENT_SIGNAL`. Trên 100 captures development, phép ghép logic giữa các aggregate khóa cho thấy completeness hoặc completeness+extrema làm hiệu ứng chuyển ngưỡng cũ từ 6/5 pp xuống đúng 1 pp ở hai split (cùng một capture Finnish ID có giá trị sai). Với 83 captures qua gate sau extrema (82 đúng, 1 lỗi), ngân sách nhận 80 có cận 0–1 lỗi; 90 không khả thi nếu giữ gate. Các khoảng coverage sau repair+confidence là cận từ margins, không phải replay mới. Không mở holdout, không đổi G13 confirmatory. Tiếp theo: thẩm định khả thi một đánh giá độc lập đủ quyền và đủ mạnh, đồng thời cập nhật claim ledger/manuscript; không tự mở thuật toán mới. `G09 RELEASE_PENDING / RESEARCH_SUBMISSION_HOLD` giữ nguyên. [Kết quả WP-A](g13/extension/WP_A_ROBUSTNESS_RESULTS_20261213.md) · [Audit tái lập](g13/extension/wp_a_robustness_audit.cjs).

## G13 Extension · Đóng đề xuất phương pháp gán vai trò ngày · 11/12/2026

`NO_GO_METHOD_CONVENTIONAL_SUFFICIENT` sau khi đối chứng thông thường giải đủ 22 trường và 10 ảnh mục tiêu. Bàn giao kết quả development để xem xét cùng bằng chứng G13 đã khóa. `RESEARCH_SUBMISSION_HOLD` và G09 `RELEASE_PENDING` tiếp tục áp dụng. [Bàn giao khoa học](g13/extension/role_assignment/SCIENTIFIC_HANDOFF.md)

## G13 Extension · Handoff về gán vai trò ngày · 11/12/2026

`GO_TARGETED_METHOD_DESIGN` ở phạm vi một cơ chế. Trong 52 trường bị bỏ sót có 22 trường ngày vừa có giá trị đúng vừa có nhiều ứng viên. ChatGPT rà soát bất định giữa ngày sinh và ngày hết hạn sau khi đối chiếu với cách gán vai trò theo nhãn và hình học thông thường. `RESEARCH_SUBMISSION_HOLD` và G09 `RELEASE_PENDING` tiếp tục áp dụng. [Bàn giao khoa học](g13/extension/SCIENTIFIC_HANDOFF.md)

## EASE 2027 · Work Package 2 · 11/12/2026

Hoàn tất đánh giá xác nhận trên 360 ID và 720 ảnh. Trên cùng đầu ra PP-OCRv6, ngưỡng chuyển từ RapidOCR nhận thêm 30 ảnh lỗi và 34 ảnh đúng. Chênh lệch tần suất nhận ảnh lỗi là +4,17 điểm phần trăm, với khoảng 95% từ 2,89 đến 5,45, vượt mốc thực tiễn 2 điểm đã khóa trước. `RESEARCH_SUBMISSION_HOLD` tiếp tục áp dụng trong lúc ChatGPT rà soát khoa học độc lập. [Kết quả và bàn giao](g13/CONFIRMATORY_RESULTS_20261211.md)

## EASE · Work Package 1B — scientific scope & prospective protocol · 11/12/2026

`CONDITIONAL_GO_CONFIRMATORY_PREPARATION` / `RESEARCH_SUBMISSION_HOLD`. Đối chiếu prior art xác định đóng góp là empirical extension về gate requalification, không claim thuật toán mới. Recount trên cùng target output: chuyển ngưỡng source quantile-80 thay vì chọn riêng target tạo thêm 14/11 admissions, trong đó 6/5 có lỗi (hai cách chia development). Khóa thiết kế endpoint excess admitted-error prevalence trên cùng target output, margin nghiên cứu 2 pp, kế hoạch 360 physical IDs (36/type) dựa trên precision cấp cụm, chỉ chạy sau khi xác minh quyền, acquisition, roster, ngưỡng và hashes. Không tải model mới, không huấn luyện, không khảo sát, không mở lại EAC-MT. Gói 2: Codex preflight và một confirmatory run theo protocol nếu tất cả kiểm tra đạt; dừng nếu acquisition/lineage/rights blocker. Chưa có kết quả confirmatory, chưa thay manuscript. [Scientific decision and protocol](g13/EASE_GATE_CONFIRMATORY_PROTOCOL_20261211.md).

## EASE 2027 · Work Package 1 · 11/12/2026

Đã bàn giao kết quả tái lập trên cache cho ChatGPT rà soát đóng góp, ý nghĩa thực tiễn và thiết kế xác nhận. `RESEARCH_SUBMISSION_HOLD` và `CONFIRMATORY_HOLD` tiếp tục áp dụng. [Kết quả và lệnh tái lập](g13/GATE_TRANSFER_RESULTS_20261211.md)

## G13.12 · Kiểm định EAC-MT · 10/12/2026

`NO_GO_METHOD_INCREMENT`. Đã tái lập 200 đầu ra OCR đã lưu trên 50 ID và triển khai B0–B10, EAC-MT cùng các ablation ở ngân sách 15/50 lượt review cặp. Full và B9 cùng bắt 14/18 cặp lỗi trên PP-OCRv6 và 14/21 trên RapidOCR. B6 bắt 15 cặp lỗi trên mỗi reader. Ba tương tác căn chỉnh theo vai trò và giá trị đều có 0 kích hoạt dương. Giữ B6 làm đối chứng thực nghiệm và B9 làm đối chứng lồng. Một vòng phát triển mới cần chứng minh có đủ tín hiệu vai trò trước khi tính cỡ mẫu hoặc dùng roster xác nhận. [Kết quả và bàn giao](g13/EAC_MT_RESULTS.md)

## G13.12 · Thiết kế EAC-MT v0.1 · 10/12/2026

`GO_G13_12_PROTOTYPE_INTEGRATION` / `NOVELTY_UNESTABLISHED` / `SUPERIORITY_NOT_TESTED` / `G14_HOLD`. ChatGPT đã đối chiếu closest prior art, thu hẹp claim vào role-competitive evidence trên cặp thu nhận vật lý, xác định đối chứng mạnh có spatial/context fusion và local role-aware evidence, endpoint recall cấp physical-ID tại review budget 30% (đề xuất), và tạo prototype tính pair features + fixed-budget metrics. Synthetic self-test chạy thành công; chưa có dữ liệu thực nghiệm EAC-MT. Antigravity tiếp tục graph builder, kiểm chứng GT-free và chạy cached feature pilot trên 50 ID đã dùng, sau đó thực nghiệm development theo specification. Không mở holdout, không thay manuscript, không vượt approval để tải model. [Thiết kế và handoff](g13/G13_12_EAC_MT_DESIGN.md) · [Core](g13/eac_mt_core.py).

## G13.11-E–G · Chốt baseline nghiên cứu · 10/12/2026

`GO_G13_12_NARROWED_SCOPE` cho phát triển phương pháp trên hai cấu hình modular. PP-OCRv6 đạt 128/160 trên panel chính, so với 124/160 của RapidOCR Latin v5. Fallback Cyrillic thực hiện 15 lượt OCR bổ sung trên hai panel và khôi phục 0 trường. Vintern đã chạy đủ 100 ảnh, đạt tối đa 97/160 trên panel chính sau khi chiếu đầu ra JSON về các trường yêu cầu. Giữ Vintern làm đối chứng chẩn đoán. G13.12 cần khóa endpoint theo ID và so sánh ở cùng ngân sách review với confidence, quality, disagreement, evidence-only và fusion. Đánh giá xuyên kiến trúc cần thêm comparator end-to-end đạt chuẩn. [Quyết định](g13/SCIENTIFIC_READINESS.md) · [Checkpoint](g13/QUALIFICATION_CHECKPOINT.md)

## G13.11 · Independent audit, stats correction, lineage & MRZ ablation · 08/12/2026

Đã hoàn tất G13.11-A/B/C/D và dừng đúng điểm bàn giao cho ChatGPT rà soát trước khi mở bước tiếp theo. (A) Khớp hash tuyệt đối (`40` + `60` ảnh, `160` checkpoint, `100/100` bất biến hoán vị token); cả `3/3` lỗi `wrong_value` đều nằm ở `fin_id` `id_number` do nhánh fallback khi `combined_strict` trả `missing`. (B) Sửa thống kê theo cụm ID (`DEFF = 1,69–1,76`; McNemar cấp ID `p = 0,0625`; Cochran CI `[-13,33; -1,67] pp`; `AURC = 0,187` so với `0,350` ngẫu nhiên; assurance Bayesian `96,3%` ở `N = 384` kịch bản bảo thủ). (C) Quét `314` tệp & `1.000` mẫu xác nhận đúng `192` đã phơi nhiễm / `30` dev (`0` trùng lặp) / `778` chưa chạm, duy nhất `1` mẫu `lva_passport` thiếu nhãn `number`. (D) `viz_only` vẫn đạt `73,1%` trên dev (`75,0%` cache) độc lập hoàn toàn với MRZ; cổng `viz_mrz_cross_check` nâng `combined` từ `8/60 (13,3%)` lên `14/60 (23,3%)` với `0/14` lỗi. Chưa chạy comparator mới hay confirmatory `G14`. [Tổng hợp G13.11](g13/G13_11_AUDIT_AND_ABLATIONS.md) · [Checkpoint](g13/HANDOFF.md)

## G13.10 · Signal recovery & independent dev validation · 07/12/2026

`CONDITIONAL_GO` (`GO_CORE_ONLY` technical path; chưa tích hợp manuscript). Adapter cô lập (`field_adapter.py`, đã khóa hash trước G13.10-D) nâng độ chính xác trên cache 20 ID từ `0/108` lên `85/108 (78,7%)` và khái quát hóa trên `30` ID độc lập chưa phơi nhiễm (`60` ảnh thật, `0` trùng lặp với `192` ID đã audit; còn `778` ID chưa chạm) đạt `124/160 (77,5%)` so với `1/160 (0,6%)` bản gốc (`+76,875 pp`, `6/65` hồi quy scan→photo, `5/30` ID bất đối xứng scan-đúng/photo-sai). Cổng đơn cho thấy blind spot rõ (`quality` `20/59 = 33,9%`, `confidence` `2/19 = 10,5%`, `AURC = 0,187`, `schema` `1/40 = 2,5%`), nhưng `combined` chỉ đạt `8/60 (13,3%)` (dưới mức mục tiêu `15,0%`), `same_wrong = 0/80` và thiếu comparator kiến trúc thứ hai (`C3 = UNSUPPORTED`). Oracle GT-quad cho chuyển trạng thái hai chiều `+2 / -5` và `1` ca harmful `combined` mới (`1/12`). Bước tiếp theo trước `G14`: chủ dự án chốt (1) chấp nhận phạm vi `GO_CORE_ONLY` bỏ `C3` hay bổ sung một reader đa ngôn ngữ tương thích trên cùng panel `30` ID, (2) khóa operating point cho `combined`/`schema`/`confidence`, rồi (3) khóa split `N >= 384` từ `778` ID chưa chạm trước mọi lượt suy luận holdout. [Kết quả G13.10](g13/G13_10_RESULTS.md) · [Checkpoint](g13/HANDOFF.md)

## G13 · Paired capture pilot · 07/12/2026

`NO_GO_INSUFFICIENT_SIGNAL` cho đánh giá xác nhận với cấu hình đã thử. Pilot MIDV-2020 có 20 ID, 40 ảnh và 54 cặp trường. Modular đạt 0/54 ở cả hai phương thức và combined coverage 0/40. Vintern đạt 1/54 trên scan và 0/54 trên photo với matched schema coverage 0/40. Bước phát triển có căn cứ là kiểm khả năng gán trường của parser tương thích với tài liệu trước khi dùng số đếm mới để thiết kế confirmatory study. [Kết quả G13](g13/RESULTS.md) · [Checkpoint](g13/HANDOFF.md)

## G11 · Bàn giao bản author-review v01 · 07/12/2026

Tác giả có thể rà PDF local v01 dựa vào báo cáo 10 trang và receipt gắn revision. Bản tái lập synthetic-only đã có kiểm kê. Việc gửi supplement cần quyết định đúng phiên bản, phạm vi phát hành và cách giữ thông báo quyền trong luồng ẩn danh. `G09 RELEASE_PENDING`; các cổng khoa học hiện hành giữ nguyên. Nhánh G12 đã đóng. [PDF và giới hạn](paper/g11_author_review_20261207/VERIFICATION_VI.md) · [Phụ thuộc tái lập và quyền](paper/g11_author_review_20261207/REPRODUCIBILITY_INVENTORY_VI.md)

## G12-R4.5 · Pilot Docling đã đóng · 07/12/2026

Đã hoàn tất acquisition, kiểm archive, giao thức khóa trước và pilot trên saved OCR. Nhánh Docling không còn tác vụ thực thi. Kết quả là ví dụ chẩn đoán trên một fictional identity, với giới hạn sàn ở endpoint số giấy tờ và thiếu native KIE độc lập. Kết luận này không mở Paper B hoặc thay đổi các cổng nghiên cứu và phát hành. [Quyết định và receipt](g12_r4/DOCLING_PILOT_RESULTS_20261207.md)

## G12-R4 · Đóng nhánh xác nhận tại cổng dữ liệu · 07/12/2026

Chỉ mở lại khi có một subset ảnh đủ quyền, ghép chính xác với ground truth và lineage, có chi phí lấy mẫu rõ. Khi đó có thể tự tạo token/hộp bằng pipeline native và khóa paired protocol trước khi xem output. Không cần archive OCR phát hành sẵn. Với câu hỏi benchmark, phương án test cố định và arm cùng kích thước đã dựng trên metadata. Chỉ cân nhắc fit sau khi support, mức hiệu ứng cần phân biệt, quyền và dự toán throughput đủ. Hướng benchmark được giữ ngoài Paper B. [Kết quả và điều kiện mở](g12_r4/TARGETED_RESOLUTION_20261207.md)

## G12-R4 · Điều kiện cho xác nhận sau kiểm split · 07/12/2026

Đợt tiếp tục đã kiểm phương án giữ test DocXPand và purge nguồn chồng lấn, đồng thời loại preview EST và bộ báo cáo OCR đã tinh chỉnh khỏi đường xác nhận. Chỉ mở R4.4 sau khi có một gói ghép đủ token, hộp, map frame, trường chuẩn và lineage. [Kết quả và điều kiện tiếp tục](g12_r4/CONTINUATION_20261207.md)

Chỉ mở thực nghiệm khi có panel đủ quyền, ground truth KIE cùng trường và precision, đầu ra token/hộp ghép được và phép đổi frame đã kiểm. Tách theo UUID và scene trước xem điểm. Với DocXPand, so trước với phương án purge đã định lượng hoặc một split group có kích thước khác. Kết quả kiểm release không đổi RQ1–RQ3 và chưa đủ đưa vào G11. [Cổng dữ liệu và lệnh đã chạy](g12_r4/INDEPENDENT_EVIDENCE_GATE.md) · [Trạng thái chạy tiếp](g12_r4/RUN_STATE.json)

## G12-R3 · Điều kiện mở đánh giá độc lập · 07/12/2026

Tiếp tục phép kiểm hình học khi có kho đầu ra đủ quyền, liên kết được hai hệ tọa độ và cùng truth trường, có layout và ID độc lập với V3/V4. Phép kiểm tiếp theo là đổi hộp trên token cố định và đối chiếu với phép thử 2×2, sau khi khóa endpoint và ngân sách. Phiên bản ưu tiên theo bất đồng parser đã bị loại vì không tăng phát hiện lỗi ở ngân sách chính. [Quyết định và cách tái lập](g12_r3/VALIDATION_VI.md) · [Trạng thái bàn giao](g12_r3/VALIDATION_STATE.md)

## G12-R2 · Điều kiện mở lại kiểm chứng tính mới · 07/12/2026

Mốc R2 đã đối chiếu dữ liệu do bên ngoài phát hành và bác bỏ giả thuyết đảo thứ tự trên hai frame đã kiểm. Chỉ mở lại C khi có gói đầu ra eKYC lưu sẵn, đủ quyền, có hai arm trên cùng trường nguồn native và có căn cứ độc lập cho hai cách hiểu hợp lệ. Khi đó đối chiếu ngay với scorer gốc và cận ghép trên cùng frame. Chưa cần thêm phiếu, chữ ký hoặc một lần chạy reader. [Điều kiện và số liệu](g12_r2/FINDINGS_VI.md) · [Checkpoint](g12_r2/STATE.md)

## G12-R1 · Nguồn bằng chứng độc lập cho cùng estimand · 06/12/2026

Tìm một paired development case có bằng chứng độc lập cho thấy eligibility của trường nguồn hoặc precision thực sự chưa quyết định, cùng điều kiện reuse rõ. Kiểm frame cố định, giao eligibility và phạm vi riêng từng arm trên cùng output. Phép tính exact, cận G11 dev và nguồn ngoại miền đã có receipt. Chờ case phù hợp trước khi khóa external protocol. [Bước tiếp tục và lệnh tái lập](g12_raven/NEXT_ACTIONS.md)

## G11 · Quyết định Research Track sau benchmark kiểm soát · 06/12/2026

Đọc bản G11 đã xác minh cùng kết quả parity, bảng sai khác theo họ lỗi và các giới hạn U1–U3. Mốc hiện tại vẫn `RESEARCH_SUBMISSION_HOLD`. Nếu cần claim về hiệu quả tự nhiên, điều kiện tối thiểu là một panel có quyền và không trùng, tương thích đúng trường/precision, có truth nguồn độc lập và đầu ra reader ghép cặp. Nếu mục tiêu chỉ là bài chẩn đoán có phạm vi hẹp, cần tác giả quyết định ý nghĩa tăng thêm dựa trên kết quả hiện có và xử lý quyền truy cập supplement ẩn danh trước quyết định nộp. Không mở lại phiếu, phân xử hoặc phê duyệt reference cho C2-37 chỉ để tiếp tục workflow. [Kết quả và receipt](experiments/g11_20261206/RESULTS.md)

## Kiểm delta và bản PDF sửa đổi · 05/12/2026

Delta P0.1–P0.2 và C1–C7 đã kiểm trên revision bb87e88. Bản ẩn danh local có 9 trang, nội dung ở tr. 1–8, tr. 9 chỉ có tài liệu tham khảo. Tiêu đề, abstract, ba RQ và bốn bảng định lượng giữ nguyên. Công việc kỹ thuật của đợt này đã hoàn tất. Tác giả đọc bản mới và quyết định riêng về đóng góp, track và việc nộp. Giữ RESEARCH_SUBMISSION_HOLD, NOT_SUBMISSION_READY, NOVELTY_NOT_ESTABLISHED và các điều kiện quyền đang chờ. [Báo cáo delta và PDF receipt](paper/EASE_2027_FINAL_DELTA_VERIFICATION_20261205.md)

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

## EASE 2027 · Sau G05 v2 · 02/12/2026

Tiếp tục RQ1–RQ3 trên [G05 v2](paper/B_MANUSCRIPT_G05_V2_20261202.md). Đã hoàn thành đối chiếu sáu nguồn toàn văn có mục tiêu. Giữ giới hạn novelty và chuẩn bị bản ẩn danh G10, kiểm tham chiếu và Data Availability, dùng lại gói G09 đã xác minh kỹ thuật khi đủ điều kiện release. Rà C2 31/31 đã được đối chiếu nội bộ, giữ UNKNOWN và căn cứ còn thiếu. Không có reference mới cần ký cho manuscript hiện hành. [Audit phương pháp gần](paper/G04_NEAREST_METHODS_AUDIT_20261202_VI.md)

## EASE 2027 Research Paper · Đường găng hiện hành · 02/12/2026

1. Hoàn thiện claim RQ1–RQ3 trong phạm vi G05 đã đối chiếu. Dùng hàng control D4, summary P5B và audit G04.5. Hoàn thiện so sánh phương pháp gần nhất, threats, gói tái lập và build ẩn danh trước khi chốt bản nộp.
2. Trong grant C2 hiện có, chỉ ghi trường bất đồng, căn cứ thực có, bằng chứng thiếu và UNKNOWN trên 31 ca. Bảng này phục vụ nội bộ và không chặn manuscript.
3. Giữ journal và checkpoint khởi tạo. Các bước tạo candidate, REVIEW_PROPOSED, ADJUDICATED và OWNER_APPROVED là DEFERRED / NOT_REQUIRED_FOR_CURRENT_MANUSCRIPT. Chỉ trình mở lại khi nêu được claim/RQ thiết yếu, khoảng trống chứng cứ và tương thích frozen comparator.

Các mục Human Gate bên dưới là lịch sử theo từng lần cập nhật. [Rà phạm vi và nguồn bằng chứng](paper/G05_MANUSCRIPT_SCOPE_AUDIT_20261202_VI.md)

## Human Gate · Rà căn cứ C2 sau checkpoint khởi tạo · 02/12/2026

Checkpoint ban đầu đã xác nhận và replay. ADJUDICATOR lưu kết quả rà C2 theo số queue và nêu căn cứ còn thiếu. Organizer chỉ dựng candidate khi có hồ sơ đủ quyền và căn cứ. R02/R03, adjudicator và OWNER-REFERENCE ký theo từng candidate đáp ứng điều kiện. [Biên nhận](human_gate/receipts/authority_prep_20261129/reference_production_initial_checkpoint_20261202.json)

## Human Gate · Rà căn cứ C2 và chuẩn bị điều kiện registry · 02/12/2026

IFV đã đủ 28 quyết định xác minh. Nếu đã rà C2, lưu ghi chú hiện có vào hồ sơ organizer để đối chiếu. Với ca thiếu căn cứ, adjudicator nêu rõ tài liệu cần bổ sung trước khi chuẩn bị quyết định C2 chính thức. Chỉ chốt journal checkpoint sau replay journal production thật. Việc ký reference theo candidate phụ thuộc chứng cứ và quyền. [Biên nhận](human_gate/receipts/authority_prep_20261129/ifv_round1_completed_c2_access_verified_20261202.json)

## Human Gate · Hoàn tất buổi ký IFV và cấp quyền C2 · 02/12/2026

ADJUDICATOR tiếp tục từng ca IFV bằng grant hiện hành. Grant chờ chữ ký OWNER-CLOSURE. Chỉ mở bảng C2 tại máy organizer sau khi grant hợp lệ và ghi nhận điểm cần đối chiếu trước khi chuẩn bị quyết định chính thức. Reference registry chờ journal production và xác nhận checkpoint riêng. [Biên nhận](human_gate/receipts/authority_prep_20261129/c2_scope_and_registry_protocol_20261202.json)

## Human Gate · Tiếp tục 27 ca IFV còn lại · 02/12/2026

Dùng grant gắn khóa ADJUDICATOR mới. Sau mỗi ca, lưu đúng tệp quyết định đã ký và tệp lý do. Organizer xác minh từng cặp trước khi ghi nhận. Grant C2-37 dùng phạm vi riêng, đang chờ rà 31 ca. [Biên nhận](human_gate/receipts/authority_prep_20261129/ifv_replacement_grant_first_verified_decision_20261202.json)

## Human Gate · Ký grant IFV gắn khóa mới · 02/12/2026

Khóa thay thế đã chỉ định. OWNER-CLOSURE ký grant mới, organizer xác minh 28 ca. ADJUDICATOR dùng khóa mới và có thể nối lại ca 02 với tệp lý do đã lưu. Grant cũ giữ trong hồ sơ lịch sử. [Biên nhận](human_gate/receipts/authority_prep_20261129/ifv_adjudicator_rotation_activation_20261202.json)

## Human Gate · Xác nhận khóa ADJUDICATOR mới · 02/12/2026

Chủ dự án đối chiếu fingerprint khóa thay thế với người phân xử. Organizer chỉ định khóa mới sau xác nhận, sau đó chủ dự án ký grant mới cho 28 ca IFV. Người phân xử dùng phần lý do đã lưu để ký tiếp. [Biên nhận](human_gate/receipts/authority_prep_20261129/ifv_adjudicator_rotation_draft_20261202.json)

## Human Gate · Phân xử IFV và duyệt phạm vi C2 · 02/12/2026

ADJUDICATOR có thể tự xem và ký từng quyết định IFV theo grant hiện tại. Organizer kiểm envelope cùng rationale trước khi ghi nhận. Chờ chủ dự án duyệt phạm vi 31 ca C2 và ký grant C2 riêng trước khi giao. Protocol approval, journal checkpoint và quyết định reference vẫn là các bước riêng. [Biên nhận](human_gate/receipts/authority_prep_20261129/c2_signed_batches_and_ifv_custody_20261202.json)

## Human Gate · Đối chiếu custody trước khi giao IFV · 02/12/2026

Xác minh lại người kiểm soát khóa R02, R03 và ADJUDICATOR qua kênh xác thực trước khi giao gói IFV đã dựng lại. Kiểm người nhận, tình trạng thu hồi và hạn của grant (11:51:33 ngày 16/12/2026 giờ Bangkok). Nếu đủ điều kiện, organizer chuyển một ZIP đã kiểm SHA-256 và fingerprint, adjudicator tự ký và trả từng envelope kèm tệp căn cứ đúng byte. Chỉ ghi nhận quyết định sau khi xác minh scope, thời gian ký, packet và rationale. [Biên nhận](human_gate/receipts/authority_prep_20261129/ifv_readiness_recovery_20261202.json)

## Human Gate · Giao gói IFV đã xác minh · 02/12/2026

Chủ dự án gửi một ZIP qua kênh riêng đã xác thực, cùng SHA-256 và fingerprint OWNER-CLOSURE để người phân xử đối chiếu. Người nhận giải nén và làm theo 00_DOC_TOI_TRUOC.txt, sau đó trả lại từng quyết định đã ký cùng tệp căn cứ đúng byte. [Biên nhận](human_gate/receipts/authority_prep_20261129/ifv_access_release_package_20261202.json)

## Human Gate · Ký grant IFV và hai batch C2 · 01/12/2026

Chủ dự án rà phạm vi quyền của 28 ca IFV và ký grant riêng. Organizer kiểm chữ ký, quyền, đúng người nhận và hiệu lực trước khi giao. R02/R03 nhận đúng ZIP và mỗi người ký một envelope. Chỉ đối chiếu ca C2 bất đồng hoặc UNKNOWN sau khi cả hai batch hợp lệ. Xem hai hồ sơ protocol approval và checkpoint trước khi quyết định registry. [Biên nhận](human_gate/receipts/authority_prep_20261129/adjudication_and_batch_handoff_20261201.json)

## Human Gate · Ký batch và chuẩn bị quyền phân xử · 01/12/2026

R02/R03 mỗi người ký một batch 37 ca bằng khóa hiện có. Organizer xác minh hai batch, sau đó xác định ca C2 bất đồng/uncertainty. Song song chủ dự án có thể rà 28 ca IFV bất đồng/uncertainty và hồ sơ quyền riêng. Khi cả hai hồ sơ có phạm vi, chủ dự án duyệt và ký grant riêng cho mỗi luồng trước khi giao. Protocol approval cho reference registry và journal checkpoint cần hồ sơ thật và quyết định riêng. [Trình tự và trạng thái](human_gate/receipts/authority_prep_20261129/production_designation_ifv_g03_5b_20261201.json)

## Human Gate · Chỉ định Production Authority · 01/12/2026

Chủ dự án đối chiếu fingerprint qua kênh xác thực và xác nhận tính độc lập, xung đột lợi ích của người phân xử. Duyệt và chỉ định năm slot từ roster draft local. Mốc này chỉ định khóa cho IFV/G03.5B. Hồ sơ phê duyệt protocol và checkpoint của reference registry vẫn là điều kiện riêng. Sau chỉ định, organizer kiểm IFV closure theo trust và chuẩn bị draft R02/R03 cho từng người tự ký. Quyền phân xử nói riêng theo từng luồng và phạm vi được phê duyệt. D10 và amendment đã ký. [Checklist chỉ định và cấp quyền](HUMAN_GATE_OFFLINE_CHECKLIST_VI.md)

## Human Gate · Thao tác tiếp theo · 30/11/2026

Chủ dự án đọc và ký amendment giao nhận bằng OWNER-CLOSURE. Duyệt gộp nơi lưu, áp dụng ACL thật, sao nguyên byte rồi xử lý hai bản intake cũ sau khi khớp SHA-256. Dừng truy tìm ZIP lịch sử và tin nhắn. Song song gửi toolkit sạch để thu ba public registration R02, R03 và ADJUDICATOR cùng fingerprint đã xác nhận. Organizer hoàn thiện chứng cứ bảo vệ và ngày hiệu lực thực tế trước khi đưa bản D10 v2 cho owner ký. Khi đủ năm public registration, trình roster để owner chỉ định trust. [Lệnh ký, phương án ACL và hướng dẫn theo vai trò](C2_37_DELIVERY_AMENDMENT_AND_AUTHORITY_20261130_VI.md)

## Human Gate · Những việc còn cần người xác nhận · 30/11/2026

Chủ dự án duyệt nơi lưu và phương án thử ACL, xác định ngày hiệu lực rồi ký D10 sau kiểm chứng. Cần hai ZIP đã giao và chứng cứ giao nhận riêng, xác nhận cơ chế backup và tình trạng nháp của từng reviewer. R02/R03 và adjudicator gửi đăng ký khóa công khai và xác nhận fingerprint. Sau chỉ định trust, organizer xác minh envelope IFV đã ký, chuẩn bị quyền phân xử IFV theo phạm vi và draft G03.5B cho hai reviewer ký trên phiếu hiện có. [Hướng dẫn thực hiện](HUMAN_GATE_HANDOFF_20261130_VI.md)


## C2-37 · Chốt bằng chứng giao nhận và triển khai lưu giữ · 30/11/2026

Đã ghi tên gói, ngày và kênh theo xác nhận của chủ dự án. Cần bản ZIP đã gửi và bằng chứng giao nhận giới hạn ở từng tệp để đối chiếu SHA-256. Cần chỉ định nơi lưu thực tế, kiểm quyền Windows của thư mục và phiếu, xác minh backup và quy trình rút phiếu. Tính hạn 12 tháng từ ngày quyết định có hiệu lực sau khi ngày đó được ghi nhận. [Hồ sơ D10](C2_37_D10_VI.md)


## C2-37 · Việc còn cần chủ dự án xác nhận · 30/11/2026

Đã ghi quyết định D10 của chủ dự án về dùng hai lần nộp hiện có và công bố nội dung tổng hợp đã khử định danh. Cần xác nhận dấu vết giao gói theo từng assessor, người được xem phiếu gốc, nơi và hạn lưu, người xử lý yêu cầu rút phiếu. Organizer đối chiếu hash của gói thực tế với hồ sơ local và hoàn thiện record quyền trước khi đưa phiếu vào phân tích nội bộ. Xác thực proposal, phân xử và duyệt reference theo các bước có thẩm quyền riêng. [Chi tiết phạm vi](C2_37_D10_VI.md)

## C2-37 · Phiếu R02 ngày 30/11/2026

Đã xác thực cấu trúc và liên kết bằng chứng của cả hai lần nộp C2-37. Bước tiếp theo là chốt D10 theo phiên bản gói thực tế và phạm vi lưu phản hồi, rồi xác thực thẩm quyền và proposal trước khi đối chiếu nội dung theo từng ca. 37 ca vẫn thuộc panel 18 giấy tờ. [Biên nhận R02](human_gate/receipts/c2_37_20261123/r02_return_20261130.json)

## C2-37 · Phiếu R03 ngày 28/11/2026

Đã kiểm tra đủ 37/37 ca R03. Bản JSON gốc ở vị trí người dùng cung cấp.
Để đưa phiếu vào quy trình nghiên cứu, organizer cần ghi quyết định D10 về
quyền tiếp cận và lưu phiếu theo đúng phiên bản đã dùng, kể cả chức năng lưu
nháp của giao diện cập nhật. Bước xác thực proposal cần người chấm được chỉ
định và thẩm quyền registry. Khi có đủ hai đánh giá hợp lệ, tiếp tục đối
chiếu từng ca trước phân xử theo protocol của panel. [Biên nhận](human_gate/receipts/c2_37_20261123/r03_return_20261128.json)
· [D10](C2_37_D10_VI.md) · [Protocol](C2_37_ANALYSIS_PROTOCOL_VI.md)

## C2-45 · Hồ sơ kiểm chứng con người ngày 22/11/2026

Chủ dự án hoàn tất D10 theo năm tập artifact, chỉ định authority và ký payload Round 1. Đã chuẩn bị hai workspace riêng cho 45 candidate/24 ID. Có 0 gói được phép cấp cho assessors, 0 proposal thực và 0 reference được duyệt. Sau khi đủ quyền, R02/R03 khai exposure và nộp từng ca. [Kết quả và hồ sơ bàn giao](C2_45_HUMAN_EVIDENCE_GATE_VI.md)

## Sau P6 · 22/11/2026

D1–D3 đã quyết định. Đã xác minh nguồn và vùng của 110 candidate/40 ID. Ưu tiên xử lý quyền và đối chiếu nội dung của 45 candidate/24 ID có biến đổi phù hợp về hình học. Với 65 candidate còn lại, cần tìm biến đổi lịch sử bổ sung đạt tiêu chí. Đầu vào cho bước con người là ảnh/crop đã gắn hash, hai đề xuất độc lập theo từng candidate, phân xử có căn cứ và D10. Đóng dấu Round 1 cần authority round_owner và chữ ký thực. [Kết quả và điều kiện chuyển nhóm](C2_QUALIFICATION_VI.md) · [Round 1](ROUND1_CLOSURE_20261122_VI.md)

## Sau P5B · 21/11/2026

Ưu tiên mô tả các chuyển tiếp mà D4 cho phép, số cảnh báo rút và số lỗi có nhãn bị hoãn theo loại nguồn. Giữ GO_PREPARATORY_ONLY và NO_GO_SUPERIORITY. Quyền dữ liệu, reference, truth và tỷ lệ can thiệp thực sự chạm nguồn vẫn đang mở. [Quyết định P5B](P5B_STATISTICAL_CALIBRATION_VI.md)

## Sau mô phỏng P5 · 21/11/2026

Dừng trước prospective. Ưu tiên so sánh một phương án hiệu chỉnh suy luận cho sensitivity và trường hợp coverage hằng trong bản amendment riêng, rồi kiểm hiệu chuẩn trên seed giữ riêng. Quyết định này cần đọc cùng phần quyền, truth, ngân sách và nhật ký quyết định v3. [Mô phỏng P5 và quy tắc dừng](P5_STATISTICAL_FEASIBILITY_VI.md)

## Sau checklist P0–P4 ngày 21/11/2026

Protocol v3 đã có quyết định thiết kế và trần ngân sách. Việc còn mở là ghi nhận quyết định D1–D3, hoàn thiện quyền và exposure cho đúng phiên bản dữ liệu, kiểm khả năng đạt độ chính xác trong các trần, rồi trình quyết định có mở prospective hay không. Chủ dự án đã yêu cầu chưa chạy. [Checklist và bằng chứng](CHECKLIST_P0_P4_20261121.md)

## Sau audit P2 · 21/11/2026

1. Chốt phạm vi Round 1, người có quyền phân xử và quy tắc xử lý bất đồng. Tiêu chí đạt là D1–D3 có quyết định được ghi nhận, ràng buộc đúng các snapshot đã nhận.
2. Xác minh nguồn trên những giấy tờ đã liên kết được ảnh. Mỗi cặp muốn đưa vào C2 cần có hồ sơ ảnh trước/sau, định danh hai vùng, khả năng đọc, precision, quyền sử dụng và quyết định về reference. Báo số cặp đủ cả tám điều kiện và lý do cho các cặp còn lại.
3. Chốt thiết kế prospective sau khi biết số cụm có quyền và có truth. Tiêu chí đạt là D4–D12 có quyết định về contrast, endpoint, floors, margin, cỡ mẫu, ngân sách, xử lý exposure và giới hạn claim. [Kết quả và blocker P2](P2_AUDIT_VI.md)

## Mốc khảo sát và kế hoạch trước P2 · 20/11/2026

Khảo sát đã thu đủ hai pha của tác giả, R02 và R03. Danh sách bất đồng đã được lập để chờ chủ dự án chốt vòng, người phân xử và quy tắc phân xử theo D1–D3. Trong 22 ca chính mà R02 và R03 cùng có kết luận lỗi hoặc không lỗi về giá trị OCR, một ca có kết luận đối nghịch. [Kết quả khảo sát](R03_PHASE2_REVIEW_INTAKE_20261120.md)

Đọc [bản bàn giao tổng thể](../../PROJECT_HANDOFF_20261120_VI.md) trước khi
tiếp nhận. D4 P1 đã được triển khai và full Evidence Contract suite đạt 579
tests + 6 subtests. Kết quả chỉ là constructed development và replay lịch sử;
NO_GO_SUPERIORITY vẫn còn.

Việc tiếp theo không phụ thuộc phiếu mới: (1) review adapter và counterexamples
D4; (2) hoàn thiện pixel/near-duplicate/lineage audit trên assets được phép;
(3) làm rõ PASS/FAIL/UNKNOWN cho C2; (4) cập nhật novelty matrix bằng nguồn sơ
cấp; (5) hoàn thiện threats, reproducibility và release-rights checklist.
Không chọn prospective cohort, tạo approved reference hay kết luận superiority
trước khi các điều kiện protocol/authority/rights được ghi nhận. R03 và các mục
human gate tiếp tục theo trạng thái thực nhận, không thay bằng test kỹ thuật.

Danh sách phụ thuộc và thứ tự rộng hơn nằm trong bản bàn giao tổng thể. Các mốc
cũ bên dưới được giữ nguyên như nhật ký lịch sử.

Ưu tiên sau **[intake R02 pha 2 ngày 17/11](R02_PHASE2_REVIEW_INTAKE_20261117.md)**:

1. R02 đã hoàn tất 86/86 pha 1 và 46/46 pha 2; không gửi lại ZIP hay yêu cầu
   làm lại toàn phiếu. Raw, role correction và báo cáo tác giả giữ nguyên.
2. Tiếp tục nhận pha 1 R03, khóa snapshot rồi cấp pha 2 riêng. Không gửi bảng
   bất đồng/đáp án/báo cáo R02 cho người đang chấm độc lập. Pha 2 hiện có
   tác giả + 1 external; chưa có đối chiếu giữa hai external.
3. Round 1 OPEN: chỉ đóng khi thành phần/cutoff và authority được quyết định
   rõ. Giữ 1 bất đồng binary pointwise và các khác biệt validity/uncertainty
   để phân xử sau khóa vòng; không tự đổi đáp án hoặc lấy đa số làm gold.
4. Theo [D1–D12](B_OWNER_DECISIONS_20261117.md), tiếp tục reference/lineage/
   rights, contrast/comparator và prospective design/sizing. R02 không tự
   giải quyết C2 (0/9 binary), 3 ID primary hoặc superiority: A còn FN=5/9
   theo riêng panel R02. Không mở TASK 6B/7B hoặc chạy lại model để tăng n.

Mốc này **432 tests + 6 subtests PASS**, 3.645 tệp cũ không đổi; code, aggregate
và receipt được đồng bộ main. Các kế hoạch/bảng bên dưới là lịch sử trước
lần nhận R02 pha 2; trạng thái chờ R02 trong đó đã được thay bằng DONE ở trên.

Ưu tiên hiện tại **17/11**, sau [mốc continuation](B_CONTINUATION_REPORT_20261117.md):
tooling chuẩn bị đã qua **411 tests + 6 subtests**. Không cần làm lại phiếu cá
nhân, rebuild ZIP cũ hoặc chạy lại pilot để tạo số mẫu mới. Tiếp tục theo
[protocol v2](B_PROSPECTIVE_PROTOCOL_DRAFT_v2_20261117.md) và
[bảng quyết định D1–D12](B_OWNER_DECISIONS_20261117.md): nhận JSON thật/cutoff rõ,
chỉ định authority/phân xử; chốt contrast/endpoint/floors/margin, design/budget,
rights và exposure trước cohort. Comparator asserted mới có đặc tả; lineage
pixel/near-duplicate và novelty vẫn cần hoàn thiện theo claim đã chọn.
R02 pha 2/R03 còn chờ; Round 1 OPEN. 384 sizing scenarios không phải final N;
0 production approvals, 0/1.100 C2 candidates eligible. Scientific NO-GO giữ nguyên.
Các đoạn/bảng cũ dưới đây là tiến độ tại thời điểm được ghi.

Ưu tiên hiện tại sau [B v2 ngày 16/11](B_ORACLE_RELIABILITY_20261116.md):
P0/P1/P2 đã hoàn tất, không cần chạy lại pilot hoặc huấn luyện để bù reference
còn thiếu. Theo [protocol mới](B_PROSPECTIVE_PROTOCOL_DRAFT.md), tiếp tục hoàn thiện
lineage/exposure corpus, semantic mapping và panel C2 có backup được xác minh;
chốt contrast, sizing/budget trước cohort mới. Reference approval và scientific
GO cần chủ dự án/người có thẩm quyền. Round 1 vẫn OPEN; nhận R02 pha 2/R03 khi có,
giữ phiếu/ZIP cũ và báo agreement trước phân xử. Chưa có B PDF hoặc submission.

Mốc tiếp nhận R02 16/11: **pha 1 86/86 đã nhập**, đã tính agreement trước phân
xử và tạo [ZIP pha 2 riêng 46 ca](R02_REVIEW_INTAKE_20261116.md). Gửi cho đúng R02,
nhận JSON pha 2; tiếp tục thu pha 1 R03 rồi mới cấp gói riêng. Có 19 bất đồng
semantic key/86 mục (κ=0,0239), cần kiểm hướng dẫn và phân xử sau khi khóa các
đánh giá độc lập. Không gửi bảng bất đồng hoặc đáp án tác giả cùng ZIP.

Mốc mới: [readiness audit](READINESS_ANALYSIS_20261116.md) đã giải thích A/flat,
tái hiện 2 lỗi parser bằng before/fix/revert trên 118 ca và lập
[evidence map](METHODS_EVIDENCE_MAP_20261116.md). Bước tiếp theo ngoài review là
khóa đóng góp hẹp, kiểm dữ liệu ngoài renderer, thiết kế so sánh sinh test/triage
cùng thông tin và ngân sách, rồi sizing cohort mới. Bản thảo Emerging là phương
án song song với mục tiêu Research; không train thêm để thay kết quả pilot.

Cập nhật 16/11/2026. **DONE: pha 1 86/86 ô, pha 2 46/46 ca; 7A đã nhập,
replay và xuất phân tích mô tả.** Không còn chờ phiếu đối chiếu hiện tại.
[Trạng thái](IFV_REVIEW_STATUS.md) · [Kết quả](IFV_RESULTS_VI.md)

| Thứ tự | Việc triển khai | Đầu vào / tiêu chí kết thúc |
|---|---|---|
| 1 — DONE | Nhập pha 2, khóa export và replay hai endpoint | Giữ nguyên 46 câu trả lời; 26/42 nhãn pointwise, 21/42 nhãn relation; 0 model calls |
| 2 — DONE | Hậu kiểm mẫu số, source guards và nhất quán | 17 cờ literal/15 primary; báo riêng độ nhạy, cảnh báo chưa kết luận và C2. Không sửa bảng chính |
| 3 — DONE quyết định pilot | Rà superiority và claim ledger | Giữ NO-GO 6B/7B; A_flat trùng A, lợi ích FAR không vững qua sensitivity, pointwise sensitivity/coverage của A thấp hơn B3 |
| 4 — DONE ba mốc development | [Biến thể trên pilot cũ](A_DEVELOPMENT_20261116.md), [reference controls](REFERENCE_CONTROLS_20261116.md), [readiness audit](READINESS_ANALYSIS_20261116.md) | Thêm phân tích 255 cấu hình/164 control, 118 ca parser actual trên 5 phiên bản; 2 lỗi lịch sử được cô lập. 260 Python + 6 subtests qua. Không có model fault mới hoặc superiority/GO |
| 5 — R02 pha 1 DONE, pha 2 READY | Gửi ZIP pha 2 riêng R02 theo [hướng dẫn](REVIEWER_HANDOFF_VI.md); thu pha 1 R03 trước khi cấp pha 2 của R03 | Đã nhận 1 người ngoài ở pha 1; pha 2 ngoài dự án còn 0. Agreement pha 1 đã tính, chưa phân xử. Giữ raw export, role correction, exposure và bất đồng; tác giả không cần làm lại toàn phiếu |
| 6 — Dữ liệu/adequacy | Hoàn thiện prep 6A cho phạm vi claim được chọn | Nhãn nguồn, quyền dùng, tách ID/content/pixel/lineage, số cụm và budget theo sizing. Chỉ tạo/khóa confirmatory sau GO mới |
| 7 — DONE build/replay, còn duyệt khoa học | [PDF Emerging 3 trang](paper/output/pdf/emerging_20261116.pdf), [gói replay 22 file](paper/readiness_replay_20261116.zip) | Build và xem đủ trang; extracted replay 596 parser calls qua. Còn novelty/tác giả duyệt, quyền phát hành và supplement ẩn danh. Research là mục tiêu có điều kiện |
| Song song — Ứng dụng | Profiling stage, chuẩn bị audit nhãn định vị và kiểm hồi quy khi có thay đổi | [Luồng độc lập](INDEPENDENT_WORK_STATUS.md). Không thay reader nghiên cứu đã khóa hoặc train lại để thay phân bố lỗi đã đo |
| Mọi mốc hoàn tất — GitHub | Commit/push mã, tài liệu, aggregate và receipt sau kiểm thử | Theo [chính sách](../../PROJECT_SYNC_POLICY.md), main là branch duy nhất; fetch, push thường và kiểm HEAD remote. Raw review, ZIP ảnh và identities giữ local |

Báo cáo pha 2 hiện tại vẫn mô tả một tác giả trên development. Đã có agreement
pha 1 tác giả/R02, chưa có agreement pha 2, gold độc lập, population recall,
cost benefit hoặc confirmatory superiority. [Quyết định đầy đủ](REVISED_GO_NO_GO.md)

## Kiểm toán D10 ngày 23/11/2026

Đã nối 24/24 ảnh với manifest Smart Engines FTP. Hai workspace nguyên gói ở mức BLOCKED_RIGHTS do thiếu căn cứ quyền cho mẫu Hy Lạp (8 ca / 6 giấy tờ). Chủ dự án có thể xin xác nhận hoặc xét riêng phiên bản 37 ca / 18 giấy tờ sau kiểm quyền và lập digest mới. Hiện 0/45 được cấp, lưu phiếu mới đang chờ. GO_PREPARATORY_ONLY, NO_GO_SUPERIORITY, P5B INFEASIBLE và TASK 6B/7B blocked. [Phiếu trình chủ dự án](D10_OWNER_APPROVAL_PACKET_VI.md) · [Receipt](D10_AUDIT_VERIFICATION.json)

## C2-37 · 23/11/2026

Chủ dự án đối chiếu quyền chân dung nhúng và điều kiện tiếp nhận, quyết định D10 cho đúng hai digest workspace 37, phạm vi lưu phản hồi và authority/closure. Chỉ sau khi đủ quyền mới giao riêng và thu proposal thật. Có thể tiếp tục review endpoint, sensitivity với truth thiếu và tài liệu tái lập. [Hồ sơ D10 của 37](C2_37_D10_VI.md)

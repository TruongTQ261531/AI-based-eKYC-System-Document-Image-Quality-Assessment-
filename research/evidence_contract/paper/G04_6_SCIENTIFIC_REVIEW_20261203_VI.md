# G04.6 · Scientific novelty review extension / G05 v3 handoff · 03/12/2026

Baseline: `2726e4826f3b3ab4ef2b562f96d4345e8adaad2e`. Phạm vi: Research Paper B, ba RQ đã khóa. Rà bổ sung có mục tiêu bằng truy vấn web về test-oracle assessment, oracle uncertainty, false alarms, metamorphic testing of extraction, benchmark label errors và OCR evaluation. Không phải systematic review; không có citation-chain đầy đủ, so sánh head-to-head hay bằng chứng về quyền ưu tiên. Không sử dụng private review, ảnh, inference hoặc training.

## 1. Đối chiếu mới

| Nguồn, mức đã đọc | Kết quả có liên quan | Hệ quả đối với novelty |
| --- | --- | --- |
| Jahangirova, Clark, Harman, Tonella, ISSTA 2016, [UCL abstract và metadata](https://discovery.ucl.ac.uk/id/eprint/1493269/), [DOI](https://doi.org/10.1145/2931037.2931062) | Đánh giá chất lượng oracle bằng test sinh để tìm false positives và mutation testing để tìm false negatives, trên năm subject thật. | Không claim đánh giá chính oracle hoặc cân bằng hai lỗi là mới. D4 chỉ là intervention ở declared-reference admissibility, chưa có đánh giá fault-detection thật tương đương. |
| Cùng nhóm tác giả, OASIs, ISSTA 2018, [UCL abstract](https://discovery.ucl.ac.uk/id/eprint/10055112/), [DOI](https://doi.org/10.1145/3213846.3229503) | Công cụ Java hỗ trợ đánh giá oracle, có human-in-the-loop. | Không claim workflow con người/phân xử là novelty. Cùng dòng nghiên cứu với bài 2016, không đếm là hai dòng độc lập. |
| Valle, Arrieta, Han, Ali, Yue, [Software and Systems Modeling](https://doi.org/10.1007/s10270-025-01271-8), HTML mục preconditions và 3.2.2 | DSL oracle đa mức, preconditions và uncertainty; assessment dựa trên operational data được giả định là failure-free. | Preconditions và oracle uncertainty có tiền lệ. Phân biệt điều kiện nguồn, truth độc lập và verdict; không so hiệu quả giữa hai domain. |
| Xu et al., 2022, [IET Software](https://doi.org/10.1049/sfw2.12058), HTML abstract và introduction | Metamorphic testing cho NER công nghiệp, tìm lỗi thực khi oracle lý tưởng khó có được. | Không claim MT trong extraction là mới. NER trên câu khác với comparator pointwise của reader giấy tờ, nhưng khác endpoint chưa đủ xác lập novelty. |
| Northcutt, Athalye, Mueller, NeurIPS Datasets and Benchmarks 2021, [proceedings abstract](https://datasets-benchmarks-proceedings.neurips.cc/paper/2021/hash/f2217062e9a397a1dca429e7d70bc6ca-Abstract-round1.html) | Lỗi test labels có thể ảnh hưởng kết quả và ranking benchmark. | Không claim phát hiện vấn đề reference sai là mới. Phân biệt label correction với việc guard chỉ rút verdict. |

Nguồn bổ trợ: [OCR-D evaluation specification](https://ocr-d.de/en/spec/ocrd_eval) đặt trọng tâm vào ground truth đại diện và chuẩn hóa nhất quán. Đây là specification, không đếm như publication thứ sáu. Các truy vấn OCR-specific MT không cung cấp bằng chứng đủ để loại trừ prior art trực tiếp; tiếp tục tìm trong databases/citation chains nếu cần. Giữ nguyên [sáu full-text comparisons trước](G04_NEAREST_METHODS_AUDIT_20261202_VI.md).

## 2. Reviewer challenge và quyết định

- **Novel algorithm:** không bảo vệ được hiện tại. Guard tương đương có thể tái tạo hành vi pointwise theo định nghĩa; kiểm code độc lập của Codex còn chờ. Không cần cố xây baseline yếu hơn.
- **New abstention or precondition theory:** không bảo vệ được. Các concept đã có tiền lệ. Các cận đếm bên dưới là toán sơ cấp, không claim định lý mới phổ quát.
- **Novel dataset, real fault detection improvement, superiority:** unsupported. Panel 0/37 tương thích, 0 approved reference; controls không là mẫu thực.
- **Bounded evaluation-design diagnosis:** candidate positioning. Kết hợp matched intervention, withdrawal-only invariant, alarm-specific accounting và hai loại mismatch trong panel lịch sử để chỉ ra các điều kiện cần cho diễn giải hợp lệ. Khác endpoint với các nguồn đã rà, nhưng tính mới và significance vẫn chưa xác lập.
- **P5B:** negative design finding có điều kiện; không claim mọi interval procedure hay mọi cohort size bất khả thi.

Khuyến nghị Research Paper B tiếp tục với framing characterization/evaluation diagnosis, không đổi RQ. Nếu technical audit xác nhận guard-equivalence và targeted citation chaining không tìm được đóng góp đủ nontrivial, trình tác giả quyết định sửa phạm vi/track hoặc một nghiên cứu bổ sung có lý do khoa học, không tự chạy thí nghiệm. EASE 2027 Research Track vẫn là mục tiêu có điều kiện; site track cụ thể chưa mở được trong lượt này nên không xác nhận yêu cầu format/AI disclosure tại đây.

## 3. Phân tích bổ sung — alarm-specific accounting

Giả thiết: matched frame D với transition invariant pointwise đã ghim. A là FAULT→UNKNOWN, B là NO_FAULT→UNKNOWN; N/F là số nonfault/fault có truth, U=D-N-F. H/K/L là số alarm bị rút thuộc N/F/U. Tất cả là số đếm không âm. H+K+L=A; L<=U. Coverage asserted minus checked = (A+B)/D. H+K<=A, do đó delta FAR <= min(1,A/N) khi N>0. All-fault sensitivity mất K/F khi F>0.

Từ capacity của ba nhóm, H >= max(0,A-F-U), H <= min(A,N); K >= max(0,A-N-U), K <= min(A,F). Cận marginal sắc khi chỉ biết các số đếm và không có ràng buộc khác: phân bổ alarm lần lượt vào lớp quan tâm hoặc hai lớp còn lại đến khi đủ A. Không mặc định hai đầu mút marginal đồng thời khả thi. Nếu mẫu số bằng 0, rate NA. Nếu U=0 thì H+K=A. Không suy ra phân bổ thật khi thiếu truth.

Sanity check JavaScript đã chạy trong tool runtime: D từ 1 tới 16, mọi N,F không âm với N+F<=D, mọi A=0..D; liệt kê mọi H=0..N,K=0..F, giữ L=A-H-K trong [0,U]. So min/max H,K với cận và H+K<=A. **12,596 cấu hình, 74,612 phân bổ khả thi, 0 vi phạm.** Đây là kiểm số nguyên hữu hạn của lập luận capacity, không phải D4 replay, test suite, simulation rerun hay empirical result. Công thức kiểm có thể tái tạo bằng vòng lặp trên mô tả này.

Saved control counts từ G05 v2: A=6, B=2 mỗi tier; 6/72=8.33% alarm withdrawals, 8/72=11.11 điểm % coverage loss. Không gọi 6 alarms là false positives. Không gộp hai tier thành 144 ca độc lập.

## 4. Claim-to-evidence handoff

| Claim | Evidence | Status |
| --- | --- | --- |
| RQ1 transition invariant / counts | D4_MECHANISM_BOUNDS_VI.md, archived control rows; G05 v2 | Supported within stated scope; implementation recheck pending Codex |
| RQ2 withdrawal / coverage identities and capacity bounds | Algebra above and finite sanity check | Bounded mathematical accounting, not calibrated CI |
| RQ2 P5B infeasibility | archived held-out results | Retain conditional archived result, no rerun |
| RQ3 compatibility 0/37 | G04.5 archived receipt | Technical eligibility audit only, not natural fault effect |
| Incremental novelty | earlier six-source comparison + five added publication records/sections | NOT_ESTABLISHED |
| G09 distribution | G09 technical clean-run receipt | RELEASE_PENDING |

G05 v3: [manuscript](B_MANUSCRIPT_G05_V3_20261203.md). Kết quả và bảng RQ giữ nguyên. Technical audit và G10 build do Codex thực hiện riêng; G09 owner approval chờ đúng phiên bản artifact. Không mở IFV/C2, candidate, prospective, training, quyền mới hoặc reviewer signature. Giữ GO_PREPARATORY_ONLY, NO_GO_SUPERIORITY, P5B INFEASIBLE, TASK 6B/7B BLOCKED, NOT_SUBMISSION_READY.

## 5. Validation

G05 v3 được tạo từ blob v2 tại baseline; tất cả các dòng bảng kết quả hiện có được so giữ nguyên bằng kiểm chuỗi trước ghi. Nguồn bổ sung được đọc ở mức nêu cụ thể; chưa xác minh toàn bộ bibliography. Không compile PDF hay chạy evaluator ở lượt scientific review này. Các phần được thêm là bản nháp nội bộ an toàn (không có raw private observations); public development source không phải anonymous supplement.

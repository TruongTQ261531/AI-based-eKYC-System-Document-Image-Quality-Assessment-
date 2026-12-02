# EASE 2027 Research Paper · Rà claim và phạm vi công việc · 02/12/2026

Phạm vi chốt cho Research Paper B là mô tả cơ chế oracle pointwise, hệ quả của việc rút quyết định và giới hạn của thiết kế đánh giá. Tài liệu này kiểm bản [G05 ngày 29/11](B_MANUSCRIPT_G05_20261129.md) cùng bằng chứng lưu đã ghim. Chưa tìm thấy một bản G05 v2 riêng trong các worktree, lịch sử Git và hồ sơ dự án đã kiểm. Kết luận dưới đây áp dụng cho RQ và claim đọc được trong G05. Cần đối chiếu riêng nếu có bản v2 chứa claim mới hoặc thay endpoint.

## Claim-to-evidence audit

| RQ hoặc claim của G05 | Bằng chứng cần giữ và giới hạn | Phần việc con người |
| --- | --- | --- |
| **RQ1 — D4 có thể chuyển trạng thái thế nào ở endpoint pointwise?** | 72 constructed controls được đánh giá ở hai tier trong kết quả đã lưu. Đếm từ các hàng đã lưu, mỗi tier có 6 FAULT → UNKNOWN, 2 NO_FAULT → UNKNOWN và 0 đảo verdict nhị phân. Lập luận cơ chế áp dụng với cùng payload, reader output, tier và guard đã ghim. Sáu cảnh báo rút đi là số trên controls. [Hàng kết quả D4](../execution/master_01/d4_development_20261117/controls_01/control_results.json) · [Giới hạn cơ chế](../D4_MECHANISM_BOUNDS_VI.md) | Reference C2 mới **NOT_REQUIRED_FOR_CURRENT_MANUSCRIPT**. |
| **RQ2 — Việc rút verdict ảnh hưởng đến FAR, coverage và sensitivity ra sao? Thiết kế thống kê đã xét khả thi đến đâu?** | Trong frame ghép cặp và với số nonfault có nhãn dương, mức giảm FAR bằng số false alarm bị rút chia cho số nonfault có nhãn. Rút cảnh báo trên ca lỗi làm giảm all-fault sensitivity. Khi mẫu số thiếu giữ NA. P5B lưu 55.200 cohort synthetic, với 23 kịch bản mô phỏng ở mỗi giai đoạn và thiết kế tối đa 200 ID. Ba thủ tục đều INFEASIBLE theo bộ điều kiện đánh giá đã chọn. Kết luận giới hạn ở cơ chế và thiết kế đã xét. [Cận D4](../D4_MECHANISM_BOUNDS_VI.md) · [P5B](../P5B_STATISTICAL_CALIBRATION_VI.md) · [Held-out](../execution/master_01/p5b_calibration_20261121/held_out.json) | Reference C2 mới **NOT_REQUIRED_FOR_CURRENT_MANUSCRIPT**. |
| **RQ3 — Panel lịch sử có cấp được đầu vào tương thích frozen comparator ở đúng field và precision?** | G04.5 xác định **0/37 trên 18 physical IDs**. Có 11 ca lệch ô nguồn vì TD3 dùng ô số giấy tờ trong khi queue khóa identifier cá nhân, và 26 ca lệch precision vì body giữ năm bốn chữ số còn D4 dùng YYMMDD. Kết quả là chẩn đoán tương thích ở panel đã khóa. G04.5 ghi 0 lượt đánh giá D4 thật. UNKNOWN về bằng chứng trong rà metadata và verdict UNKNOWN của oracle là hai biến riêng. [Audit G04.5](../G04_5_C2_37_COMPATIBILITY_AUDIT_VI.md) · [Receipt](../human_gate/receipts/g04_5_20261128/compatibility.json) | Rà metadata 31 ca được cấp quyền chỉ phục vụ đối chiếu nội bộ. Reference C2 mới **NOT_REQUIRED_FOR_CURRENT_MANUSCRIPT**. |

Chữ ký và reference có thể xác thực một quyết định có phạm vi rõ. Chúng không đổi ô nguồn hoặc precision mà frozen D4 chấp nhận. Một reference mới cũng chưa cung cấp cặp output hợp lệ và độc lập xác minh output-fault truth. Với panel này, hiệu quả trên output thật, FAR, sensitivity và superiority nằm ngoài claim hiện có.

## Phạm vi triển khai theo nguồn lực

| Phân loại | Phần việc |
| --- | --- |
| **Bắt buộc cho manuscript hiện có** | Giữ đúng ba miền bằng chứng trong bảng. Gắn số đếm và mẫu số với artifact, điều kiện áp dụng và giới hạn. Làm rõ threat về nguồn, precision, missing truth, phụ thuộc và khả năng khái quát hóa. Hoàn thiện so sánh với phương pháp gần nhất và kiểm novelty ở đúng mức đóng góp, hiện novelty chưa được xác lập. Sử dụng lại bằng chứng công khai và gói tái lập kỹ thuật đã kiểm. Hoàn tất build và kiểm ẩn danh của bản thực sự nộp. [G04](../G04_NOVELTY_SCREEN_20261124_VI.md) · [G06 v2](../cloud_g01_g03/G06_V2_REPORT_20261129_VI.md) · [G09](../replication/g09_20261129/G09_REPORT_20261129_VI.md) |
| **Tùy chọn, trong grant hiện có** | Giữ 31 ca metadata ở nơi organizer. Ghi đúng số queue, trường bất đồng, căn cứ thực có, bằng chứng còn thiếu và UNKNOWN nếu chưa kết luận được. Có thể đối chiếu ghi chú đã có. Việc hoàn tất bảng 31 ca không là điều kiện chốt các claim G05. Mẫu số audit tương thích vẫn là 37 ca/18 ID. |
| **DEFERRED / NOT_REQUIRED_FOR_CURRENT_MANUSCRIPT** | Tạo candidate, thu thêm dữ liệu, mở quyền mới, khảo sát lại, thu thêm chữ ký và các sự kiện REVIEW_PROPOSED, ADJUDICATED, OWNER_APPROVED. Journal production và checkpoint khởi tạo giữ làm hồ sơ. 0 candidate, 0 event, 0 approved reference. |
| **Nghiên cứu tương lai** | Hiệu quả thực nghiệm trên output thật hoặc một comparator hỗ trợ ô nguồn/precision khác là câu hỏi mới. Nếu xét lại, cần xác định thiết kế và quyền tương ứng, ngoài bằng chứng hiện có của Research Paper này. |

Việc duyệt phân phối gói G09 và quyền công bố gắn với artifact thực sự gửi ra ngoài. G09 đã qua kiểm kỹ thuật, release còn chờ. Trạng thái manuscript là DRAFT_TECHNICAL_CORE / NOT_SUBMISSION_READY. Các gate hiện hành là GO_PREPARATORY_ONLY, NO_GO_SUPERIORITY, P5B INFEASIBLE và TASK 6B/7B BLOCKED.

## Khi nào mới xem xét mở lại

- Nêu đúng RQ hoặc câu claim thiết yếu trong bản manuscript có phiên bản. Chỉ rõ vì sao bằng chứng hiện có hoặc cách viết claim hẹp hơn chưa đủ.
- Chỉ ra ca và bằng chứng còn thiếu, chứng minh ca đáp ứng đúng field, source slot, precision và các điều kiện của frozen comparator. Nếu là claim về output thật, còn cần cặp output đúng binding và truth độc lập.
- Chỉ ra phần việc tối thiểu, quyền cần có và nguồn lực cần dùng. Trình quyết định riêng trước khi mở quyền, thu dữ liệu hoặc yêu cầu chữ ký. Hiện audit chưa xác định claim thiết yếu nào cần mở rộng.

## Xác minh phạm vi

Đã đếm lại ma trận pointwise từ hàng D4 lưu, đối chiếu P5B với hai summary và kiểm số nhóm tương thích của G04.5 cùng SHA-256 của adapter và policy D4. Đây là kiểm trên artifact đã lưu. Đã đối chiếu grant metadata 31 ca và replay journal production khởi tạo ở chế độ chỉ đọc. [Receipt của lượt rà](../human_gate/receipts/authority_prep_20261129/ease_research_manuscript_scope_20261202.json)

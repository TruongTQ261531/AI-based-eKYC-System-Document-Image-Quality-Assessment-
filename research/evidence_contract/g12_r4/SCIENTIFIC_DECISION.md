# Quyết định khoa học và phản biện · G12-R4

| Câu hỏi phản biện | Trả lời theo bằng chứng |
| --- | --- |
| Research gap có tồn tại và được giải quyết ở mức nào? | Việc DocXPand giữ phông nền riêng không đảm bảo giữ riêng ID mô phỏng. G12-R4 giải quyết câu hỏi về tính tách biệt trên toàn release và về khả năng giữ nguyên cỡ split khi thêm điều kiện ID. Câu hỏi hiệu quả KIE hoặc mức chênh lệch trên pipeline khác vẫn mở. |
| Khác gì với prior art gần nhất? | R4 nối UUID front/back đã xác minh trong mã tác giả với scene và đúng split phát hành. Số 4.157 cặp và 20.680 dòng trong thành phần lớn nhất là kết quả riêng trên corpus này. Các nguyên lý rò rỉ đơn vị, phân cụm, chuẩn hóa tọa độ, chấm cặp và factorial đã có. |
| Cách thông thường có đủ không? | Có đối với chẩn đoán và giới hạn đã đo. SQL và graph đơn giản xác minh lệ thuộc. Cách purge sửa được một cấu hình nếu chấp nhận mất mẫu. docTR áp affine ngược cho tứ giác, và cất giữ hệ tọa độ giải quyết vấn đề binding. Quan sát hộp bao làm mất thông tin là giới hạn representation, chưa phải một phương pháp hồi quy mới. |
| Có giá trị ngoài pipeline gốc không? | Phát hiện kiểu chia tập đến từ một release khác và độc lập với mã eKYC. Native helper đến từ docTR. Chưa có kết quả KIE độc lập, cũng chưa có ground truth người dùng hoặc thử nghiệm thay đổi quyết định review. |
| Phơi lộ và selection bias ảnh hưởng thế nào? | Đối chiếu toàn bộ ba split hạn chế chọn ca thuận lợi cho câu hỏi chia tập. Prefix 128 bản ghi chỉ kiểm schema, không ước lượng phân bố. R3 là dữ liệu đã xem và còn lặp ảnh giữa reader. Không có dữ liệu được dùng như confirmatory khi thiếu lineage, quyền hoặc paired output. |
| Đủ mạnh cho EASE 2027 Research Papers chưa? | Có kết quả thực nghiệm rõ cho kiểm định benchmark, với tác động xác định lên điều kiện chia tập. Tác động trên efficacy hay khả năng áp dụng ngoài corpus chưa đo. Không có cải thiện so với đối chứng hồi quy thường, và cơ chế tích hợp có tiền lệ trực tiếp. Chưa có căn cứ khuyến nghị G11 hoặc G12-R4 như một đóng góp Research Track hoàn chỉnh. [Tiêu chí phản biện EASE](https://conf.researchr.org/track/ease-2027/ease-2027-papers#Review-Criteria) |

| Candidate | Quyết định |
| --- | --- |
| H1, cơ chế tọa độ trên panel G12-R3 | `PARTIALLY_SUPPORTED` trong phạm vi development. Hàm docTR xác nhận giới hạn biểu diễn dưới fixture toán học. |
| H1, phương pháp mới hoặc cải thiện hiệu quả eKYC tổng quát | `NOT_NOVEL` cho remap/2×2/ưu tiên đã thử. `BLOCKED_BY_EVIDENCE` cho hiệu quả trên dữ liệu ngoài. |
| H2, tính tách biệt ở DocXPand v1.0.0 và ràng buộc tái chia | `SUPPORTED` cho claim thực nghiệm trên release. `NOT_NOVEL` cho phương pháp nhóm. |
| H2, ảnh hưởng do trùng mẫu lên hiệu năng của model | `BLOCKED_BY_EVIDENCE`. Không quan sát được cùng literal của ba trường trọng yếu trên hai mặt bị chia giữa train và test. Cận accuracy ở MobileNet-V3 giới hạn ảnh hưởng của việc loại dòng overlap trên đầu ra cố định, dưới cách hiểu Bảng 2 đã nêu. |

**Trạng thái** `NOVELTY_NOT_ESTABLISHED` và `RESEARCH_SUBMISSION_HOLD`. Giữ nguyên bản thảo G11, RQ1–RQ3, kết quả frozen và quyết định phát hành. Không mở lại D1–D3, C2-37 hay G09. R4 không thực hiện xác nhận bằng inference. Các nghiệm thu đã chạy gồm đọc đủ metadata và kiểm hash, đếm cặp bằng hai cách, kiểm đồ thị tách tập, xét cận số học và chạy hàm ánh xạ hình học trên fixture số. [Nghiên cứu và biên nhận](RESEARCH_GAP_AND_NOVELTY.md) · [Checkpoint chạy tiếp](RUN_STATE.json)

**Kiểm có mục tiêu từ `b440d7e`.** Chưa lấy được ảnh tài liệu trong 96 MiB đầu release. Runtime đã qua preflight. Nhánh xác nhận OCR/KIE dừng ở cổng dữ liệu. Phép dựng đối chứng trên metadata khớp đúng cỡ train/validation, test cố định và từng scene, nhưng chỉ tạo lại overlap trên 58 ảnh của test. Đối chứng rộng hơn có 1.892 ảnh overlap và thay đổi cơ cấu scene. Chưa đo hiệu năng model hay xác lập novelty. [Quyết định đợt kiểm](TARGETED_RESOLUTION_20261207.md) · [Thiết kế benchmark](FIXED_TEST_DESIGN_20261207.md)

**Điều kiện có thể thay đổi quyết định.** Có một gói đủ quyền và lineage chứa ground truth KIE theo trường, khớp với đầu ra token/hộp của hai xử lý, với phép đổi hệ tọa độ tái lập được. Chọn phần held-out ở cấp mẫu + scene trước khi xem điểm. Đo residual error sau native remap/paired/2×2. Nếu nghiên cứu riêng ảnh hưởng của cách chia DocXPand, phải so accuracy hoặc critical-field regression với cách purge đã đo và cùng tài nguyên, trên split được khóa theo hai đơn vị. Hai hướng dùng các estimand khác nhau. Phép xác nhận chưa đủ điều kiện để chạy trong đợt này.

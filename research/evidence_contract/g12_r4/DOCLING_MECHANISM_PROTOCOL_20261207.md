# G12-R4.5 · Giao thức pilot trên đầu ra Docling lưu sẵn

Khóa trước khi chạy lại parser. Kiểm archive clean/skew đã hoàn tất ở Stage 1–2. Đây là pilot cơ chế trên nguồn synthetic công khai với các score OCR đã phơi lộ. Phép thử KIE và các đối chứng có thể thực hiện từ archive, không cần tải ảnh hoặc chạy OCR mới. Ba nhóm document, một cụm fictional identity. Báo số đếm hữu hạn, không suy luận dân số.

## Đầu vào khóa

- GitHub `9e73af142a22bfc4ab3e2f9ffbd58cd0e5d4bcee` và Hugging Face `16f334a2bb9f181533baf3880c6e26233993f33e`. Hai ZIP, source hashes, phép nối và đánh giá archive đã chạy trong [biên nhận đầu vào](docling_archive_receipt.json).
- 12 đầu ra OCRmac/RapidOCR × Passport/Passport card/Driving license × clean/skew. Giữ thứ tự cell như lưu, không sắp xếp lại trong adapter. Cùng text và confidence tại đầu vào của hai arm trong một can thiệp. Bỏ box suy biến trong mọi arm downstream của đúng bản OCR. Giữ tọa độ ngoài ảnh nếu hữu hạn và box còn diện tích dương, không clamp. Đếm lại EM raw trước lọc để khớp mã gốc.
- Parse bằng `research.layout_kie.extract` (Git blob `bb1093781f9533868d5bb7834f1cfc48c4e5fd4a`). Đối chứng project `research.recovery_runtime.semantic` (blob `aaa8059cbd5fe7b5bf1313e0869078113e19a276`, nó cũng sắp dòng qua box). Schema/dọn dữ liệu `ekyc.document_fields.py` (blob `3291e78a440662f5a34f13ecd22235f79ebffd01`). Các parser đọc riêng danh sách text/box/confidence. Không cấp tên document, role truth, bbox truth, giá trị đúng hoặc tham số oracle vào parser.
- Endpoint KIE chính là đúng tuyệt đối `id_number` cho ba khóa VIZ `passport_number/card_number/license_number`, chỉ bỏ khoảng trắng và áp chuẩn NFKC/uppercase. Hai khóa ngày VIZ ở từng trang đo riêng về khả năng tương thích native, dùng chuẩn ISO có đủ độ chính xác ngày và bốn chữ số năm. Chuẩn hóa truth Passport và Passport card từ ngày/tháng chữ/năm, Driving license từ tháng/ngày/năm. Parser hiện tại chỉ parse ngày dạng số theo ngày/tháng hoặc ISO, nên nhóm ngày có thể đo giới hạn định dạng song song với cơ chế geometry. Không gán độ chính xác ngày VIZ cho MRZ, không trộn MRZ vào mẫu số. Trường thuộc frame cố định mà parser không cấp giá trị được báo thiếu và tính sai trong so sánh exact. Không có điểm production/eKYC oracle từ phép thử này.

## Arm và các phép đối chiếu

| Arm | Đầu vào và mục đích |
| --- | --- |
| C, S | OCR bản clean hoặc skew, giữ box trong frame native đã ghi. Dùng cùng parser project. C→S là hồi quy tự nhiên của tổ hợp này khi nguồn tạo skew. |
| C→S-fixed | Chỉ đưa bốn góc của từng OCR box clean sang frame skew. C→S-fixed kiểm có tái tạo lỗi với nhận dạng clean giữ nguyên hay không. |
| S→C-fixed | Áp affine ngược lên bốn góc của từng OCR box skew. S→S→C-fixed kiểm standard normalization khôi phục hoặc gây lỗi khi recognition giữ nguyên. |
| Chấm vùng gắn frame | So raw skew và GT skew, cùng với arm vùng chuẩn hóa về GT clean. Cố tình ghép OCR skew với GT clean chỉ dùng làm đối chứng lỗi ở scorer. Một cổng thường kiểm page ID, frame condition và kích thước sẽ từ chối ghép sai, kể cả khi kích thước giống nhau. |

Affine theo seed và code generator đã pin, tâm raster (w/2,h/2). So độc lập kết quả biến đổi với OpenCV và kiểm forward–inverse không mất điểm. Sau phép xoay, parser hoặc scorer có thể lấy hình chữ nhật bao. Đây là giới hạn của dữ liệu OCR đã lưu dưới dạng bbox axis-aligned. Ground-truth polygon chỉ dùng kiểm nghiệm affine và chấm, không làm vùng hỗ trợ trích trường.

Báo cả đúng→sai, sai→đúng, đúng cả hai và sai cả hai cho mỗi contrast theo reader và nhóm role. C↔S ghép trên cùng document, role và reader. Hai parser × hai frame cho cùng token là đối chứng factorial thường. Kiểm phần text giữ nguyên qua hash của ordered text+confidence, và một witness literal có trong ít nhất một raw line không phụ thuộc tọa độ. Khi C đúng và S sai, gọi là bằng chứng thuận nghịch theo mẫu R3 chỉ khi S→C-fixed đúng và C→S-fixed sai trên cùng role và reader. So đồng thời witness đọc chữ và kết quả scorer, không gán mọi sai khác còn lại cho recognition. Không dùng dự đoán đã biết để đổi field, margin hoặc chọn thêm điều kiện.

## Tiêu chí kết thúc

Nếu chỉ phát sinh lỗi ở arm cố tình ghép sai frame hoặc chỉ phát hiện khác biệt giữa scorer, giới hạn kết luận ở chẩn đoán OCR/localization và grading. Nếu có hội tụ ở endpoint KIE, kết luận trong phạm vi archived external OCR với project parser và một identity. Chỉ có thể kết luận về native KIE độc lập nếu archive cung cấp key–value native có đúng role/precision, hoặc đã chạy một parser độc lập phù hợp. Tách đóng góp thực nghiệm khỏi tính mới phương pháp. Không mở tiếp vòng tìm nguồn hoặc huấn luyện từ nhánh pilot này.

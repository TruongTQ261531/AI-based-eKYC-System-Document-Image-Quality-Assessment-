# Prompt giao giai đoạn 2 cho Codex Local

Bạn đang thực hiện giai đoạn 2 của nghiên cứu EASE 2027 RENE về kiểm thử nâng cấp OCR. Hãy trực tiếp làm việc trong repository TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment- trên máy này. Mục tiêu là chạy được những phép đo có đủ dữ liệu và điều kiện, bảo toàn bằng chứng, báo cáo trung thực cả kết quả âm tính lẫn phần bị chặn. Đọc toàn bộ yêu cầu trước khi thao tác. Không chỉ trả lời bằng kế hoạch.

## 1. Đồng bộ, giữ an toàn dữ liệu

- Kiểm tra git status, remote, nhánh hiện hành, SHA và các chỉ dẫn của repo. Lấy thông tin mới từ origin/main. Nếu thư mục đang làm việc có thay đổi chưa lưu, giữ nguyên và tạo worktree riêng tại commit giai đoạn 1. Không reset, clean, stash tự động, chuyển nhánh đang có sửa đổi hoặc ghi đè môi trường Python cũ.
- Dùng thư mục research/evidence_contract/rene_followup. Đọc README.md, PROTOCOL.md, protocol.json, tệp kiểm thử, g13/confirmatory_lock.json và README gốc. Ghi lại SHA chính xác. Kiểm chứng SHA256SUMS từ thư mục gốc. Nếu khác, tìm đúng commit đã bàn giao trước khi chạy. Giữ nguyên tham số, nguồn dữ liệu cũ và các artifact đã khóa.
- Không sửa manuscript v6, Figshare, replication ZIP hay cấu hình ứng dụng. Không gửi dữ liệu riêng tư lên mạng. Chưa push, tạo PR hoặc công bố kết quả giai đoạn 2. Chỉ làm việc cục bộ và lưu báo cáo riêng cho chủ dự án.

## 2. Chạy kiểm thử và tái tạo giai đoạn 1

- Dùng PowerShell và lệnh chính xác trong README của thư mục trên. Chọn thư mục riêng ngoài Git, thay các đường dẫn minh họa bằng đường dẫn thực. Cài môi trường Python 3.12 tách biệt từ requirements.txt. Kiểm tra mã thoát sau từng lệnh. Trên Linux dùng lệnh Python tương đương.
- Chạy cả test_followup và test_codh_core. Mốc bàn giao là 32 kiểm thử đạt. Tạo lại power và historical vào thư mục mới. So sánh sáu file với planning/. Kiểm tra 750 trường, 33 template, 327 bất đồng, 12 regression trong 10 template và 65 lượt review. A3 là +8,33 điểm phần trăm. Dự toán 304 template, khoảng 6.910 trường tại giả định 10 điểm phần trăm, power 80%. Nếu lệch, kiểm tra môi trường, phiên bản và nguyên nhân trước khi tiếp tục. Không sửa số chuẩn để làm test qua.
- Kết quả cũ có 3/80 phép so sánh gần ngưỡng. Không dùng các trường hợp đó làm holdout mới. Kết quả OCR trên ảnh chữ tổng hợp chỉ là kiểm thử phần mềm.

## 3. Kiểm kê dữ liệu và tài sản thực tế

- Tìm trong checkout đầy đủ cũ, các worktree của dự án, thư mục data, models, research/cache, research/private_outputs và nguồn thực nghiệm mà người dùng đã cấp quyền. Không quét các thư mục cá nhân không liên quan. Kiểm tra đúng ba tài sản latin_PP-OCRv5_rec_mobile.onnx, v6_rec.onnx và v6_rec.yml bằng hash gốc G13. Không thay bằng bộ nhận dạng mặc định hoặc model khác.
- Lập bảng nguồn MIDV, ảnh mobile, annotation, ID vật lý, template, video, frame, quyền dùng và lịch sử truy cập nghiên cứu. Đối chiếu pilot, DEV, TEST, PROSP, G13, các thử nghiệm phụ và dữ liệu từng xem thủ công. Kiểm tra alias và bản sao biến đổi. Không suy ra tính độc lập chỉ từ việc khác tên file. Không đưa thông tin nhận dạng vào báo cáo công khai.
- Tự viết adapter chuyển manifest cục bộ nếu cần, đặt ngoài phần mã đã khóa. Đọc metadata và nhãn chính thức, không dùng đầu ra OCR để chọn mẫu hoặc sửa nhãn. Không bịa ID, điều kiện giấy phép, đánh giá của người gán nhãn hoặc các cờ history_complete và independent. Thiếu căn cứ thì ghi rõ phần bị chặn và tiếp tục các bước không phụ thuộc.
- Ưu tiên new_templates. Nếu chỉ có tài liệu và clip mới thuộc mẫu quen thuộc, dùng new_documents và báo cáo thăm dò riêng. Nếu không có cohort độc lập, chỉ chạy timing_only trên ảnh đủ quyền và đúng model. Không đổi tên dữ liệu cũ thành cohort mới. Không ghép các scope.

## 4. Khóa trước suy luận

- Thực hiện đúng protocol, mỗi clip chọn một frame đủ điều kiện có SHA-256 nhỏ nhất trước khi xem dự đoán. Lưu danh sách nguồn, tiêu chí loại trừ, lý do, bằng chứng reference, điều kiện máy và mọi sai lệch trong provenance.md. Tạo study.json, history.source.jsonl và frames.source.jsonl theo mẫu. Chạy prepare, audit, sau đó lock. Với timing_only bỏ bước history.
- Báo số template, document, clip, frame và field đủ điều kiện cùng khoảng thiếu so với kịch bản P1. Thiếu cỡ mẫu vẫn được chạy phân tích thăm dò. Không nhân bản ảnh, bootstrap hoặc thêm biến thể mờ để bù số template.
- Lưu riêng digest của lock.json, thời gian, commit, phạm vi và nguồn trước khi gọi run. Dùng chính digest đã lưu làm --receipt. Không thay đổi mã hoặc dữ liệu sau khi khóa. Nếu chạy lỗi, giữ STARTED, log và thư mục cũ. Ghi nhận các trường hợp đã tiếp xúc trước khi cân nhắc chạy lại. Không tự chọn kết quả tốt nhất.

## 5. Chạy và xác minh

- P0 so sánh v5 → v6 theo A3 ở ngân sách 20%. Báo cả số regression, recovery, số trường không giảm headroom, số cụm hỗ trợ mỗi lớp, CI và số lần bootstrap hợp lệ. Khoảng chứa 0 không chứng minh tương đương.
- P2 báo hàng tự nhiên và đủ tám mức blur nhân tạo. Ghi loss, chênh lệch confidence và T4, TP/FP/TN/FN, số trường hợp 4–7 điểm phần trăm. Nếu không có thì ghi chưa kiểm chứng. Không đổi severity sau khi xem kết quả.
- P3 báo n, số box match, miss, không ghép, accuracy và regression cho crop chuẩn, runtime và tập ghép. Kiểm tra matched + missed = n, matched + unmatched_boxes = detections. Không bỏ trường detector bỏ sót. Đây là detector đến văn bản, không phải toàn bộ eKYC.
- P4 đo riêng base/T2/T4 trên cả hai engine. Báo CPU, RAM, threads, môi trường, số mẫu, mean, p50 và p95. Không trộn thời gian đơn trường với số đo batch cũ.
- Kiểm tra COMPLETE.json, SHA-256 từng output, số file 9 hoặc 3 theo scope, mẫu số, giá trị thiếu, dữ liệu nhạy cảm và tính nhất quán JSON/CSV/TeX. Tách host metadata riêng khi chuẩn bị bản ẩn danh.

## 6. Trả kết quả

Trả báo cáo tiếng Việt theo P0–P4 với PASS, EXPLORATORY, BLOCKED hoặc FAILED và lý do. Phân biệt kiểm thử chạy được, điều kiện suy luận thống kê và chiều của kết quả. Báo SHA commit, hash lock, kiểm thử, tài sản còn thiếu, cỡ mẫu thực tế, so sánh baseline, kết quả trái kỳ vọng, giới hạn, đường dẫn cục bộ đến aggregate và phần có thể đưa vào v7. Nếu bị chặn, chỉ yêu cầu người dùng cung cấp đúng tài sản hoặc xác nhận nguồn còn thiếu sau khi đã làm hết phần độc lập. Không tự gán điểm accept hay sửa kết luận để đạt mục tiêu hội nghị.

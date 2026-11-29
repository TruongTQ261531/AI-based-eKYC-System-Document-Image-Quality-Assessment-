# G07A · Preflight chỉ đọc · 29/11/2026

**PASS_TECHNICAL trên fixture tổng hợp.** Baseline `8f4270c28162d4393132fa55981c04600099c9f5`. Commit code được CI kiểm `d7566a492ff2c12efeb325ce2959acc44514734f`. Danh sách sáu tệp thay đổi, lệnh chạy nguyên văn, số đếm và blocker nằm trong [receipt JSON](human_gate/receipts/g07a_20261129/validation.json).

## Rà soát G03.5A

| Hạng mục | Kết luận từ code và phép kiểm mục tiêu |
|---|---|
| Thành viên, thứ tự, cụm | `load_panel()` kiểm SHA của queue, selection, hai manifest và kiểm số candidate duy nhất, số cụm, template. Thứ tự được bảo toàn khi tạo Case. Test tráo thứ tự làm sai seal. |
| Ảnh và vai trò | `verify_manifest()` kiểm byte asset. Case mang pixel digest từ queue. `paired_output()` đối chiếu đúng phía và hash payload nhưng nhận metadata đầu vào đã chuẩn bị. G07A tính lại byte và pixel sau decode trên cùng buffer. |
| Reader và cache | Fixture cũ kiểm bằng nhau trên sáu trường, băm payload theo record. G07A đối chiếu output với index độc lập nằm trong manifest được ghim trước, kể cả khi input được dùng nhiều lần. |
| Field, nguồn, precision | Tái dùng `bind_case()` để kiểm native key, mapping, vị trí nguồn và literal tại precision đã khóa. Cặp đủ hai phía vẫn có thể vướng ô số giấy tờ hoặc ngày thiếu thế kỷ. |
| Eligibility, completeness, truth | Snapshot cũ tách tám điều kiện, quyền, reference và cặp output. Adapter trả riêng compatibility, verified_pair, eligibility và truth. Digest của registry hoặc output không chứng minh truth. |

Phạm vi review là đọc code, receipt công khai và chạy lại controls synthetic. Không chạy loader private. Không phát hiện lỗi đòi sửa G03.5A trong phạm vi thiết kế cũ. [Adapter G03.5A](human_gate/integration37.py) · [Harness ghép cặp](human_gate/integration37_fixture.py)

## Hợp đồng G07A/1

Caller cung cấp manifest synthetic và digest kỳ vọng từ nguồn độc lập. Manifest khóa thứ tự 37 ca/18 cụm, metadata field/nguồn/precision, ánh xạ trước/sau, reader, index output và các gate giả lập. Mỗi phía có ảnh PNG RGB trong bộ nhớ và record output riêng. Adapter kiểm SHA-256 byte, giải mã rồi tính pixel hash có shape theo hàm dùng chung. Khóa tái sử dụng gồm cả hai hash ảnh và sáu thành phần reader. Checkpoint, preprocessing, configuration và runtime là fingerprint SHA-256. Mỗi digest output được kiểm với payload thực và origin đã niêm phong. [Mã preflight](human_gate/g07a_preflight.py)

Cache có thể được đối chiếu khi chưa có quyền chạy. Với output mô phỏng do lần chạy mới tạo ra, cả authorization và scientific GO giả lập phải hiện diện. Tất cả kết quả đều có `execution_permitted=false`. Yêu cầu chuyển sang EXECUTE bị chặn trước khi xử lý panel. Lỗi từng phía được báo theo candidate, thiếu output vẫn giữ hàng và cụm. Manifest sai seal bị bác trước khi tin danh sách hàng. Seal chỉ có ý nghĩa với digest kỳ vọng độc lập. Fixture không chứng thực quyền thật, checkpoint trên đĩa, runtime đã khởi chạy hay chất lượng OCR.

## Kiểm thử và bàn giao

Local đạt **90 test và 4 subtest**, gồm 29 test G07A và 61 test hồi quy. Python mặc định thiếu pytest, chạy lại bằng môi trường dự án thành công. Fixture đủ cặp có 74 phía ở 37 ca trên 18 cụm, gộp thành 45 khóa input–reader. Đây là số khóa duy nhất, không phải cỡ mẫu thống kê. Test thay cấu hình trên cùng ảnh yêu cầu index khác. Các test âm còn bao phủ tráo phía, sai ảnh/pixel, model, checkpoint, config, preprocessing, runtime, thiếu hoặc sửa output, sai trường/nguồn/precision, thiếu gate và yêu cầu chạy production. Job CPU trên Ubuntu đạt 29/29 test G07A và hoàn tất các bước CI hiện hữu. [Tests](tests/test_g07a_preflight.py) · [GitHub Actions](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/actions/runs/46232646894)

**G07B** cần quyết định phạm vi chạy và scientific GO riêng, quyền D10 thích hợp và bằng chứng fingerprint/custody theo lần chạy. **G03.6** vẫn vướng 0/37 cặp cache đã xác minh theo audit lịch sử, 0/37 tương thích frozen D4, reference và truth độc lập còn thiếu. Tiếp tục mô tả nguồn trong phạm vi đã chốt. Giữ tám ca Hy Lạp HOLD và các trạng thái GO_PREPARATORY_ONLY, NO_GO_SUPERIORITY, P5B INFEASIBLE, TASK 6B/7B BLOCKED, NO_TRAIN_DECISION. D10 giữ REVIEW_ACCESS_PENDING, RETENTION_PENDING, RELEASE_PENDING. Đợt này có 0 lần gọi reader, 0 lần training và không truy cập phiếu hoặc ảnh private.

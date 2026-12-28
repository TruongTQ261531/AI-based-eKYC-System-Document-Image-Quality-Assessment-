# Codex Desktop — kiểm tra G13 trên bản sao riêng Windows

Giải nén gói vào thư mục riêng ngoài Git. Chạy từ thư mục chứa recover.py bằng PowerShell. Dùng thư mục đầu ra mới, không nằm trong repository. Gói chỉ đọc checkout, không sửa hoặc chạy mã trong checkout. Chỉ chạy trên bản sao đã được cấp quyền.

~~~powershell
$ErrorActionPreference = 'Stop'
$repo = 'D:\laptrinhcuatao\Ekyc\versions\research-document-recovery'
$out = Join-Path $env:LOCALAPPDATA ('rene11-' + [guid]::NewGuid())
py -3.12 -m venv .venv
if ($LASTEXITCODE) { throw 'venv' }
$python = '.\.venv\Scripts\python.exe'
& $python -m pip install -r image_check/requirements.lock
if ($LASTEXITCODE) { throw 'install' }
& $python -m pip check
if ($LASTEXITCODE) { throw 'dependencies' }
& $python -B recover.py $repo $out --ocr
if ($LASTEXITCODE) { throw 'check private log' }
Get-FileHash (Join-Path $out 'return11.zip') -Algorithm SHA256
~~~

Chỉ trả lại return11.zip sau khi kiểm tra receipt.json trong đó. Giữ kín mọi tệp khác, nhất là private_manifest.json và private_error.log. Không gửi ảnh, model, checkout, thông tin máy hay nhãn. Mã thoát 0 chỉ xác nhận đã tạo biên nhận. Kiểm tra từng trạng thái trước khi dùng kết quả. Không chạy lại P4.

* Phần refit cần 60 dev30 và 40 pilot20 trên mỗi reader, tổng 200 checkpoint. Cần đúng chuỗi hash trên từng panel, theo tên 000_predicted.json hoặc 000.json trở đi. Sai hash giữ BLOCKED_INPUT. Hai ngưỡng chỉ dùng để so sau khi fit.
* Phần liên kết cần roster.json có đúng hash G13 và bộ m20_metadata.json, reader_rapid_v5.json, reader_pp_v6.json trong research/evidence_contract/local/novelty_expansion/m20. Phải đóng băng toàn bộ khóa trước khi xem kết quả. Sáu ca ẩn và nhóm biên được đếm riêng. Phải đối chiếu nguồn cache độc lập trước khi nâng trạng thái liên kết.
* Phần kiểm tra hình học cần thêm 720 ảnh theo roster và 720 observations trong research/evidence_contract/local/g13/confirmatory. Đối chiếu nguồn, view hash, hộp từ token, vai trò, quyền sở hữu hộp và thứ tự. Mã dùng hình học và phát hiện đã lưu. Không tái chạy FastViT, detector hoặc KIE.
* Với --ocr cần đúng hash latin_PP-OCRv5_rec_mobile.onnx, v6_rec.onnx và v6_rec.yml theo confirmatory_lock.json. Chạy hai reader trên 1.644 crop kiểm tra và đổi sang hộp v5 ở những cặp shared đủ điều kiện. Kiểm tra same_prediction, same_correctness, same_t4 so với reads, báo sai lệch dù nhỏ. So sánh theo common_v5_box và common_v6_box ở cùng mẫu. Các bộ ba hits lần lượt dùng điểm cũ, rủi ro mới và tích. Fold dùng chữ hoa sau chuẩn hóa theo vai trò. Đây là phân tích thăm dò ở mức crop, không thay thế pipeline lịch sử. Nếu chỉ có cache, bỏ --ocr để kiểm tra phần có đủ dữ liệu.

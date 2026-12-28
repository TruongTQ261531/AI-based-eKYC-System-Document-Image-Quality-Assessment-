# Kiểm tra lại hình học G13 trên Windows

Dùng đúng checkout riêng đã tạo biên nhận Desktop11. Giải nén bên ngoài Git và mở PowerShell tại thư mục giải nén. Ưu tiên Python 3.11.4 x64 như G13. Nếu máy chỉ có Python 3.12, thêm -PythonVersion 3.12 và ghi nhận khác biệt này. Cần Python Launcher và quyền cài thư viện trong môi trường riêng.

~~~powershell
$repo = 'D:\laptrinhcuatao\Ekyc\versions\research-document-recovery'
.\Run.ps1 -Checkout $repo -OCR
~~~

Tùy chọn -OCR kiểm tra hình học trước khi nhận dạng, chỉ chạy tiếp nếu đủ 720 ảnh, 1.644 hộp và đúng model. Bỏ -OCR để chỉ kiểm tra hình học. Không chạy P4. Mỗi lần chạy tạo môi trường riêng trong LocalAppData.

Desktop11 dừng tại phép so sánh View. Mã mới tách lỗi hash reader, hash ảnh dựng lại và phiên bản thư viện. Đối chiếu phép biến đổi nghịch đảo của M20 trước, rồi thử viền trắng của G13 cho đúng hai chế độ biến đổi được hỗ trợ. Chỉ chấp nhận ảnh có kích thước và SHA-256 trùng hoàn toàn. Không chọn ảnh theo nhãn hoặc điểm OCR.

Tệp trả về chỉ gồm receipt.json và SHA256. Kiểm tra stage, reason, runner_line và completed nếu INCOMPLETE. Chỉ chia sẻ return12.zip sau khi kiểm tra. Giữ private_error.log, private_manifest.json, ảnh, văn bản, model và các tệp khác trên máy. Mã thoát 0 chỉ cho biết đã tạo biên nhận. Dừng nếu Manifest changed. Không hạ mức kiểm tra hash để ép chạy. Ngay cả khi hình học khớp, đây vẫn là dựng lại từ quan sát đã lưu, chưa phải chạy lại toàn bộ detector và KIE.

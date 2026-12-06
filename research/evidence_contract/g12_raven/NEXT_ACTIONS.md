# G12-R1 · Điểm tiếp tục

**Câu hỏi ưu tiên:** Có case ngoài G11 với hai cách binding/precision/provenance thật sự phù hợp evidence trước scoring, cùng paired outputs, và một kết luận đổi sau khi liên kết constraints ở cấp source? Chỉ phát triển paper G12 tiếp nếu dữ liệu trả lời được câu hỏi này hoặc nếu có một structural result khác biệt có thể kiểm chứng.

1. Ưu tiên catalog công khai chứa output cache đã license. API snapshot `run-llama/ExtractBench` trả revision `b774f42a251a0496c564c7bbcfad0d991ef5514e`, cây recursive không truncated, zero paths `output-pro/`, `*.result.json` hoặc `*.prediction.json` trong snapshot đó. Docs hiện hành và Hugging Face có schemas/answer keys. Chưa ghi nhận nguồn paired prediction cache khác đã được kiểm byte và terms. Khi có cache, pin hai manifest và kiểm join theo dataset revision, ID, field và configuration trước một case development.
2. Kiểm metadata của Chen trên Zenodo trước nếu thử hướng scorer integrity. Hai mã archive do chính bài ghi là `23290600` và `23290703`. Chỉ dùng data row khi điều khoản cho phép và chứng minh thêm được đóng góp ngoài replication. Tránh mở nhánh riêng nếu mục tiêu chỉ lặp lại Table 4.
3. Nếu case phù hợp, đối chiếu fixed all-frame, common support, native validation và SMT + exact denominator-stratified optimizer trên cùng domain. Ghi ít nhất một kết quả constrained và một sensitivity analysis bỏ một constraint có căn cứ, trước khi cân nhắc split theo document và preregistration.
4. Nếu tìm được source resolution thông thường đã xác định eligibility, ghi đối chứng loại tiền đề C cho chính corpus đó. Chọn hướng Paper B âm tính nếu có structured utility đủ rõ. Hủy claim theo C2-37 hiện hữu.

Lệnh phục hồi exact-check và replay đã nằm trong [README](README.md). Kiểm metadata công khai, không tải lại raw chỉ để tái tạo kết quả dev.

```powershell
foreach ($record in @('23290600','23290703')) {
    Invoke-RestMethod -Uri "https://zenodo.org/api/records/$record" -TimeoutSec 12
}
```

Phần cần chủ dự án chỉ phát sinh khi muốn dùng nguồn cần token/điều khoản, bổ sung quyền, hoặc chốt manuscript/track/submission. Không có yêu cầu ký mới, mua dịch vụ, mở G07B hay thay đổi trust trong checkpoint.

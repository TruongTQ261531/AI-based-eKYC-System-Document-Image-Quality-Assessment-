# G12.0 · Baseline và đối chiếu bằng chứng

Ngày 06/12/2026. HEAD ban đầu `a5ba5f3e5292f2a6ff691c87424f155910365a7f`. Đã fetch origin/main rồi fast-forward tới `98ce57ee4c3eaa2dd3490eb470b79a37330df494`. Delta chỉ thêm mục định hướng G11 trong README. Worktree đã có thay đổi local ở `production_trust.json` trước khi bắt đầu. Kiểm tra đường dẫn trên Git và bảo toàn thay đổi đó. AGENTS và PROJECT_SYNC_POLICY cho phép đồng bộ code, chứng từ tổng hợp và trạng thái. Tệp bàn giao chỉ được đọc local, SHA-256 `8fcdddf70aa5d6b1fd5a10561440cb131837346b9f5eb2c520ba93a1b20bd2b5`.

| Kiểm tra | Kết quả | Căn cứ |
| --- | --- | --- |
| Phân vùng G11 | Dev 24 profile, 960 hàng, 720 cặp, 240 thiếu. Final 192, 7.680, 5.760, 1.920. Node kiểm SHA, join theo case ID và hash, rồi xác nhận tập input hash dev và final rời nhau | [Receipt đối chiếu](historical-receipt.json) |
| Final đã ghép | 4.608 ineligible, 1.152 eligible, 4.224 fault, 1.536 nonfault. Đây là nhãn dựng theo generator | [Protocol G11](../experiments/g11_20261206/PROTOCOL.md) |
| Checked / asserted | Unsupported 1.152/4.608 và 2.880/4.608. Coverage 2.304/5.760 và 4.032/5.760. FAR 192/1.536 ở cả hai. Sensitivity 1.344/4.224 và 2.304/4.224 | [Receipt đối chiếu](historical-receipt.json) |
| Tám phương pháp | Node tái đếm tám bộ verdict đã lưu. Cheminfo TD3 và checked trùng 5.760/5.760. LMDX bằng aggregate, khác verdict ở 1.152 hàng. Code G11 dùng parser pinned, attributed text pinned, LMDX reimplementation và các biến thể kiểm soát | [Phương pháp](../experiments/g11_20261206/methods.py) · [Kết quả](../experiments/g11_20261206/RESULTS.md) |
| Hai thế giới cùng quan sát | 768 cặp synthetic, 192 profile × 4 chế độ. Cặp luôn đổi latent target, chỉ hai chế độ cho fault truth đối lập. Checked có 384 binary verdict sai trong thế giới hidden substitution | [Kiểm đếm Node](../experiments/g11_20261206/verify.mjs) · [Receipt đối chiếu](historical-receipt.json) |
| Che truth G11 | 1.920 nhãn che trong phần đã ghép, khác với 1.920 hàng thiếu đầu ra. Cận marginal của checked là FAR `[1/19, 5/12]` và sensitivity `[7/33, 11/26]` | [Receipt đối chiếu](historical-receipt.json) |
| Panel lịch sử | 37/37 đạt literal đã ghi, 0/37 đủ cấu trúc với comparator khóa. 11 source slot, 26 precision, 18 mock document IDs, 0 real paired D4 evaluations. Xem xét projection ngày có tính chẩn đoán, chính sách vẫn yêu cầu trường và precision gốc | [Receipt tổng hợp công khai](../human_gate/receipts/g04_5_20261128/compatibility.json) · [G05 v2](../paper/B_MANUSCRIPT_G05_V2_20261202.md) |
| P6 / P5B | P6 dùng lại 72 authored controls qua hai tier. P5B lưu 18.400 calibration + 36.800 held-out synthetic cohorts. Giữ `INFEASIBLE` dưới trần lịch sử và `NO_GO_SUPERIORITY` | [P6](../P6_D4_CHARACTERIZATION_VI.md) · [P5B](../P5B_STATISTICAL_CALIBRATION_VI.md) |

Số đếm từ hiện vật lưu đĩa được kiểm độc lập bằng Node v26.13.1 và phép đọc Python riêng. Verifier đọc đúng bốn tệp cuối trong mỗi archive theo SHA đã lưu. Lượt G12 chạy lại phép đếm, không chạy lại D4, OCR, training, G11 benchmark hoặc P5B. Dev replay sử dụng điều kiện eligibility có sẵn. Mã và nguồn Paper B G11 vẫn thuộc baseline lịch sử này.

Máy chạy Windows AMD64, Python 3.11.4, Node v26.13.1, Z3 4.15.4 từ wheel 4.15.4.0, 8 logical processors theo runtime, khoảng 25,2 GiB ổ D trống tại lần đo. Bộ kiểm synthetic chạy một process Python với SMT tuần tự, 35,8 s. Không ghi nhận peak RAM trong lượt này. Không xác nhận cỡ mẫu hiệu quả thực nghiệm từ tài nguyên máy.

Quyền sử dụng hiện tại đủ cho code, ví dụ tự tạo và lịch sử synthetic. Panel lịch sử chỉ dùng receipt tổng hợp. Không có căn cứ trong dữ liệu đầu vào G12 để kết luận split mới độc lập với training hoặc pretraining. Nguồn đánh giá thật, manifest train/tune và phạm vi quyền phải được đối chiếu theo từng corpus trước khi diễn giải. [Dữ liệu và điều kiện](DATA_AND_GATE.md)

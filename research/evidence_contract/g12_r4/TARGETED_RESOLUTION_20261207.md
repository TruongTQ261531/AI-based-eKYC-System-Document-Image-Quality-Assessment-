# G12-R4 · Kết quả kiểm khả năng thực nghiệm · 07/12/2026

Đồng bộ `main` tới `b440d7ee110bd3cd494f0ea0ed127a868d3f273d` trước khi kiểm. Đọc kết quả cơ cấu mẫu và dùng lại metadata đã pin. [Phân tích cơ cấu](COMPOSITION_SENSITIVITY_20261207.md)

| Câu hỏi | Kết quả |
| --- | --- |
| Tạo kết quả OCR/KIE ghép cặp từ ảnh DocXPand | `BLOCKED_BY_EVIDENCE`. Có runtime và nhãn, chưa lấy được một thân ảnh tài liệu đủ điều kiện trong ngân sách thử. |
| Tách overlap khỏi cỡ tập và cơ cấu khi đánh giá benchmark | `PASS_METADATA_ONLY`. Giữ đúng 3.446 ảnh test. Đối chứng cùng cỡ dùng chung 1.130 ảnh validation. Khớp cả scene train cho phép 58 ca overlap. Nới scene cho 1.892 ca và thay đổi số dòng ở 1.506 scene. Hiệu ứng trên model là `NOT_MEASURED`. |

## Vì sao dừng nhánh OCR/KIE

Release trả đúng HTTP 206 trên part 00 cho vùng byte 0–100.663.295. Prefix 96 MiB khớp prefix 48 MiB đã pin. Stream gặp bảy header JSON, header cuối nằm tại offset tar chưa nén 578.668.032. Không gặp header ảnh tài liệu hoặc thân ảnh nối với filename đã khai báo. Ảnh tài liệu nằm dưới cây `images/`. Cây `fields/` có các vùng ảnh rời và nằm ngoài kiểm tra. Upstream phát hành 12 phần của một luồng gzip, không thấy asset subset hoặc chỉ mục chọn tải từng ảnh. HTTP Range xác nhận đọc được đầu luồng. Chưa xác định byte bắt đầu của ảnh đầu tiên hay lượng dữ liệu tối thiểu để tới đó. [README và giấy phép](https://github.com/QuickSign/docxpand#docxpand-25k-dataset) · [Release v1.0.0](https://github.com/QuickSign/docxpand/releases/tag/v1.0.0) · [Biên nhận](targeted_docxpand_receipt.json)

CC BY-NC-SA 4.0 áp dụng cho release ảnh, với điều kiện ghi công, dùng phi thương mại và ShareAlike khi chia sẻ bản chuyển thể. Đợt này lưu thống kê và hash. Chưa kiểm đầy đủ lineage phông ảnh đối với tập đã phơi lộ và nguồn pretraining. Không lưu prefix nén hay ảnh. Mẫu minh họa trong bài không cung cấp cùng byte ảnh release cùng hợp đồng truth/filename để chấm cặp. [Bài gốc, §§3.3–3.5 và Phụ lục A](https://arxiv.org/html/2407.20662v1) · [Giấy phép](https://creativecommons.org/licenses/by-nc-sa/4.0/)

Đã import đường gọi OCR, KIE, hàm dựng view và phép đưa tứ giác về ảnh nguồn từ native pipeline. Hash khớp wheel RapidOCR 1.4.4, recognizer Latin v5 và hai localizer FastViT/LCNet. OnnxRuntime có CPU provider. Điều này xác minh preflight code và tài sản. Có thể tạo token/hộp ghép mới khi có cùng ảnh, ground truth và provenance đủ quyền. Hai biến thể recognizer trong cùng engine dùng chung detector và parser, nên chỉ kiểm được tính tái diễn trên ảnh ngoài với stack hiện tại. Xác nhận xuyên implementation cần thêm một native OCR/KIE stack có cùng endpoint. Đợt này tạo 0 phiên ONNX, 0 reader call, 0 kết quả OCR/KIE và 0 lượt fit. [Biên nhận runtime](targeted_docxpand_receipt.json)

Nếu xuất hiện một subset hợp lệ, trước khi đọc output cần pin byte và lineage theo tài liệu/scene, kiểm native role, precision và visibility của từng trường, rồi khóa mẫu số ghép và cách xử lý thiếu truth/thiếu output. So raw với rectified native trên chính cặp ảnh, dùng homography ngược cho chuẩn hóa tứ giác. Tách đối chiếu thay đổi OCR khỏi đối chiếu dùng lại **cùng** token với frame khác. Dùng paired regression trên truth cố định, báo cả đúng→sai và sai→đúng. Phương án này chưa được khóa hoặc chạy vì chưa có panel đủ điều kiện. [Cổng bằng chứng](INDEPENDENT_EVIDENCE_GATE.md)

## Quyết định về benchmark và Paper B

Thiết kế A/B/C sử dụng cùng test, một arm purge nghiêm ngặt và một arm cùng tài nguyên với arm purge. A−B đo thay đổi của cả cấu hình. C−B đo hiệu ứng chính sách khôi phục overlap có điều kiện trên 58 ca khớp được. Cần ảnh hợp lệ và pilot đo throughput trước khi cân nhắc 9 lượt fit. Độ bất định, độ nhạy và ý nghĩa của hiệu ứng thực tế chưa đo. [Thiết kế, endpoint và cách tính chi phí](FIXED_TEST_DESIGN_20261207.md)

Kết quả mới là giới hạn thực nghiệm cụ thể của DocXPand khi giữ bất biến phân bố scene và các biến đã ghép. Nó minh họa sự đánh đổi giữa kiểm soát composition và cường độ overlap. Chưa xác lập cơ chế tổng quát, phương pháp mới hay hiệu ứng model. Giữ `NOVELTY_NOT_ESTABLISHED` và `RESEARCH_SUBMISSION_HOLD`. G11, RQ1–RQ3, frozen evidence, D1–D3, C2-37, G09 và các quyết định phát hành được giữ nguyên.

## Tái lập

Lệnh đã chạy ở root worktree. File cache thứ hai chỉ sinh nếu đọc được ảnh đủ điều kiện. Biên nhận trong Git chứa aggregate, quyết định và kết quả preflight trên Python 3.11.4. Lệnh chỉ tải phần đầu đã giới hạn, không có model call.

```powershell
New-Item -ItemType Directory -Force research/evidence_contract/local/g12_r4/targeted | Out-Null
python -B research/evidence_contract/g12_r4/targeted_docxpand.py --receipt research/evidence_contract/local/g12_r4/targeted/probe.json --local-prefix-if-eligible research/evidence_contract/local/g12_r4/targeted/docxpand-prefix.bin
```

Đã chạy fixture tổng hợp cho khớp scene, purge validation, từ chối split trùng và filename trùng, loại ảnh vùng `fields/` và phát hiện prefix thiếu byte. Kiểm JSON biên nhận bằng kết quả chạy tại local và tính lại workload ba arm. Git blob của bản G11 khớp `302fc4795e2045f7ac17ef9e5738c0f451ca4a26`.

Checkpoint cuối đợt đóng nhánh xác nhận vì thiếu panel ảnh ghép được. Chỉ mở lại khi có một subset hợp lệ truy cập được với chi phí rõ ràng. Không cần lặp audit metadata hay chạy lại dữ liệu đã xem. [Checkpoint](TARGETED_EXECUTION_STATE.md)

# Cổng bằng chứng độc lập · G12-R4

## DocXPand-25k v1.0.0

**Đạt cho kiểm toán metadata của release. Chưa đạt cho thực nghiệm xác nhận OCR→KIE.** Thăm dò bằng HTTP Range trên part 00 của release. Tải 48 MiB vào bộ nhớ để đọc bốn thành phần JSON trong luồng gzip. Chương trình dừng sau khi đọc xong nhãn, không giải nén ảnh ra đĩa. Mười một phần đầu có cùng kích thước 1.572.864.000 byte, phần cuối 1.040.571.661 byte. Prefix và biên nhận đều đã pin. Bộ nhãn và ảnh được tác giả công bố dưới CC BY-NC-SA 4.0. Giấy phép MIT áp dụng cho mã generator. Phép kiểm trong phạm vi nghiên cứu này chỉ lưu thống kê và hash. [Release và giấy phép](https://github.com/QuickSign/docxpand/releases/tag/v1.0.0) · [Bài gốc, §§3.3–3.5 và 4.1](https://arxiv.org/html/2407.20662v1)

| Điều kiện | Đã xác minh | Còn thiếu để chạy xác nhận |
| --- | --- | --- |
| Nhóm document và scene | Đủ bốn JSON, 24.994 dòng trong file gốc được nối đúng một lần qua ba split. Chữ ký ghép dùng UID, template, phía và scene. Generator sinh một UUID trước vòng lặp hai mặt. 9.498 cặp cùng UUID có một front, một back và cùng template nền. | Phải chọn split mới theo document ID và các cụm scene, kiểm nguồn độc lập với V3/V4 và với lịch sử huấn luyện của reader được chọn. Có 4.157 cặp mặt nằm khác split. |
| Truth của trường | Mẫu khả thi cố định 128 dòng đầu có 66 giá trị cho mỗi khóa `birth_date`, `document_number`, `expires`. Cả 198 có đa giác hữu hạn, diện tích khác 0, nằm trong [0,1]. Tọa độ thực tế là chuỗi số. Nguồn giá trị là generator, độc lập với pipeline đang nghiên cứu. | Vẫn cần ánh xạ trường, độ chính xác, kiểm cảnh khuất và phân biệt nguồn thân thẻ/MRZ. Có tọa độ không khẳng định người đọc được giá trị. 128 dòng chỉ gồm hai loại mặt, dùng để kiểm định dạng. |
| Đầu ra ghép và hệ tọa độ | Archive có nhãn ảnh, góc tài liệu và vùng trường. Kiểm release không thấy gói đầu ra OCR/KIE ghép để tái lập thí nghiệm. | Cần hai pipeline hoặc hai phiên bản thực sự độc lập với baseline eKYC. Cần đầu ra token/hộp có tag frame, affine hoặc homography đã pin, ground truth đúng endpoint và nhật ký nguồn. Góc của tác giả dùng cho đối chứng oracle nếu có, với phân tích riêng về quyền và giả định. |
| Phạm vi sử dụng | Tác giả mô tả tên và số được sinh, tài liệu mẫu được ghép lên phông đã qua kiểm tra. Phép xem nhãn không cần dữ liệu người dùng dự án. | Chưa kiểm đầy đủ lineage ảnh phông, quyền phát hành tệp phái sinh, ảnh thật ngoài pipeline hoặc khả năng khớp ngẫu nhiên với các mẫu nghiên cứu trước. |

## Đối chứng và nguồn dự phòng

| Nguồn | Phân loại | Lý do |
| --- | --- | --- |
| V3/V4, MIDV-2020 đã dùng và MIDV-UP | Exploratory đã phơi lộ | V3/V4 chia sẻ 24 physical ID theo audit R3 dù hash ảnh khác nhau. MIDV-UP công bố kết quả nhận dạng và review nhưng thiếu đủ kết quả theo semantic comparator. Quét tên tệp cache/data/results, các manifest/receipt liên quan và Git log không thấy DocXPand/IDNet chạy trong dự án. Kết quả quét này có phạm vi, không xác lập pretraining disjointness. [Audit R3](../g12_r3/VALIDATION_STATE.md) |
| DocTR v1.1.0 | Đối chứng implementation | Thư viện và PR công khai cho phép xác minh chuyển hộp về ảnh gốc. Phép chạy R4 dùng hình học số, không có ảnh hoặc ground truth KIE mới. [Release docTR](https://github.com/mindee/doctr/releases/tag/v1.1.0) |
| IDNet-2025 | Nguồn dự phòng chưa đạt | Metadata pin `f62be958aa084401f79f31f87ad11bcaf5a994bf` ghi CC BY 4.0. Root release gồm tar nén theo nước và scan, archive model. Tệp nhỏ nhất trong các tar dữ liệu dương được liệt kê là 1.354.221.557 byte. Chưa thấy manifest nhỏ riêng với nhóm và native output. Metadata và chủ đề giả lập giấy tờ chưa xác minh nối được test theo document ID, scene và trường. Không đụng arm tổng hợp gian lận. [Danh mục đã pin](https://huggingface.co/datasets/cactuslab/IDNet-2025/tree/f62be958aa084401f79f31f87ad11bcaf5a994bf) |
| KoDocXAI, ConfBench, DocILE | Đối chiếu học thuật hoặc exploratory khác endpoint | Lớp KoDocXAI không có ảnh/chữ/hộp nguồn. ConfBench dùng hóa đơn và không có gói ghép phù hợp. DocILE cung cấp OCR DocTR theo document và baseline trên nghiệp vụ hóa đơn, dữ liệu tải theo token. Cả ba chưa cung cấp cùng trường native, cặp hệ tọa độ và độc lập nguồn cho claim eKYC. [Đối chiếu chi tiết](PRIOR_ART_COMPARISON.md) |
| SIDTD | Loại khỏi nhánh hiện tại | Mục tiêu của dữ liệu là phát hiện giả mạo và có lineage MIDV. Nhãn giả mạo nằm ngoài estimand lỗi parser theo cùng trường. [Bài gốc](https://www.nature.com/articles/s41597-024-04160-9) |

**Cổng trước khi mở xác nhận.** Cần một panel đủ quyền, có lineage theo mẫu và phông, đầu ra native đã ghép và ground truth trường đúng ngữ nghĩa. Khi có panel, chốt theo document/scene cluster trước khi xem output, chọn primary critical-field correct→wrong trên mẫu ghép. Chạy native, normalize thông thường, contract xác nhận frame, paired diff và 2×2. Đếm cả cải thiện và lỗi mới, giữ UNKNOWN nếu không đủ nguồn. Chỉ thêm phương pháp riêng khi có một residual effect vượt đối chứng và có tiêu chí bác bỏ khóa trước. Đợt này chưa khóa confirmatory protocol vì điều kiện đầu vào còn thiếu.

## Cách kiểm lại phép khả thi

Chạy tại root research worktree. Hai lệnh DocXPand cần mạng để đọc prefix công khai. `probe_geometry.py` cần file nguồn `doctr/models/predictor/base.py` từ commit `2d8e244bd051634704ed9e69a70dd975ce166c78` lưu tại `research/evidence_contract/local/g12_r4/doctr_predictor_base_1.1.0.py`. Hàm tự kiểm SHA-256. [Nguồn docTR đã pin](https://github.com/mindee/doctr/blob/2d8e244bd051634704ed9e69a70dd975ce166c78/doctr/models/predictor/base.py)

```powershell
python -B research/evidence_contract/g12_r4/probe_docxpand.py
python -B research/evidence_contract/g12_r4/audit_docxpand_split.py
& .venv/Scripts/python.exe -B research/evidence_contract/g12_r4/probe_geometry.py
```

[Schema receipt](docxpand_schema_receipt.json) · [Split receipt](docxpand_split_receipt.json) · [Geometry receipt](geometry_receipt.json)

**Kết quả bổ sung.** Phương án giữ test và lọc tập phát triển DocXPand bảo toàn 15 lớp mặt, nhưng tính mới về KIE vẫn cần kiểm trên đầu ra ghép. Bộ OCR độc lập đã phát hành cờ chấm trước/sau và vẫn thiếu token/hộp. Preview IDSpace có nhãn và bốn góc nhưng không nối được hai view EST. [Nghiệm thu, lệnh và biên nhận bổ sung](CONTINUATION_20261207.md)

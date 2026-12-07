# G12-R4.5 · Pilot cơ chế trên archive Docling

**Quyết định.** Đóng nhánh sau pilot. Có bằng chứng thực nghiệm cho một trường ngày sinh nhạy với tọa độ trong parser theo dòng của dự án. Chuẩn hóa hộp của OCR skew không khôi phục trường đã mất. Endpoint số giấy tờ không có kết quả đúng ngay ở clean, nên pilot không xác nhận được cơ chế thuận nghịch R3 ở endpoint chính. Giữ `NOVELTY_NOT_ESTABLISHED` và `RESEARCH_SUBMISSION_HOLD`. [Giao thức đã khóa](DOCLING_MECHANISM_PROTOCOL_20261207.md) · [Biên nhận pilot](docling_mechanism_receipt.json)

## 1. Acquisition và kiểm chứng native archive

GitHub `9e73af142a22bfc4ab3e2f9ffbd58cd0e5d4bcee` khớp cây và Git blob của nguồn phương pháp, manifest và report. Hugging Face `16f334a2bb9f181533baf3880c6e26233993f33e` phát hành riêng ground truth (1.510.373 byte) và predictions (2.364.089 byte). Cả hai HTTP 200, SHA-256 khớp metadata LFS. GritWorks cấp CC BY 4.0 cho dữ liệu synthetic, Apache-2.0 cho mã benchmark, quyền của logo bên thứ ba thuộc chủ thể tương ứng. Phân tích dùng output và nhãn, chỉ đưa aggregate và hash vào repo. [Mã tác giả và giấy phép](https://github.com/darshilbabel/docling-degraded-scan-bench/tree/9e73af142a22bfc4ab3e2f9ffbd58cd0e5d4bcee) · [Dataset đã pin](https://huggingface.co/datasets/Gritworks/docling-degraded-scan-bench/tree/16f334a2bb9f181533baf3880c6e26233993f33e) · [Nguồn mẫu KYC](https://gritworks.ai/resources/free-datasets/kyc)

Ghép chính xác 12 đầu ra theo engine × document × clean/skew với truth và manifest. Ba source pages thuộc ba tài liệu, cùng một hồ sơ fictional theo nguồn và có ngày sinh nhất quán. Manifest dự án V3/V4 chỉ ghi các họ mẫu do dự án tạo và MIDV. Kết luận nguồn công bố khác họ, còn trùng byte ảnh, lịch sử huấn luyện và số lần xuất hiện của layout trong pretraining chưa được kiểm. Ngày VIZ có precision đến ngày và năm bốn chữ số. Hai dòng MRZ trong passport không dùng làm truth VIZ. Áp lại RNG và affine theo mã nguồn của tác giả cho sai lệch đỉnh tối đa 0,00499 px. Ba correction của passport được giữ nguyên và ảnh gốc không được xem lại để phân xử nội dung. [Biên nhận archive](docling_archive_receipt.json)

| Reader và điều kiện | Raw EM-region / 27 | Raw EM-anywhere / 27 | DocLang body / 27 | `document_text` / 27 |
| --- | ---: | ---: | ---: | ---: |
| OCRmac clean | 23 | 24 | 24 | 16 |
| OCRmac skew | 24 | 25 | 25 | 17 |
| RapidOCR clean | 21 | 23 | 23 | 15 |
| RapidOCR skew | 21 | 23 | 23 | 15 |

Khớp từng cờ **216/216** ở 108 lượt trường của clean/skew. EM-region dùng substring trên vùng nhãn đã pad. EM-anywhere dùng substring trên text ghép từ raw cells. DocLang body lấy cả phần XML text sau thẻ `location`, cho đúng cùng cờ anywhere trên subset. Bản xuất text `document_text` chấm thấp hơn ở cả bốn nhóm. 12 tệp DocLang đều không có thẻ key–value. Do đó cả ba dạng cờ literal đều chưa đo quyết định cấp giá trị cho role native. [Mã chấm và các lựa chọn biểu diễn](https://github.com/darshilbabel/docling-degraded-scan-bench/blob/9e73af142a22bfc4ab3e2f9ffbd58cd0e5d4bcee/scripts/run_eval.py) · [Biên nhận archive](docling_archive_receipt.json)

## 2. Pilot khóa trước kết quả

Hai bản xuất OCRmac và RapidOCR là OCR thực đã lưu của benchmark. Hai parser project dùng lại output đó để đo khả năng tích hợp. Ground-truth boxes chỉ kiểm affine và chấm vùng. Can thiệp giữ nguyên thứ tự text/confidence trong 12 lượt đổi frame. Một box zero-area được giữ khi chấm raw EM và bỏ đồng nhất trong các nhánh hậu xử lý; giữ nguyên các hộp còn lại, kể cả hộp vượt biên hợp lệ. OpenCV khớp phép tính độc lập và vòng affine đảo với sai lệch tối đa 4,55 × 10⁻¹³ px.

| Clean → skew theo đúng frame | Đúng→đúng | Đúng→sai | Sai→đúng | Sai→sai |
| --- | ---: | ---: | ---: | ---: |
| Số giấy tờ, layout KIE · 6 cặp | 0 | 0 | 0 | 6 |
| Số giấy tờ, parser theo dòng · 6 cặp | 0 | 0 | 0 | 6 |
| Ngày VIZ, layout KIE · 12 cặp | 1 | 1 | 0 | 10 |
| Ngày VIZ, parser theo dòng · 12 cặp | 0 | 2 | 0 | 10 |
| OCR vùng, chín role trọng yếu × hai reader | 17 | 0 | 1 | 0 |

- **Số giấy tờ.** Cả sáu cặp document×reader có literal số giấy tờ trong ít nhất một line ở cả clean/skew. Tất cả literal số có định dạng alphanumeric chứa chữ số. `id_number` thiếu trong mọi arm của cả hai parser. Hiệu ứng sàn khiến endpoint chính không kiểm được hao hụt từ mức đúng ban đầu. Chênh lệch literal–role là kết quả có thể tái lập trên panel này.
- **Ngày sinh trên bằng lái.** Parser theo dòng trích đúng từ clean cả hai reader. Chỉ xoay hộp clean sang frame skew làm mất trường ở cả hai, dù text/confidence giữ nguyên. Kết quả này xác định tọa độ đủ gây lỗi cho cùng trường trong hai bản OCR của **một** tài liệu. Chuẩn hóa hộp của bản OCR skew thật không phục hồi được. Layout KIE giữ được OCRmac. Với RapidOCR, layout KIE mất trường ở skew thật, nhưng xoay hộp của clean không tái tạo lỗi và inverse của skew không sửa được. Đây là khác biệt giữa hai output OCR và cách parser xử lý chúng. Phép thử không cô lập được phần thay đổi nhận dạng, segmentation hoặc liên kết các line cho ca này.
- **Nhận dạng và chấm vùng.** Lượt sai→đúng là literal ngày sinh passport ở RapidOCR skew. Raw line witness và chấm vùng cùng tăng, trong khi cả hai parser vẫn thiếu trường. Với skew ở cả hai reader, 18/18 lượt trường trọng yếu đúng ở frame native, khi giả ghép skew boxes với truth clean và sau chuẩn hóa. Padding và độ xoay của panel là điều kiện của phép đo. Cổng ràng buộc ID trang, frame và kích thước chặn 6/6 ghép sai có chủ ý, cho qua 18/18 ghép hợp lệ. Việc chấm vùng tình cờ cho cùng cờ không xác nhận frame đúng.

## 3. Phạm vi đóng góp và quyết định

| Đối chiếu | Diễn giải |
| --- | --- |
| G11 frozen test-oracle | Chênh lệch giữa literal có mặt và native cấp đúng role là minh họa ngoài nguồn cũ. Những mẫu này thiếu reference tương thích với frozen comparator và fault truth của G11, nên không thay thế endpoint, prevalence hoặc kiểm superiority. [G11 results](../experiments/g11_20261206/RESULTS.md) |
| G12-R3 | R3 khôi phục và tái tạo thuận nghịch 17 lỗi trong layout hai cột. Pilot chỉ tái hiện chiều gây mất một role ngày sinh khi dùng cùng clean tokens trong parser theo dòng. Không có ca thuận nghịch trên panel, endpoint ID bị sàn. [R3](../g12_r3/VALIDATION_VI.md) |
| OCR-D và docTR | OCR-D đã yêu cầu gắn tọa độ với ảnh tham chiếu và mô tả phép tái chiếu khi đổi ảnh. docTR đã thêm tùy chọn đổi ngược tọa độ khi straighten. Frame binding, affine và kiểm round-trip thuộc nhóm đối chứng chuẩn. [OCR-D §19](https://kba.github.io/en/workflows.html#step-19-adaptation-of-coordinates) · [docTR #2108](https://github.com/mindee/doctr/pull/2108) |
| KoDocXAI | Đã dùng jitter và swap bbox để can thiệp geometry trong KIE trong khi giữ text, với endpoint xác suất attribution trên mẫu hành chính Hàn Quốc. Pilot chỉ thêm quan sát trên một tài liệu KYC và một parser, cùng điểm exact cấp role. [KoDocXAI §§3.3.3, 3.4, 4.4](https://www.mdpi.com/2076-3417/16/21/10836) |
| Paired/factorial thường | Bảng cặp phát hiện chuyển giá trị. So hai frame trên cùng token và giữa hai parser cô lập một lỗi mà bảng native đơn lẻ chưa quy nguyên nhân được. Các đối chứng thường đủ cho kết luận này. [Ma trận đã khóa](DOCLING_MECHANISM_PROTOCOL_20261207.md) |

**`SUPPORTED`** cho parity archive và quan sát literal vượt tỷ lệ cấp role trên panel. **`PARTIALLY_SUPPORTED`** cho cơ chế tọa độ trên trường ngày sinh của parser theo dòng. **`REFUTED`** cho dự đoán corrective affine đơn thuần sẽ phục hồi ca ngày sinh đã mất trên panel. **`BLOCKED_BY_EVIDENCE`** cho tái lập thuận nghịch ở endpoint số, kiểm KIE độc lập và suy rộng quần thể. **`NOT_NOVEL`** cho phương pháp kiểm frame, chuẩn hóa và thiết kế factorial. Kết quả đủ làm ví dụ chẩn đoán có giới hạn, chưa đủ thành đóng góp độc lập cho EASE Research Papers. Đóng nhánh này sau khi lưu bằng chứng. G11, RQ1–RQ3, frozen evidence và các quyết định phát hành được giữ nguyên.

## 4. Tái lập

Chạy từ root worktree. Lệnh fetch lấy hai ZIP và các tệp xác minh đã pin. Hai lệnh Python module chỉ xử lý cache. Hai lần chạy pilot cho biên nhận byte-identical. Runtime Python 3.11.4, NumPy 2.4.6, OpenCV 5.0.0 và SciPy 1.17.1. Số ảnh tải, lượt OCR mới và lượt huấn luyện đều bằng 0. Kho Git chứa mã, giao thức và aggregate.

```powershell
$cache = "research/evidence_contract/local/g12_r4/docling"
python -B research/evidence_contract/g12_r4/fetch_docling_pilot.py $cache --hf-revision 16f334a2bb9f181533baf3880c6e26233993f33e
& .venv/Scripts/python.exe -B -m research.evidence_contract.g12_r4.verify_docling_archive $cache --receipt "$cache/archive_verification.json"
& .venv/Scripts/python.exe -B -m research.evidence_contract.g12_r4.run_docling_mechanism $cache --receipt "$cache/mechanism.json"
```

Mốc khóa đã push trước khi chạy parser ở `98e91c949e02d344928baec73b08c96e7dc452bf`. Chẩn đoán theo role thực hiện sau khóa chỉ giải thích ba dạng chuyển đã thấy. [Checkpoint](DOCLING_PILOT_STATE_20261207.md)

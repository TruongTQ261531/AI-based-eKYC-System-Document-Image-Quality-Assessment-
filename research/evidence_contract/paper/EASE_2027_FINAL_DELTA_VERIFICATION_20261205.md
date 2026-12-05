# EASE 2027 · Kiểm delta và bản dựng ẩn danh sửa đổi · 05/12/2026

**PASS · Kiểm delta và bản dựng cho tác giả đọc.** `RESEARCH_SUBMISSION_HOLD` / `NOVELTY_NOT_ESTABLISHED` / `NOT_SUBMISSION_READY`. Kiểm bản sửa `bb87e88c4ef3364db180d4ff6585524799e00ab6` so với `c07e0a91c7a463e9afa0f47ee17dfd29f1f08b69` sau khi fast-forward tới `7f7480bc16b93551fa9edac4518fcec06a805606`. Blob manuscript ở revision và origin/main đã fetch cùng khớp `566becc9bc4f14d161c724bb691db22090c3bae3`. Tiêu đề, abstract, RQ1–RQ3 và cả sáu bảng Markdown giống hệt bản trước, gồm bốn bảng kết quả định lượng. Giữ nguyên nội dung sáu bảng TeX đã kiểm. Bản dựng giữ tiêu đề và abstract từ TeX cũ. Tệp dữ liệu, comparator, giao thức và kết quả lưu đứng ngoài diff. [Manuscript](B_MANUSCRIPT_SCIENTIFIC_FINALIZATION_20261204.md) · [Issue map](EASE_2027_REVIEWER_ISSUE_RESOLUTION_20261205.md) · [Phản biện bản trước](EASE_2027_FINAL_PEER_REVIEW_20261205.md) · [Receipt G10 trước](g10_final_20261205/REVIEW.md)

## Xác minh các điểm sửa

| Mục | Trạng thái | Bằng chứng và giới hạn |
| --- | --- | --- |
| P0.1 | **PASS** | Data Availability ở tr. 8 sau Conclusion, trước References. Tách dữ liệu nguồn/chi tiết bị giới hạn khỏi gói tái lập nội bộ. Gói vẫn chờ quyết định về phiên bản, quyền, ẩn danh và notices. Thực tế access tại lúc nộp **NOT_VERIFIABLE**. [G09 scope và giới hạn](../replication/g09_20261129/PRIVACY_AND_RELEASE_SCAN.md) |
| P0.2 | **PASS** | §3.3 hiện rõ ở tr. 3, ràng AI use với fixtures, kiểm đếm/giải tích, bản tóm tắt đã lưu, receipt lịch sử và checks bản dựng. Giữ lịch sử model và mức xác minh người chưa rõ. Trách nhiệm tác giả trên phiên bản thực nộp và lịch sử prior/parallel submission **NOT_VERIFIABLE** trong lần kiểm này. [Provenance đã chốt](g10_v4_20261203/PROVENANCE.md) |
| C1 | **PASS** | §4.3 và §5 đối chiếu hai predicate đã lưu. 37 pass TD3 theo syntax, date và check digits của profile, 0 đạt native field/precision. Runtime agreement với giá trị khai báo là điều kiện riêng. Câu suy từ checksum-only đã được loại. [Audit G04.5](../G04_5_C2_37_COMPATIBILITY_AUDIT_VI.md) |
| C2 | **PASS** | §3.4 tr. 3–4 khớp các ô conditional trên fault/nonfault, phần chia truth, defaults, ID/template copy, guards và independent unit. V3 bootstrap dùng physical ID, hai thủ tục còn lại gom theo template nếu có. Khớp 46/46 seed lưu qua hai pha với stage seed và bốn byte đầu SHA-256 UTF-8, đúng archived runtime. Giữ FAR reduction **> 0.05**, hai ngưỡng còn lại ≥ 0.80, ba cận cùng cohort, isolated/joint nulls, Wilson pointwise, cả hai pha, fixed-grid stop và abort khi gặp luật joint bất khả thi ngoài dự kiến. Đọc dữ liệu lưu cho thấy cả ba phương pháp `INFEASIBLE` ở hai pha. Chi tiết cả lưới stress vẫn nằm ngoài PDF. [Design](../execution/master_01/p5b_calibration_20261121/design.json) · [Generator](../oracle_reliability/p5b_simulation.py) · [Inference](../oracle_reliability/protocol_v4_candidate.py) · [Runtime receipt](../execution/master_01/p5b_calibration_20261121/receipt.json) |
| C3 | **PASS** | §4.3 ghi 45→37 theo quyền, 18 physical IDs, join bằng ID và SHA-256 ảnh trước, phạm vi native annotation, provenance MIDV-2020/CC BY-SA 2.5 và giới hạn quyền upstream. Receipt ghi 0 lần mở kết quả assessor và 0 real D4 comparisons. [Aggregate G04.5](../human_gate/receipts/g04_5_20261128/compatibility.json) · [Đánh giá quyền nguồn](../C2_37_D10_REASSESSMENT_20261129.md) |
| C4 | **PASS** | §§1, 5 và Conclusion giữ ba quyết định về eligibility, nhận dạng hiệu ứng khi rút verdict và hiệu chuẩn. 0/37 chặn phép so sánh tại target đã khóa. Shared-resolver parity và lợi ích tăng thêm chưa đo được vẫn được nêu. [Issue map](EASE_2027_REVIEWER_ISSUE_RESOLUTION_20261205.md) |
| C5 | **PASS** | §7 giữ 153 pass và một lỗi local-overlay, 144 pointwise comparisons và 224 targeted tests với tracked trust, 9/194 saved-output checks. Scope G09 và kiểm trước được ghi trong receipt. [Receipt G10 trước](g10_final_20261205/REVIEW.md) |
| C6 | **PASS** | Coverage trên matched frame, FAR và sensitivity trên truth class có nhãn. Bảng 4 và đoạn dẫn dùng 1.600 cho joint pass/false pass và mẫu số conditional coverage lần lượt là 1.599, 1.599 và 1.600. Rare-fault 0 issued mỗi phương pháp, coverage không xác định. Bảng 5 giữ nhóm ứng viên rời nhau, physical IDs có thể giao nhau. [Held-out](../execution/master_01/p5b_calibration_20261121/held_out.json) · [Aggregate G04.5](../human_gate/receipts/g04_5_20261128/compatibility.json) |
| C7 | **PASS** | Entry 21 của Markdown sửa tên tác giả, chính là citation [17] đã đúng trong BibTeX tái dùng. Source key 20 của Jiang là [10] trong PDF và giới hạn full text vẫn ở §6. Cả 22 citation resolve. [Bibliography audit](g10_v4_20261203/BIBLIOGRAPHY.md) |

Trong TeX local, dùng `\ell` cho xác suất rút alarm có điều kiện fault, trình bày phân số `x` riêng và làm rõ multiplier mặc định, random copy theo cả cụm, hai xác suất template và stop rule từ design. Diễn đạt ba cận một phía trong cùng cohort để tránh hàm ý simultaneous interval coverage. Làm rõ mẫu số coverage trong đoạn định nghĩa. Thay các nhãn mốc nội bộ bằng vai trò trong bài và bỏ ghi chú phát triển. Các chỉnh sửa này chỉ nằm ở bản dựng local, giữ nguyên blob manuscript, các bảng và ngưỡng.

## Receipt bản dựng và kiểm PDF

- PDF local tại `research/evidence_contract/local/g10_revised_20261205/main.pdf`. **9 trang, US Letter, 140.948 byte**. Trang 1–8 có nội dung. References bắt đầu ở tr. 8 và là nội dung duy nhất ở tr. 9. Đạt giới hạn 10 trang nội dung cộng tối đa 2 trang chỉ references. Dùng `acmart` 2.22, tùy chọn `sigconf,review,anonymous` và dòng hội nghị EASE 2027. [CFP Research Papers](https://conf.researchr.org/track/ease-2027/ease-2027-papers)
- Tectonic `0.17.0+20260731`, lệnh `tectonic --only-cached --keep-intermediates --keep-logs main.tex`, chạy thành công với `TECTONIC_CACHE_DIR` trỏ tới cache TeX local của dự án. Lần gọi đầu với cache mặc định trả exit 101 vì bundle chưa có trong cache đó. Bundle `v33` đã xác minh của dự án được dùng cho bản cuối. Poppler 26.11.0, render cả 9 trang ở 116 dpi rồi kiểm bằng mắt. Kiểm metadata/XMP, annotations và text bằng pypdf 6.21.4 và pdfplumber 0.11.9.
- **PASS** phương trình và ký hiệu tr. 4–5, Bảng 1–6, captions và mẫu số. Bảng 6 được dàn ở đầu tr. 8. Kết luận bắt đầu ở tr. 7 và kết thúc trước Data Availability ở tr. 8. Bảy fonts nhúng, PDF Author trống, XMP author chỉ ghi `Anonymous Author(s)`, 22 URI phân biệt và 28 URI annotations khớp tập link của PDF trước. Kiểm text và metadata cho dấu hiệu danh tính/đường dẫn cục bộ, không thấy marker. PDF có 0 attachment/form hoặc link gói tái lập.
- **PARTIAL** về metadata thư mục tài liệu tham khảo: 14 cảnh báo BibTeX phụ, cùng nhóm với bản trước. Còn cảnh báo underfull spacing và PDF chưa gắn thẻ. Không có unresolved citation, missing glyph, overfull box hoặc lỗi bố cục khi xem render. Tệp local đi kèm gồm TeX, BibTeX, build log và receipts đủ để đối chiếu đúng bản dựng.

| Hiện vật | SHA-256 |
| --- | --- |
| Manuscript blob bytes tại bb87e88 | `17a3498468f3913abd4efac990f64b97dfc1f85032acd618e5d567b2ac9006a1` |
| `main.tex` | `791b846c1e314ce286c50d23ab0f0fb3371565295ed5f9cd1c2292a93a2fe900` |
| `references.bib` | `ab7925b7936fe5d42bb100eeb97973ff757c61c9378203eebc837e934b6b607f` |
| `acmart.cls` | `240f8f02aeda394e2912b75751d0cbb671f59159001fc09d6bef682093df4f1b` |
| `ACM-Reference-Format.bst` | `7a1307213cd4bb8661530587293578fe9b32fcd47040bebd2de0b423135b8765` |
| `generate.py` | `fe1041128f8373157a4df11a286f9e3e2d4ffe8133e2022c059015b74f769aec` |
| `build.log` | `1f4c383adddb71114ce48c607a9330d46e40aee762f7fa92351c7e0f6a2f0e97` |
| PDF mới | `0ca5620db41ba661e27aa08a63bb1136e136ab5224576f44ae99fee66da9e458` |
| PDF G10 trước, kiểm lại tại vị trí cũ | `1a040eec5c7df7671ec7fee864da34877b6a18ee4f4948d1be355536834d46f0` |

## Giới hạn còn lại

Giá trị tăng thêm của checklist, novelty, natural reader efficacy và mức sát thực của mô hình chưa được xác lập. P5B giữ `INFEASIBLE` cho ba thủ tục và thiết kế đã lưu. Tính khả thi vận hành và quyền mở gói reviewer-facing vẫn nằm ngoài lần kiểm. Weak Reject của bản trước là lịch sử. Công việc lần này chỉ đọc delta, bộ đếm/seed đã lưu và kiểm bản dựng mới. `GO_PREPARATORY_ONLY`, `NO_GO_SUPERIORITY`, G09 `RELEASE_PENDING` và các quyết định deferred giữ hiệu lực. Mốc tiếp theo là tác giả đọc bản local và quyết định riêng về việc nộp.

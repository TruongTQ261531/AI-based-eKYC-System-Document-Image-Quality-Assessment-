# G11 · Kiểm bản PDF author-review v01 · 07/12/2026

**PASS_AUTHOR_REVIEW.** Build từ `9c303e9d4d8f6ab09b727f24d931951ba140d686` bằng nguồn G11 nguyên byte. PDF local có **10 trang**, gồm **9 trang có nội dung chính** và **1 trang chỉ chứa tài liệu tham khảo**. Đã render và xem đủ 10 trang. [Biên nhận build](build-receipt.json)

- PDF trong worktree ở `research/evidence_contract/local/g11_author_review_20261207_9c303e9_v01/G11_author_review_v01.pdf`.
- SHA-256 PDF `eb53452e42e024ec7ef44076e9b96ff380e91f65e23dba001b3b1943968e9e50`.
- Kết quả trang áp dụng giới hạn Research Papers của EASE 2027, tối đa 10 trang nội dung và tối đa hai trang thêm nếu chỉ chứa tài liệu tham khảo. Cấu hình `sigconf,review,anonymous` và thông tin hội nghị khớp CFP. [CFP Research Papers](https://conf.researchr.org/track/ease-2027/ease-2027-papers#How-to-Submit)

## Nguồn và độ lệch biên nhận

| Tệp | Blob hiện hành | SHA-256 hiện hành | So với receipt GitHub cũ |
| --- | --- | --- | --- |
| Markdown G11 | `302fc4795e2045f7ac17ef9e5738c0f451ca4a26` | `dd298ecea9b2374a02004f8585604be01fb452fb9369638e53615d0e2a974398` | Lệch |
| `main.tex` | `89a356851e9a6c45cfd5f8e41e0ef58eed321261` | `d2a4f2b54476ec7a77cf221db9d4fb9f2aa98dd2a4c9df6e4671529ef4675885` | Lệch |
| `references.bib` | `29112384b829ec55fee574ade44dcc219c415eb6` | `d609d053590c8a7e5512fa72eed09caef02ef7b2919ceaee3c226f6b3544bc99` | Khớp |
| Receipt GitHub cũ | `715e03a178fbc58de8c8e8c12442d7f3ca1203e2` | `ab68cb02ba5c598090d462b3591442dbe08c3d3f7e4e855187f2d1a030ddee34` | Hồ sơ đối chiếu |

Cả bốn bản trong worktree khớp byte với Git blob ở revision trên. Markdown và TeX khớp receipt **local related-work** sau receipt GitHub cũ. PDF mới có cùng text trích xuất trên cả 10 trang với PDF local related-work. SHA-256 của hai PDF lịch sử vẫn khớp receipt tương ứng. Build lấy nguyên `main.tex` và `references.bib` từ nguồn đã kiểm, không chỉnh typesetting hay nội dung. [Quyết định bàn giao G12](../G12_FINAL_EVIDENCE_DECISION_20261207.md) · [Receipt GitHub cũ](../../experiments/g11_20261206/build-receipt.json)

## Kiểm PDF

| Hạng mục | Kết quả |
| --- | --- |
| Tài liệu tham khảo | 27/27 khóa citation được BibTeX giải quyết và 27 mục trong bibliography. `main.bbl` khớp byte với build related-work local. Hai trang cuối chứa bibliography, trong đó trang 9 còn Conclusion và Data Availability. |
| Font và dàn trang | US Letter 612 × 792 pt. Bảy font nhúng, gồm font toán. Đã xem trang 1–10 ở bản render 144 dpi và kiểm ký tự nằm trong khổ trang. |
| Bảng | Đã xem đủ bảy bảng trên trang 3, 6, 7 và 8. Các rule nằm trong lề và không thấy ô, số liệu hoặc caption tràn/cắt. |
| Ẩn danh | Trang 1 hiện `Anonymous Author(s)`. PDF Info không có trường Author và XMP creator chỉ ghi `Anonymous Author(s)`. Kiểm văn bản, metadata và link annotations. 27 đích HTTPS trỏ tới nguồn tham khảo, trong đó hai liên kết GitHub là thư viện upstream. Không phát hiện URL repo dự án, đường dẫn local, email, tệp đính kèm, form hoặc JavaScript. |
| Công bố AI và Data Availability | Mục 3.3 về AI xuất hiện ở trang 3 và tiếp sang trang 4. Data Availability theo sau Conclusion trên trang 9 và đứng trước References. Phần này ghi rõ tình trạng chưa có package reviewer ẩn danh. |
| Cảnh báo trình biên dịch | Exit 0. Có 14 cảnh báo BibTeX về trường thư mục, 56 underfull hbox, 8 underfull vbox và một overfull vbox **1,16599 pt**. Không có overfull hbox, thiếu ký tự hoặc citation chưa giải quyết. Kiểm ảnh không thấy cắt chữ hay bảng do cảnh báo dọc. |

Tectonic `0.17.0+20260731` chạy offline với bundle `default_bundle_v33`, `acmart` 2.22 và BST khớp hash đã pin. Chạy từ thư mục build versioned với biến `TECTONIC_CACHE_DIR` trỏ tới cache dự án rồi đặt tên PDF riêng. Biên nhận ghi hash compiler, style, nguồn và log. Khác biệt byte giữa các PDF build ở thời điểm khác nhau không làm đổi text đã đối chiếu. [Biên nhận build](build-receipt.json)

```powershell
tectonic --only-cached --keep-intermediates --keep-logs main.tex
pdftoppm -r 144 -png G11_author_review_v01.pdf tmp/pdfs/page
```

## Bàn giao

Bản v01 dành cho tác giả rà. `NOVELTY_NOT_ESTABLISHED` và `RESEARCH_SUBMISSION_HOLD` tiếp tục áp dụng. Các giới hạn khoa học đã ghi gồm thiếu bằng chứng tự nhiên ghép đúng native role/precision với independent fault truth, và chưa đủ căn cứ cho novelty hay mở rộng claim. Việc cho phản biện truy cập tài liệu bổ sung còn phụ thuộc vào quyền phát hành theo phiên bản và xử lý thông báo quyền trong luồng ẩn danh. `G09 RELEASE_PENDING`. [Quyết định khoa học](../G12_FINAL_EVIDENCE_DECISION_20261207.md) · [Kiểm kê tái lập](REPRODUCIBILITY_INVENTORY_VI.md)

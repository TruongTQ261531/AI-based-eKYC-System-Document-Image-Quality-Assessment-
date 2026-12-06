# G12-R3 · Kiểm chứng hồi quy xuyên tầng trên đầu ra OCR lưu sẵn

**Ngày 07/12/2026.** Tổ hợp `completion` + parser không gian có thể làm hỏng trích xuất ngay khi cả hai chế độ OCR chép đúng trường cần đọc. Ở bố cục hai cột đã dựng, đổi riêng hệ tọa độ tái tạo và khắc phục đúng 17 lỗi. Phương pháp ưu tiên ca xuyên tầng không cải thiện mức phát hiện lỗi trường trọng yếu so với đối chứng ghép giá trị. Đóng góp phương pháp cho EASE Research Papers còn thiếu bằng chứng.

## Tài sản, quyền và mức tái lập

| Nguồn | Kiểm kê và khả năng sử dụng |
| --- | --- |
| V3 source visibility | 1.496 mục trong manifest, 200 nhóm giấy tờ. Train/dev/test có 1.280/72/144 mục. Cache có 432 tệp OCR thô với text/box/confidence và 1.296 tệp chấm qua hậu xử lý. Kết quả CPU test có 864 hàng. Reference V3 xét nguồn thay thế và độ chính xác của ngày. V4 chấm giá trị chuẩn hóa của trường đủ nhìn thấy theo hình học. Có 24 ID trùng giữa hai manifest dù không có hash ảnh trùng. Dùng metadata V3 để kiểm nguồn và mức phơi lộ. |
| V4 chính | Manifest có 540 ảnh/150 ID và 588 bản ghi qua ba pass. Cache có text, confidence, hộp OCR hệ tọa độ ảnh nguồn, semantic map, chữ ký chạy và hash raster. Chọn 360 ảnh authored trên 90 ID. Mỗi ID có 4 điều kiện capture. Hai reader có cùng raster cho từng chế độ raw/completion. Bản lưu parser completion có inverse homography. Bbox có sẵn điểm OCR và KIE baseline. Phép cắt ngang bbox × spatial parser cần khôi phục inverse riêng hoặc chạy lại localizer đã khóa. |
| V4 layout stress | 80 ảnh/20 ID, hai bố cục. Dùng first-pass, RapidOCR Latin v5 và hai parser. Hàng raw có OCR và hộp gốc, chạy parser trực tiếp trên đó. Hàng completion có inverse và tất cả mốc chấm cũ. Reader còn lại cần chạy OCR mới để điền các ô trống. |
| MIDV-derived, MIDV-UP, hồ sơ người dùng | MIDV có CC BY-SA 2.5 và giới hạn ở từng nguồn đã nêu trong hồ sơ quyền. MIDV-UP đã chấm 24 ảnh/24 ID, không trùng hash ảnh với hai manifest V3/V4 và chỉ có kết quả OCR và quyết định review. Phép thử hiện tại chỉ dùng dữ liệu mẫu do dự án tạo và xuất aggregate. Các test V3/V4 và layout stress đã được xem trước đây. |

Mã không khởi tạo reader hoặc localizer. Nó ràng buộc 440 ảnh và 110 ID với manifest, kiểm 5.400 kết quả trường baseline và kiểm parity giá trị của parser trên 440 ảnh completion. 80 quyết định review completion ở layout stress khớp khi tính đúng **trung bình** confidence token. Lần tái lập ban đầu dùng median, sai với feature đã khóa và dừng tại kiểm tra này. Kết quả cuối sử dụng mean. [V4 protocol](../../RESEARCH_V4_PROTOCOL.md) · [Layout KIE](../../LAYOUT_KIE_PROTOCOL.md) · [V3 results](../../V3_RESULTS_VI.md) · [Hồ sơ quyền MIDV](../MIDV2020_LICENSE_AUDIT_VI.md)

## Kết quả ghép theo ảnh và trường

| Cấu hình và nhóm | OCR đúng | KIE đúng | Đúng toàn schema |
| --- | ---: | ---: | ---: |
| Test, RapidOCR v4 baseline raw → completion | 487 → 488 / 750 | 417 → 389 / 750 | 0 → 0 / 150 |
| Test, RapidOCR Latin v5 baseline raw → completion | 598 → 600 / 750 | 507 → 500 / 750 | 11 → 4 / 150 |
| Test, RapidOCR Latin v5 spatial raw → completion | 598 → 600 / 750 | 589 → 572 / 750 | 75 → 59 / 150 |
| Hai cột, RapidOCR Latin v5 spatial raw → completion | 170 → 170 / 170 | 170 → 153 / 170 | 30 → 21 / 30 |
| Dọc, RapidOCR Latin v5 spatial raw → completion | 111 → 89 / 150 | 122 → 102 / 150 | 2 → 2 / 30 |

Các số về OCR và KIE dùng chung tập trường hợp lệ. Trên test, đổi raw sang completion với RapidOCR v4 baseline làm mất 39 trường đúng, sửa 11, trong đó **27 trường mất là trọng yếu** theo tập khóa định trước về số định danh và ngày. Đổi parser baseline sang spatial ở completion RapidOCR Latin v5 sửa 89 trường và làm mất 17, gồm 3 trường trọng yếu. Các số gộp che được tổn thất ngay khi tổng KIE tăng. Các trường bị cắt hoặc ngoài điều kiện chấm không được xem là sai. Nhóm stress còn có ảnh thiếu schema. Cột schema dùng riêng 30 ảnh đủ điều kiện hình học mỗi bố cục.

**Phép thử hệ tọa độ.** Chạy cùng parser không gian trên cùng danh sách token, thứ tự và confidence, chỉ thay hộp giữa hệ tọa độ ảnh nguồn và completion. Trên hai cột, chuyển hộp của OCR completion về hệ nguồn khôi phục cả **17/17** trường sai và đạt 170/170. Chuyển hộp của OCR raw về hệ completion tái tạo cả 17 lỗi đó và thêm 6 lỗi, còn 147/170. Đối chứng dịch tọa độ và phóng 2× không đổi cờ đúng/sai trên hai nhóm stress. Cùng cơ chế, số trường vừa khôi phục vừa tái tạo là **11/27** ở test RapidOCR Latin v5, **5/50** ở test RapidOCR v4 và **3/20** ở bố cục dọc. Can thiệp xác định tác động của tọa độ lên parser trên các mẫu này. Chênh lệch giữa hai ảnh raw/completion có thể còn mang cả hiệu ứng nhận dạng, cắt ảnh và bố cục.

**Can thiệp hai yếu tố.** Với RapidOCR Latin v5 trên test, đồng thời đổi completion và spatial tạo **16 lỗi trên 14 ID** khi baseline và cả hai thay đổi đơn đều đúng trường tương ứng. Hai lỗi thuộc tập trọng yếu. Bố cục dọc có 3 lỗi kiểu này, 2 trọng yếu. Phép thử 2×2 thông thường phát hiện tất cả các trường này. Hiệu ứng tương tác KIE theo ID trên test RapidOCR Latin v5 là −1,33 điểm phần trăm với khoảng bootstrap khám phá [−3,07, +0,40]. Lấy mẫu lại theo ID, giữ bốn capture cùng nhóm. Trên stress hai cột, hiệu ứng là −8,50 điểm phần trăm [−13,50, −4,00]. Các khoảng mô tả biến thiên của panel đã xem.

**Quyết định review.** Trên hai cột completion/spatial, cổng confidence duyệt cả 40 ảnh, trong đó 9 ảnh có ít nhất một trường đủ điều kiện bị sai, gồm 2 ảnh sai trường trọng yếu. Cổng confidence + yêu cầu có đủ khóa schema gửi review 19 ảnh và chặn hai lỗi trọng yếu. Bổ sung cảnh báo nếu phép đổi tọa độ làm đổi giá trị trọng yếu gửi review thêm bảy ảnh trên raw hai cột mà không phát hiện thêm lỗi. Trên completion main, nó chặn thêm 4 lượt sai trọng yếu cộng qua hai reader. Trên completion dọc, nó gửi thêm 2 ảnh và chặn 2 lỗi trọng yếu. Đây là cảnh báo mô phỏng bằng quy tắc, theo trường đủ điều kiện chấm. Không có quyết định thật của reviewer trong endpoint này.

## So sánh theo ngân sách cố định

Mỗi lần chọn mua một ID và kiểm cả 4 capture. Ngân sách 10/20/40% tương ứng 5/10/20 ID trên test và 1/2/4 ID trong từng nhóm stress. Tất cả phương pháp có thể đọc cùng schema, layout, token confidence, đầu ra ghép và chỉ số từ archive. Giá trị đúng của target chỉ tham gia chấm. Điểm nguy cơ lịch sử lấy từ development + calibration, không dùng cờ đúng/sai test. 400 lịch cho từng cách random cố định seed. Phép thử đếm lỗi trường, ID có lỗi, số bỏ sót, số lượt chọn không tìm thấy hồi quy, review sai/đúng và chi phí arm ước tính theo thời gian đã lưu. Ngân sách đo số ID cần xác minh. Nếu dùng trong CI thật, chạy các đầu ra để tính ưu tiên là chi phí riêng; phép thử này không đo được tiết kiệm reader calls.

- Ở ngân sách chính 20%, ứng viên dùng bất đồng giữa parser để ưu tiên **hòa đối chứng so giá trị ngữ nghĩa ghép cặp ở cả 20 so sánh**. Kết quả tương tự ở 40%. Ở 10%, ứng viên thua một so sánh và hòa 19. Đối chứng rủi ro lịch sử có trọng số tìm thêm một ID lỗi ở riêng RapidOCR v4 raw→completion/spatial tại 20%.
- Ví dụ RapidOCR v4 raw→completion/baseline có 21 ID lỗi trọng yếu. Cả hai cách ghép tìm 10/21 khi chỉ kiểm 10 ID. Random tìm trung bình 4,16, stratified random 4,25 theo 400 lịch. Kết quả từng switch, cùng các lựa chọn OCR-only, KIE-only, ngưỡng kết hợp, worst slice và confidence, có trong receipt aggregate.
- Dưới cùng frame đủ điều kiện và cùng scorer exact, một trường chỉ có thể chuyển đúng→sai nếu giá trị chuẩn hóa cũ tồn tại và khác giá trị mới. Tất cả 301 lượt hồi quy trường kiểm được thỏa điều kiện này. Ở một trường đã đổi, cùng một cặp đầu ra có thể thắng hoặc thua tùy reference. So giá trị ghép thu hẹp ca cần kiểm nhưng vẫn cần reference độc lập để phân xử.

## Quyết định về tính mới

| Ứng viên | Trạng thái và tiền lệ gần nhất |
| --- | --- |
| Dùng dấu hiệu xuyên tầng để phát hiện nhiều hồi quy trọng yếu hơn dưới cùng ngân sách xác minh | **REFUTED** cho thiết kế đã thử. So trực tiếp đầu ra và đối chứng lịch sử đã đủ. [Active Comparison](https://proceedings.neurips.cc/paper_files/paper/2012/hash/92fb0c6d1758261f10d052e6e2c1123c-Abstract.html) đã chọn ca cho so sánh mô hình ghép dưới ngân sách nhãn. [Predictive Test Selection](https://arxiv.org/abs/1810.05286) dùng lịch sử lỗi và thay đổi nguồn. [ConfBench, §4.2 và A.7](https://arxiv.org/html/2608.01792) đo hiệu quả capture lỗi theo ngân sách review. Cách cài ở đây là đối chứng thích nghi từ những nguyên lý đó. |
| Tác động riêng của hệ tọa độ lên KIE và hồi quy xuất hiện khi đổi hai tầng cùng lúc | **SURVIVES** như một kết quả thực nghiệm trên bản pipeline và mẫu đã định danh. [Pixels to Pairs, §§3.6, 4.6, 5.11](https://arxiv.org/html/2609.17538v1) đã chạy OCR khác nhau và gold-text trên nhiều bộ KIE. [Hemmer et al., §§3–4](https://openaccess.thecvf.com/content/ICCV2025W/VisionDocs/html/Hemmer_Improved_Information_Extraction_by_Leveraging_Multi-Hypothesis_OCR_at_Inference_Time_ICCVW_2025_paper.html) đã thay giả thuyết OCR theo constraint nghiệp vụ. Trường hợp hẹp ở đây cố định toàn bộ token và chỉ đổi hộp. Phép thử 2×2 và truy vết lỗi theo tầng đã có tiền lệ mạnh. [Kuhn et al.](https://csrc.nist.gov/pubs/journal/2004/06/software-fault-interactions-and-implications-for-s/final) · [MLDebugger, §§3–4](https://cs.nyu.edu/~shasha/papers/DebuggingSigmodPaper.pdf) · [WhyFlow](https://huda-lab.github.io/papers/whyflow.pdf). |
| Suy rộng cơ chế tọa độ và lợi ích review sang pipeline tài liệu độc lập hoặc người dùng eKYC | **BLOCKED**. Các archive đã kiểm chưa cung cấp hai đường xử lý được ràng buộc trên cùng tài liệu, hộp và phép biến đổi, truth chuẩn hóa độc lập và quyền sử dụng trên cùng endpoint. [ConfBench release](https://huggingface.co/datasets/amazon/ConfBench/tree/959e940da5f6344e2ee3d3e0af37781506d8360d) · [DocILE](https://github.com/rossumai/docile) · [Hemmer code](https://github.com/ArthurDevNL/transactional-documents/tree/69b7a0d3dd6aa2e2f5ac95f45e350497223ab182). |

Điều kiện mở lại là tìm được gói có provenance và quyền, có bố cục độc lập, đủ hai phiên bản OCR cùng box và có truth KIE tương thích. Khóa đơn vị tài liệu, điều kiện đổi tọa độ, tiêu chí tổn thất trường trọng yếu, ngân sách và đối chứng 2×2 đơn giản trước khi xem kết quả. Chỉ mở xác nhận nếu có câu hỏi vượt lên trên việc đo lại đúng một lỗi của parser cũ. Kết quả này chưa đạt cổng novelty EASE. Giữ `RESEARCH_SUBMISSION_HOLD`, `GO_PREPARATORY_ONLY`, `NO_GO_SUPERIORITY`, P5B `INFEASIBLE` và G09 `RELEASE_PENDING`.

## Tái lập

Chạy ở root research worktree với cache V4 đã lưu. Phần dựng phép thử dùng Python 3.11.4, OpenCV 5.0.0, NumPy 2.4.6 và SciPy 1.17.1. Không cần tải model. Phép dựng lại có thể thay đổi số đo wall time. Lịch chọn mẫu, cờ kết quả, cận bootstrap và hash đầu vào có thể đối chiếu trực tiếp.

```powershell
& .venv/Scripts/python.exe -B -m research.evidence_contract.g12_r3.replay
python -B -m research.evidence_contract.g12_r3.evaluate
python -B -m research.evidence_contract.g12_r3.recount
```

[Số liệu aggregate](aggregate.json) · [Biên nhận đếm lại](receipt.json) · [Checkpoint](VALIDATION_STATE.md).

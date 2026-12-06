# G12.5–10 · Dữ liệu, thiết kế tiếp theo và quyết định EASE

## Phân loại dữ liệu và quyền

| Nguồn | Kiểm được ở checkpoint | Giới hạn cho nghiên cứu G12 |
| --- | --- | --- |
| G12 micro và G11 archive | Synthetic assumptions, outputs dựng, truth mô tả theo generator. Đủ cho exactness và development | Không có observed natural OCR/VLM faults |
| MIDV-2020, panel G04.5/G05 | Mock giấy tờ, benchmark nguồn và receipt từ dự án. 37/37 literal, 0/37 cấu trúc theo trường và precision đã khóa. | Chỉ tái dùng tổng hợp. Các mục bị loại và phiếu private giữ theo rights gate. Không coi tài liệu public hay projection đúng là natural paired truth. [Nguồn MIDV-2020](https://arxiv.org/abs/2107.00396) |
| ExtractBench Pro | Dataset card Apache-2.0 ghi 100 tài liệu synthetic, có answer key và evidence rules. Có benchmark chạy extractor thật và leaderboard. | Phù hợp làm discovery nếu có hai đầu ra lưu ghép theo document/field và provenance. Snapshot review chưa xác nhận cache dự đoán đủ để join. Generated answer key không tạo natural fault corpus. Không cần model calls trả phí. [Dataset](https://huggingface.co/datasets/llamaindex/ExtractBenchPro) · [Artifact docs](https://github.com/run-llama/ExtractBench/blob/main/docs/extractbench-pro.md) |
| DocILE | Artifact baseline và mã công khai, official downloader yêu cầu token. | Không lấy token hay chấp nhận điều khoản thay chủ dự án. Test labels và quyền reuse cụ thể chưa xác minh. [Hướng dẫn upstream](https://github.com/rossumai/docile#download-the-dataset) |
| Chen v3 | Bảng 4 và số chuyển tiếp công khai. Đã tính lại bounds trên published counts, scope scorer labels. | Zenodo API hai record 23290600 và 23290703 timeout, browsing không mở được. Bài gốc nói episode records không có blanket open licence. Chờ terms và paired row artefact trước raw replay. [Data Availability](https://arxiv.org/html/2610.16067v3) |
| CORD/NDA qua báo cáo Srivastava và Casas Hernandez | Bản gốc ghi 18/21 GREEN-but-wrong ở CORD gắn với thiếu annotation, ngoài ra có lỗi page visibility ở NDA. | Số đếm chọn lọc từ bài công bố, chưa joined per-field predictions, phase/split và nguồn truth độc lập. [Mục 7](https://arxiv.org/html/2611.30119v1) |

Tách quyền đọc dữ liệu, tái dùng dự đoán, công bố raw và supplement ẩn danh. Với corpus độc lập cần record dataset revision, nguồn truth, physical/document/cluster ID, quyền xem và quyền công bố, public access terms, snapshot của hai comparator, hash và exclusion reason. Kiểm overlap theo source document/template và dữ liệu fine-tune có manifest. Pretraining upstream không có manifest phải ghi UNKNOWN. Các mẫu C2 bị loại và reference registry deferred tiếp tục giữ nguyên.

## Điều kiện để khóa thiết kế

Trước khi cho phép confirmatory, tìm được case tự nhiên trong đó source role, precision hoặc lineage còn chưa quyết định nhưng hai cách hiểu đều hợp lý theo evidence ghi trước, và sự thay đổi làm khác mẫu số của cùng estimand. Case thuộc tập development; xác minh nguồn rõ ràng cũng có thể bác bỏ tiền đề này. Một phiếu lỗi literal có đáp án generator giúp kiểm cơ chế, không đủ cho claim tự nhiên. Sau đó khóa split theo document hoặc template/cluster cao hơn nếu chia sẻ nguồn, và giữ một fixed-frame comparison cùng common-support và arm-specific endpoints. Với candidate B, optimizer và SMT phải dùng cùng domain, timeout, treatment of zero, targets, integer arithmetic và output requirement trước khi đo chi phí.

Nếu mục tiêu là kết quả hữu hạn, dùng exact containment và mẫu số báo cáo. Nếu cần ngoại suy, định nghĩa đơn vị lấy mẫu và hiệu quả tối thiểu, chọn CI/calibration cluster-aware và kiểm power sau khi có plausible distributions từ development. P5B lịch sử đạt `INFEASIBLE` dưới cap cũ, nên không lấy n=200 làm bảo đảm power cho thiết kế mới. Tại checkpoint chưa có preregistration, holdout mới, CI, real paired outputs hay independent human validation.

## Gate

| Gate | Trạng thái | Quyết định |
| --- | --- | --- |
| N · Novelty | FAIL đối với claim rộng, PARTIAL cho câu hỏi C | A/B là cách hiện thực kết quả đã có nền; C cần evidence có giá trị SE ngoài controlled example |
| T · Construct | PARTIAL | Exactness của mô hình hữu hạn đã kiểm. Chưa có bằng chứng ngoài G11 về uncertainty đối với source eligibility trong cùng target |
| B · Baselines | PARTIAL | Exact enumerator, Z3, component hull, exact integer denominator stratification, fixed/common frame, row relaxation và marginal subtraction. Chưa chạy tái lập published MILP solver hoặc Fréchet adaptation |
| D · Truth và rights | FAIL cho claim tự nhiên | Chưa xác minh tập paired đủ quyền và reference truth phù hợp |
| E · Empirical adequacy | PARTIAL | Có development synthetic, G11 replay và published aggregate external. Chưa đủ cho confirmatory hoặc transfer |
| R · Reproducibility | PARTIAL | Code, hashes, receipts, exact witnesses và hai đường kiểm. Chưa có clean machine package độc lập với local G11 archive |
| M · Manuscript | NOT_VERIFIED cho G12 | CFP được kiểm. Paper B G11 tiếp tục là author-review draft. Chưa sinh submission candidate G12 |
| H · Human approval | PENDING_AUTHOR_APPROVAL | Quyết định submission/range claim cuối cùng thuộc tác giả |

Chấm tạm theo rubric nội bộ ở checkpoint: novelty 4, significance 5, soundness 6, verifiability 6, presentation 5. Trọng số cho 5,10/10, lấy theo scope G12 hiện có. Đây là AI self-review và không phải đánh giá EASE. Gates N/T/D/E ngăn quyết định Main Track dù các test đúng.

Main Track đóng abstract 15/01/2027, full 22/01/2027 AoE. Tối đa 10 trang nội dung + 2 trang chỉ tài liệu tham khảo, ACM sigconf/review/anonymous, supplements cần ẩn danh, AI theo ACM authorship policy. [Research Papers CFP](https://conf.researchr.org/track/ease-2027/ease-2027-papers)

Reproducibility & Negative Results có mốc abstract 22/02 và full 01/03/2027, cùng giới hạn 10 + 2 trang. CFP yêu cầu giải thích giới hạn hoặc điều kiện một kết quả có thể tái lập. P5B thiếu power dưới cap cũ không đủ làm đóng góp riêng cho track. G11 parity với native MRZ và G12 cận ghép là ứng viên viết một nghiên cứu về điều kiện comparator ảnh hưởng diễn giải. Cần package ẩn danh và phép kiểm độc lập trên evaluator hoặc frame có cùng target để chứng minh giá trị ngoài fixture của nhóm. [RENE CFP](https://conf.researchr.org/track/ease-2027/ease-2027-reproducibility-and-negative-results) · [Important Dates](https://conf.researchr.org/dates/ease-2027)

Phiên này `CONTINUE_RESEARCH_WITH_CHECKPOINT`. Giữ `GO_PREPARATORY_ONLY`, `NO_GO_SUPERIORITY`, `RESEARCH_SUBMISSION_HOLD`, P5B `INFEASIBLE` và G09 `RELEASE_PENDING`. Phiên tiếp theo tiến tới prototype trên paired development data nếu xác nhận được artifact đầu vào. Một canary numeric/synthetic độc lập bổ sung chỉ hữu ích nếu đánh giá một giả định hoặc differential có thể bác bỏ.

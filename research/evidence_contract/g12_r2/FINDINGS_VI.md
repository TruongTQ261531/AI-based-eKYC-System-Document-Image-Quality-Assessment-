# G12-R2 · Một lỗi reference có làm đổi kết luận so sánh?

**Quyết định ngày 07/12/2026.** Có bằng chứng độc lập cho một lỗi reference cụ thể và một kết quả thực nghiệm có thể kiểm lại về độ bền của thứ hạng. Chưa xác lập đóng góp phương pháp mới đủ cho EASE Research Papers. RAVEN C vẫn `BLOCKED` trên eKYC. Mốc nghiên cứu hiện tại là `NOT_READY_BLOCKED` cho đánh giá xác nhận.

## Phát hiện trên dữ liệu độc lập

MMLongBench-Doc dùng đáp án, trang chứng cứ và bốn kho đầu ra công khai. Hai kho GPT khớp đầy đủ cả 1.082 bộ metadata của bản GitHub tháng 7/2024. Hai kho còn lại khớp bản GitHub tháng 9/2025. Bản Parquet do tác giả phân phối trên Hugging Face tháng 11/2025 có 1.091 hàng. Khi đối chiếu cả bảy trường và giữ số lần xuất hiện, có 37 bản ghi chỉ có ở Parquet và 28 chỉ có ở bản GitHub tháng 9. Cùng tên benchmark chưa xác định được mẫu số để tái lập. Danh mục 135 PDF của ba thời điểm khớp theo định danh nội dung. Cấu hình model, byte của từng request lịch sử và kết quả của một lần sinh mới vẫn chưa được xác thực. [Bài gốc, §§3–4](https://arxiv.org/html/2407.01523) · [Lịch sử sửa](https://github.com/mayubo2333/MMLongBench-Doc/commit/a5cf96739db16fc9b339f93477396ead74ba44ff) · [Bản HF](https://huggingface.co/datasets/yubo2333/MMLongBench-Doc/tree/2ff6aa9237fc777b6627dc57a486e9225ac5fb86) · [Đầu ra đã lưu](https://huggingface.co/datasets/OpenIXCLab/mmlongbench-doc-results/tree/d6887772fc6074be70101393442311b4866ef786).

**Một câu hỏi có hai đáp án xung đột.** Cùng tên tài liệu và nguyên văn câu hỏi, một hàng mang đáp án 46% và một hàng mang nhãn không thể trả lời. Cả PDF benchmark 108 trang và PDF nhà xuất bản 115 trang đều chứa biểu đồ trả lời câu hỏi. Hai bản render trang vật lý 97 (trang in 96) có cùng SHA-256. Cả bốn hệ thống dự đoán 46 trên hàng có nhãn số. Trên hàng mang nhãn không thể trả lời, ba hệ thống dự đoán 46, GPT-4o dự đoán 54. Nếu giữ cả hai lần trả lời và chấm theo biểu đồ, chênh lệch accuracy GPT-4.1 trừ GPT-4o tăng từ 3,491 lên 3,583 điểm phần trăm. Nếu bỏ lượt trùng mang nhãn sai, chênh lệch là 3,494 điểm. Hai cách sửa dùng đơn vị đếm khác nhau và đều giữ nguyên thứ hạng. Hai cột của biểu đồ tình cờ cùng ghi 46%, nên con số đúng cũng chưa chứng minh mô hình đọc đúng cột. [Biểu đồ của Pew](https://www.pewresearch.org/wp-content/uploads/sites/20/2022/09/PRE_2022.09.29_NSL-politics_REPORT.pdf#page=97) · [Quy tắc chấm số](https://github.com/mayubo2333/MMLongBench-Doc/blob/a5cf96739db16fc9b339f93477396ead74ba44ff/eval/eval_score.py#L106-L147).

**Tại sao ba nhóm cộng thành 1.089 trong bộ 1.082 câu hỏi?** Công cụ gốc đếm bảy hàng vừa thuộc nhóm một trang vừa có đáp án “không thể trả lời”. Nó cũng đưa 12 hàng có đáp án nhưng thiếu trang chứng cứ vào nhóm đa trang. Ghi `UNKNOWN` cho 19 hàng bảo toàn mẫu số. Đây là xung đột giữa các trường công bố. Để kết luận đúng sai về nội dung của từng hàng cần thêm căn cứ nguồn. [Hàm tạo bảng của tác giả](https://github.com/mayubo2333/MMLongBench-Doc/blob/a5cf96739db16fc9b339f93477396ead74ba44ff/eval/eval_score.py#L164-L185).

| Nhãn trong archive tháng 7 | 0 trang | 1 trang | ≥2 trang | Tổng |
| --- | ---: | ---: | ---: | ---: |
| Có đáp án | 12 | 487 | 360 | 859 |
| Không thể trả lời | 216 | 7 | 0 | 223 |

## Phép thử có thể bác bỏ kết luận

Giả thuyết là cách xếp các hàng bất nhất vào nhóm “không thể trả lời” có thể đảo thứ tự hai hệ thống. Đơn vị là câu hỏi trên tài liệu. Thuật toán giữ nguyên đầu ra đã công bố và dùng cùng một đáp án cùng quy tắc chấm cho hai arm. Giữ các hàng có metadata nhất quán theo phân nhóm ban đầu, sau đó bỏ hai lượt ở câu hỏi mà biểu đồ đã giải quyết. Mỗi hàng bất nhất có thể vào hoặc ra. Trên HF, nếu thiếu đầu ra của arm, điểm có thể nhận bất kỳ giá trị nào trong [0,1]. Cận áp dụng cho chênh lệch trung bình trên tập hữu hạn. Không có giả định lấy mẫu IID hay suy luận về tỷ lệ trong triển khai.

| GPT-4.1 trừ GPT-4o, nhóm không thể trả lời | Cận dưới | Cận trên |
| --- | ---: | ---: |
| Archive, cho mỗi hàng bất nhất chênh lệch tự do từ −1 đến +1, trước đối chiếu biểu đồ | −15,745 | +0,426 |
| Cùng frame, chỉ buộc hai dự đoán giống nhau có cùng điểm | −12,775 | −2,979 |
| Cùng frame, dùng quy tắc chấm thật cho đáp án không thể trả lời | −8,756 | −7,265 |
| Archive sau đối chiếu biểu đồ, 215 hàng nền và 19 tùy chọn | −8,796 | −7,296 |
| HF sau đối chiếu biểu đồ, 236 hàng nền, 16 tùy chọn, mỗi arm thiếu 13 đầu ra trong nhóm nền | −13,502 | −1,594 |

Đơn vị là điểm phần trăm. Cách tính đơn giản chỉ dùng tính nhất quán của hai dự đoán giống nhau đã xác định được dấu cho cặp GPT trên archive. Sau kiểm nguồn, **cả sáu cặp** của GPT-4.1, GPT-4o, TeleMM2.0 và Nemotron đều giữ dấu trên cả hai bản phân phối. Trên archive, ngay cả sau khi tận dụng cả 19 lựa chọn theo hướng bất lợi, cần ít nhất 17 thay đổi bổ sung về tư cách thành viên để xóa dấu của cặp gần nhất. Phép kiểm này cho phép thêm/bớt hàng với chi phí bằng nhau trong phần ghép được; một hàng có đáp án, khác câu hỏi giữa hai bản, nằm ngoài phép tính 17. Con số đo độ nhạy với sửa metadata, không ước lượng bao nhiêu nhãn sai.

Với tổng chênh lệch điểm trên hàng nền là S, số hàng nền n, và chênh lệch dᵢ trên hàng tùy chọn, mỗi tập T cho kết quả (S + Σᵢ∈T dᵢ)/(n + |T|). Với mỗi cỡ tập, xếp dᵢ từ nhỏ đến lớn hoặc ngược lại cho hai đầu mút. Bộ kiểm thứ hai duyệt đủ 524.288 tập trên cặp GPT, kiểm sáu cặp bằng tổng khả dĩ và kiểm riêng sáu khoảng HF bằng quy hoạch động. Với các phân nhóm có đáp án, cận trong JSON chỉ là cận ngoài nếu chưa biết cặp điểm nào đồng thời đạt được theo cùng một gold. [Số liệu, cận và hash đầu vào](result.json) · [Kiểm độc lập bằng mã thứ hai](verify.py).

## Hai đối chứng khác

- **Tái dùng đầu ra qua các lần sửa benchmark.** Mười câu trên mười tài liệu giữ nguyên câu hỏi nhưng đổi từ không thể trả lời thành đáp án số hoặc danh sách. Điểm cộng dồn của GPT-4.1/GPT-4o trên mười câu đổi từ 1/1 thành 1/3 khi thay gold. Trên bản đầu tiên 1.091 câu, phép nối quá chặt cho cận chênh lệch accuracy [−0,204; +6,945]. Chấm lại đầu ra theo các trường thực sự quyết định điểm, vẫn loại cặp có khóa trùng, cho [+0,896; +6,028]. Trên bản HF đang xét, 1.062/1.091 đầu ra dùng lại được theo cùng điều kiện và cận là [+0,712; +6,028]. Đây là so sánh đầu ra cố định với một evaluator chung. Với câu hỏi đã sửa, hai hàm trả lời có thể khớp mọi đầu ra cũ và trả lời khác nhau ở câu mới. PolyOCR ghi nhận 584 câu hỏi đã sửa trong 2.449 hàng điều chỉnh; các nghiên cứu về thay đổi cách hỏi đã trực tiếp đo hiện tượng thay đổi đầu ra. [PolyOCR §11](https://arxiv.org/html/2609.37712v1#S11) · [VQA-Rephrasings](https://openaccess.thecvf.com/content_CVPR_2019/papers/Shah_Cycle-Consistency_for_Robust_Visual_Question_Answering_CVPR_2019_paper.pdf) · [FormatSpread](https://proceedings.iclr.cc/paper_files/paper/2024/hash/6c0e99d736da621403018ca7b32b1a4d-Abstract-Conference.html).
- **Thông tin có thể rút ra từ bảng điểm.** OCRBench công bố Gemini 659/1.000 và GPT4V 645/1.000. Chỉ dùng tổng điểm, khoảng giá trị p khả dĩ của McNemar exact hai phía là [0,000122; 0,622211]. Khi buộc khớp thêm cả năm tổng theo tác vụ, chỉ còn 214 số lượng cặp bất đồng khả dĩ, với p từ 0,202173 đến 0,572330. Vì vậy không bảng ghép nhị phân nào phù hợp với toàn bộ số liệu công bố có thể bác bỏ ở mức 0,05 bằng phép kiểm này. Điều này không xác định p thực tế và không xác nhận giả định độc lập ở cấp câu hỏi. Đã dùng đủ năm nhóm, không suy diễn từ các phép kiểm riêng sau chọn lọc. [Bảng gốc](https://huggingface.co/spaces/echo840/ocrbench-leaderboard/commit/074d35b283f2eb92db7662a54f212c6e5802078a) · [Cỡ nhóm, phụ lục A](https://arxiv.org/html/2305.07895v7).

## Khoảng trống và quyết định về tính mới

| Ứng viên | Kết quả | Tiền lệ hoặc căn cứ quyết định |
| --- | --- | --- |
| C. Hai cách hiểu nguồn cùng hợp lệ làm đảo kết luận eKYC | **BLOCKED** trên eKYC. **REFUTED** cho ca trùng được kiểm và giả thuyết đảo thứ tự ở hai frame tài liệu trên | Biểu đồ giải được nhãn trùng. Sáu cặp giữ dấu. C2-37 vẫn có 0/37 ca tương thích native comparator. |
| Phát hiện hẹp về một bản phát hành có nhãn trùng, phân nhóm chồng lấn và thứ hạng vẫn đứng vững dưới các sửa đổi đã nêu | **SURVIVES** cho các release, hệ thống và estimand ghi ở trên | Có chứng cứ nguồn, đầu ra thật và kiểm tính toán độc lập. Lỗi nhãn và tác động lên thứ hạng đã được nghiên cứu ở nhiều benchmark. [Northcutt et al.](https://arxiv.org/abs/2103.14749) · [Đối chứng SE trực tiếp về nhãn trùng, § kết quả](https://www.mdpi.com/2073-8994/18/11/1768) |
| Phương pháp mới để xử lý đầu ra thiếu, membership hoặc dữ liệu ghép bị ẩn trong bảng tổng | **REFUTED** cho claim rộng về phương pháp | Cận kết quả thiếu, giới hạn bảng 2×2 từ marginals, phép ghép cùng đầu vào và scorer gốc giải được các trường hợp quyết định. [Horowitz–Manski](https://doi.org/10.1080/01621459.2000.10473902) · [Imai và cộng sự, §2](https://imai.fas.harvard.edu/research/files/coarse.pdf) · [Peyrard et al.](https://dlab.epfl.ch/people/west/pub/Peyrard-Zhao-Eger-West_ACL-21.pdf) |

**Điều kiện mở tiếp.** Tìm một gói development đã tồn tại, được phép dùng, có hai đầu ra thực trên cùng tài liệu, trường native và độ chính xác khớp frozen comparator, cùng căn cứ độc lập có trước khi chấm cho hai cách hiểu còn hợp lệ. Khi nhận diện được gói cụ thể, kiểm trường nguồn và so trên cùng frame bằng scorer gốc, quy tắc đơn giản trên dự đoán giống nhau và cận ghép. Chỉ mở confirmatory nếu kết luận còn khác một cách có ý nghĩa sau đối chứng đó, hoặc nếu có một giả thuyết khoa học khác vượt được tiền lệ. MRZScanner không phát hành trọn bộ test; DLC-2021 đánh giá liveness trên giấy tờ mock. Hai nguồn này không cung cấp gói phù hợp cho quyết định trên. Giữ `GO_PREPARATORY_ONLY`, `NO_GO_SUPERIORITY`, `RESEARCH_SUBMISSION_HOLD` và P5B `INFEASIBLE`. [MRZScanner](https://docsaid.org/en/docs/mrzscanner/benchmark) · [DLC-2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC9323793/) · [Gate G12-R1](../g12_raven/DATA_AND_GATE.md).

## Tái lập

Tại root repository, với Python 3.11, thực hiện các lệnh sau. Cache chứa dữ liệu nghiên cứu công khai theo điều kiện của benchmark; repository chỉ lưu aggregate, mã, nguồn và hash. Số liệu so với đầu ra lưu trữ của người khác; xác minh thứ hai do cùng nhóm thực hiện và không phải xác nhận của một nhóm nghiên cứu bên ngoài.

```powershell
$cacheDir = 'research/evidence_contract/local/g12_r2'
python -m pip install --no-deps --only-binary=:all: --target "$cacheDir/libs" duckdb==1.4.3
$env:PYTHONPATH = (Resolve-Path "$cacheDir/libs").Path
python -B research/evidence_contract/g12_r2/verify.py --fetch
python -B research/evidence_contract/g12_r2/audit.py
```

Để kiểm trang chứng cứ trên cùng runtime Poppler 26.11.0, chạy `pdftoppm -f 97 -l 97 -r 115 -singlefile` lần lượt với hai PDF trong cache, mỗi lần chỉ định một prefix output riêng; so SHA-256 hai PPM. Các hash PDF, kết quả render, phiên bản, lệnh và thời gian chạy được ghi trong biên nhận. Không có inference, training, nhãn mới hay chạy lại D4/P5B. [Biên nhận](receipt.json) · [Nhật ký và điều kiện tiếp tục](STATE.md) · [Nguồn pin](sources.tsv).

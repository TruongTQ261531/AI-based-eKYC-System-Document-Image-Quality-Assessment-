# G12-R1 · Kết quả development và phản biện

## Kết quả đã kiểm

- 310 instance: 3 phản ví dụ thủ công, 243 tổ hợp có hệ thống của bốn verdict và ba constraint tables trên hai row, 64 instance theo bốn seed, 3–6 row, bốn topology. Hai truy vấn cho mỗi instance systematic và toàn bộ 12 tổ hợp metric/population cho các instance còn lại. 1.290 truy vấn khớp enumerator và convolution, gồm status, hai cận và quan hệ thứ hạng. Hai output trên mỗi query được mã hóa độc lập trong Z3, kiểm endpoint attainability, existence của counterexample ngoài cận, và chi tiết definedness. 2.580 báo cáo khớp, không có timeout trong lượt này. 2.664 đối chiếu strict margin giữa phép giảm và hull khớp. 9 bài unittest gồm sửa giả certificate, rank ở đúng biên, đổi arm/row, zero denominator và kiểm sort trên tập con. [Receipt](development-receipt.json) · [Tests](test_g12.py)
- 649 query có metric định nghĩa trong mọi thế giới, 472 chỉ định nghĩa một phần, 121 luôn thiếu mẫu số, 48 vô nghiệm. Trong nhóm đầu, 50 có hai chiều strict. Đây là tập kiểm có chủ ý bao phủ tình huống lỗi và biên. Tần số không ước lượng hành vi tự nhiên hay power.
- Baseline tối ưu nguyên tìm các cặp mẫu số đạt được rồi tối ưu cross-product tuyến tính ở mỗi cặp. Cùng 1.290 query, đều khớp hai cận và definedness, tổng 2.384 cặp mẫu số khả thi, tối đa 22 trên một query, không timeout. Phép tối ưu dùng chung cài đặt count vector với convolution. Kiểm SMT ban đầu mới là đường mã hóa metric riêng. Kết quả xác nhận reduction có thể thực thi. [Receipt](stratified-receipt.json)
- Stress 36 ô development, 3 lượt mỗi phương pháp, bốn seed, 8/16/32 row, block logic 1/2/4. Median ở 32 row khoảng 18,36 ms khi tính hull và 0,70 ms khi chỉ hỏi strict margin chung. Cùng một frame và cutoff, cả hai trả không chứng nhận ở 36/36. Canary positive được kiểm trong unittest. Đây là tiết kiệm do tính ít đầu ra hơn trên component nhỏ. Chưa có đối chiếu runtime với optimizer tổng quát, timeout coverage rộng, warm/cold protocol hoặc độ lệch tài nguyên native. [Số đo từng ô](development-receipt.json)
- Tập G11 dev gồm 720 cặp, 240 truth bị che bởi quy tắc lưu từ G11. Với checked so với asserted, cận paired tốt hơn marginal subtraction về thông tin trong bốn case sau. Z3 kiểm độc lập bằng biến số lượng nhãn chưa biết trên ba loại đóng góp signed. Phân tích mượn output cũ và giữ eligibility cố định. [Receipt](historical-receipt.json) · [Kiểm độc lập](verify_historical.py)

| Population | Độ lợi checked so với asserted | Sharp paired | Trừ cận biên |
| --- | --- | --- | --- |
| Matched | FAR asserted trừ checked | [0, 5/21] | [−47/132, 256/551] |
| Matched | Sensitivity checked trừ asserted | [−15/49, −10/69] | [−274/627, 47/1586] |
| Eligible | FAR asserted trừ checked | [0, 0] | [−1/2, 1/2] |
| Eligible | Sensitivity checked trừ asserted | [0, 0] | [−1/5, 1/5] |

Trên matched frame, checked không tăng FAR trong miền gán đã xét nhưng sensitivity luôn thấp hơn. Trên eligible frame, hai arm ngang nhau về hai endpoint. Điều này minh họa giá trị của paired accounting hơn phép lấy hai cận độc lập và không làm thay đổi quyết định superiority. “Matched” loại hàng thiếu đầu ra theo archive. Che truth là bài toán khác. Không chèn hidden truth của masked rows vào model. Phép tính không phải CI hay kiểm định trên population mới.

## Red team 1 · Toán và exactness

| Phản đối | Mức | Cách kiểm và kết luận |
| --- | --- | --- |
| A chỉ là FAQ và B là fractional programming với ký hiệu khác | FATAL với claim thuật toán mới | Có reduction xây dựng theo kích thước bảng factor. hủy claim rộng A/B. Giữ công cụ như kiểm toán kỹ thuật |
| Threshold một mẫu số có thể được dùng nhầm cho issued error hoặc hỗ trợ riêng | RESOLVED trong prototype | Chặn cả hai ở chính API. Kiểm equality margin, population và malformed witness |
| Hai cận kiểm trên different worlds hoặc thế giới rỗng gây false certificate | RESOLVED trong phạm vi | SMT kiểm lại bằng signed cross-products, endpoint witnesses, tồn tại mẫu số zero và cấu trúc thứ hạng. Loại universal rank khi thiếu definedness |
| Mô hình tải toàn bộ component lớn | MAJOR nếu claim scalability | Phức tạp theo kích thước component và count support. Stress chỉ có các component nhỏ, không khẳng định vượt MILP hoặc AQ |
| Z3 solver kiểm chứng mỗi chứng từ bằng cùng mô hình constraint | ACCEPTED_LIMITATION | Mã hóa metric và domain riêng ở Z3, input assumptions vẫn dùng chung. Kết luận chính xác có điều kiện. Chưa xuất proof trace tự kiểm ngoài solver |

Phản biện và cài đặt checker là AI cùng chat. Z3 là công cụ tính độc lập với đường Python, không phải independent human review hoặc kiểm định ngữ nghĩa của input.

## Red team 2 · Giá trị SE và thiết kế

| Phản đối | Mức | Kết luận |
| --- | --- | --- |
| Fixed eligibility đã biết trong G11 và 0/37 lịch sử không tạo ra biến động mẫu số do eligibility | FATAL với claim applicability trên eKYC hiện tại | New G11 dev result chỉ chứng minh paired accounting dưới che truth. Counterexample eligibility vẫn synthetic |
| Population riêng có thể đảo thứ hạng dù A tốt hơn trên giao | RESOLVED về báo cáo | Mọi so sánh gắn với population. Báo cả all/common/arm. Common issued-error vẫn có sự khác nhau về issuance |
| D đã có nghiên cứu về oracle mutation và rank distortion | MAJOR | Chen v3 làm audit thực, yếu tố khác là scorer corruption. Tái tính Bảng 4 với mỗi arm có 1.080 episodes và tổng exact từ bảng chuyển: hai cặp đảo chiều point order qua hai scorer. Ví dụ DeepSeek-V4.1-Flash trừ Qwen3.7-Plus từ +0,28 tới −8,80 pp. Đây là finite sensitivity theo hai scoring policy đã công bố, không phải raw replay, scientific validation hoặc một xếp hạng mới. Bài gốc còn nêu CI archived chứa zero. [Nguồn chính](https://arxiv.org/html/2610.16067v3) · [Receipt](external-receipt.json) |
| Bộ label thiếu đã có bằng chứng ngoại miền, nhưng case thực sự về source-eligibility chưa có | MAJOR | CORD cho gap/visibility từ published audit, ExtractBench Pro cho truth do generator và metadata về accepted readings. Chưa có frame độc lập có đủ quyền, paired outputs và hai cách diễn giải admissibility chính đáng để chạy cùng estimand |
| Nhân số ca synthetic sẽ giải quyết bằng chứng thật | FATAL với suy luận ngoại suy | Corpus và stress đánh giá exactness và hiệu năng. Số lượng synthetic không đánh giá prevalence, hiệu quả tự nhiên hoặc calibrate CI |

## Quyết định theo A–D

| Candidate | Kết luận phiên này | Bằng chứng còn cần |
| --- | --- | --- |
| A. Count-vector DP | PROVED trên factor table hữu hạn. Killed với claim lý thuyết rộng | Một structural bound thực sự tách khỏi FAQ và một phân bố instance có ý nghĩa |
| B. Exact threshold | PROVED trên mẫu số chung. Specialized calculation và integer stratification khớp ở các phạm vi kiểm tương ứng | So cùng output và budget ở quy mô thực tế. Chưa có delta thuật toán mới |
| C. Paired semantic coupling | PROVED counterexamples và fixed-population audit. Sống như hướng chẩn đoán, novelty chưa xác lập | Trường hợp độc lập có evidence scopes mơ hồ thực sự và phép đo incremental utility so với validation thông thường |
| D. Semantic mutation | Refuted claim rộng. Bằng chứng ngoại miền công bố đủ để định động cơ và giới hạn | Bằng chứng level-row tương thích rights và không sao chép kết quả Chen. Dừng mở engine acquisition/repair ở checkpoint này |

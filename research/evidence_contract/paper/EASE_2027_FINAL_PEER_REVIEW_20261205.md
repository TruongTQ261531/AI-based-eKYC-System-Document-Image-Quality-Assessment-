# Phản biện giả lập Research Papers EASE 2027 và kiểm toán chuẩn thực nghiệm

**Ngày 05/12/2026 · Khuyến nghị Weak Reject · Độ tin cậy 4/5 · `RESEARCH_SUBMISSION_HOLD`.**

Bài có cơ sở cho một kết luận hẹp: panel lịch sử không thể cung cấp phép so sánh hiệu quả đã khóa. Bằng chứng cũng phân biệt được rút phán quyết, mất coverage và cải thiện lỗi thật. Với bản hiện tại, giá trị khoa học tăng thêm so với kiểm schema, reference và thiết kế thống kê thông thường vẫn chưa đủ thuyết phục cho Research Papers. Thiếu mô tả sinh dữ liệu P5B và đường dẫn tái lập khả dụng cũng khiến reviewer khó đánh giá kết quả độc lập. Đây là khuyến nghị phản biện, không phải quyết định của hội nghị hay ước lượng khả năng được nhận.

## A. Bản PDF và đánh giá chỉ dựa trên manuscript

- Bản đọc **`research/evidence_contract/local/g10_final_20261205/main.pdf`**. SHA-256 **`1a040eec5c7df7671ec7fee864da34877b6a18ee4f4948d1be355536834d46f0`**, khớp giá trị yêu cầu và `build.json`. 126.249 byte, 8 trang US Letter. Baseline remote main **`dff2724eb3f89b93bc7151bdd71aa029594ca43a`**, có `efc78f4`, `e837d58`. Bản dựng ghi nguồn `e837d58`, ACM acmart 2.22, Tectonic 0.17.0, 22 mục tài liệu tham khảo và font nhúng.
- Đọc văn bản và xem bản render cả tám trang trước khi dùng báo cáo dự án giải thích thiếu sót. Ghi nhận PDF-only dưới đây tách khỏi đối chiếu ở E. “Tr.” là số trang PDF. Các trích đoạn tiếng Anh là mốc tra cứu trong bản đọc.

| Mục | Mốc trong PDF | Nhận xét reviewer trước khi xem hiện vật |
| --- | --- | --- |
| Tiêu đề và abstract | Tr. 1, “When Literal Checks Do Not Establish Reference Eligibility”, “37 historical candidates”, “55,200 synthetic cohorts” | Tiêu đề và abstract đúng giới hạn. Nói rõ 37/37 literal, 0/37 eligible, 72 ca tái dùng ở hai tier và parity 144 cặp. Cần thấy ngay 37 lần đạt literal không phải hiệu quả của một baseline được thực thi hoặc 37 lỗi thật. C1, C4. |
| Động lực và vấn đề | Tr. 1 §1, “The decision affected is whether to enroll a panel”. Tr. 2 §2, “beyond ordinary schema and protocol validation” | Lý do dừng nghiên cứu cụ thể. Phần khó là xác định phần nào ngoài một kiểm tra schema tốt vẫn thay đổi suy luận khoa học. Reviewer không thể xác minh lợi ích chuyển giao từ case này. C4, U1. |
| RQ và đóng góp | Tr. 2 §3, ba câu “Which pointwise state transitions…”, “What tradeoffs…”, “Can a historical source-removal panel…”. Tr. 5 §5, “successive prerequisites” | Cùng phục vụ quyết định có được phép diễn giải efficacy hay không. RQ1 kiểm hành vi, RQ2 phân biệt estimand với điều kiện suy luận, RQ3 kiểm đầu vào của một nghiên cứu cụ thể. Không thể gộp thành ba lần xác nhận độc lập. C4. |
| Related work | Tr. 1–3 §2 và Bảng 1, oracle assessment [7–9,19], “reference revision” [11], false satisfaction [10], abstention và document grounding | Phân biệt hợp lý intervention, đối tượng và endpoint. Chưa chứng minh schema/reference checks có sẵn sẽ bỏ qua đúng quyết định nào. Tr. 6–7 §6 ghi rõ hạn chế tiếp cận full text [10]. C4, U1. |
| So sánh phần mềm | Tr. 2 §3.1, “valid TD3 literal that agrees”, “does not independently implement the resolver”. Tr. 3–4 §4.1, Bảng 2–3 | Thiết kế matched giữ cố định đầu vào, outputs và guards. Withdrawal-only phần lớn do nhánh phần mềm. Ca dựng xác nhận thực thi các nhánh, không ước lượng tỷ lệ ngoài thực tế. Flat chia sẻ resolver. 144/144 state-grade parity và 28/10 chênh reason hỗ trợ kết luận hẹp, không thiết lập một baseline độc lập hay ưu thế kiến trúc. C4, U2. |
| Chọn ca và truth | Tr. 2 §3.2, “58 frozen symbolic controls with 14 additions”, “not independently observed fault truth” | Có chủ đích kiểm nhánh, cùng 72 ca ở hai tier. Thiếu mô tả tóm tắt quy trình khóa/matching panel lịch sử và mốc audit trong bài. Không biết liệu reviewer có tự kiểm được mapping/precision. C3. |
| Kế toán hữu hạn | Tr. 3 §3.2 và tr. 4 §4.2, “complete matched analysis frame”, “available class capacities” | Tách missing outputs, UNKNOWN, INVALID_TEST và missing truth. Hai biên riêng có thể không cùng đạt. Ví dụ 80 nonfault/20 fault minh họa cùng sáu alarm withdrawals cho FAR giảm 7,5 điểm hoặc sensitivity giảm 30 điểm. Không suy từ ví dụ ra tần suất. C6 chỉnh tên metric. Bản chất phép tính đã đủ. |
| Mô hình thống kê | Tr. 4–5 §4.2, “23 feasible synthetic scenarios”, “within-ID dependence”, “pointwise 95% Wilson limits” | Bài đã nêu ba ngưỡng endpoint, ba mục tiêu vận hành thống kê, cỡ cohort, hai pha, Wilson pointwise và cách quyết định. Thiếu joint generator, thông số mặc định, cụm template, phạm vi null dùng để chọn, cách seed và căn cứ các ngưỡng. Reviewer chưa thể lập lại mô hình hoặc đánh giá realism từ PDF. C2, U3. |
| Kết quả P5B | Tr. 5 §4.2 “zero joint passes”, “rare-fault scenario”. Tr. 6 Bảng 4 “Sensitivity coverage, mixed alternative” | Bảng phân biệt power, null và conditional coverage. Hai phương pháp nhìn mạnh ở alternative nhưng fail hiệu chuẩn. Thủ tục bảo thủ không có power ở điểm đó. Cần nói rõ không phát hành cận thuộc mẫu số power/size, coverage có điều kiện. Báo trì hoãn hiếm lỗi trực tiếp trong caption hoặc gần bảng. C2, C6. |
| Kết quả lịch sử | Tr. 5 §4.3 “37-case rights-limited subset”, “zero measured paired real-output oracle comparisons”. Tr. 6 Bảng 5 | Kết quả 0/37 là bất tương thích cấu trúc với comparator, không phải 37 UNKNOWN hay sai số OCR. Số category theo physical ID có giao nhau. Giữ phân biệt mapping slot, precision, chiếu ngày, pixel polygon, byte crop và readability. C3, C6. |
| Thảo luận | Tr. 5 §5 “A checksum-only criterion would admit all 37 under the recorded literal predicate”. Tr. 6 §5, Bảng 6 | Câu đầu hàm ý một quy tắc checksum-only riêng đã được đánh giá, trong khi §4.3 chỉ đếm hai predicate lưu. Bảng 6 chọn hành động hợp lý cho ca này nhưng chưa chứng minh tính hữu ích tăng thêm của thứ tự checklist. C1, C4. |
| Threats | Tr. 6–7 §6, “shared resolver”, “assumed probability mixtures”, “added practical or scientific value” | Bốn nhóm threats rõ. Cần nêu rành mạch kiểm tra xác minh mô hình khác với fit dữ liệu, guard cluster có thể làm nhiều cohort không có cận và giới hạn quyền của nguồn lưu. Không dùng thêm phiếu để xử lý. C2, C3. |
| Tái lập | Tr. 7 §7 “63-file internal reproduction candidate”, “currently unavailable for independent download” | Scope và giới hạn kể trung thực. Reviewer không tải được gói, không đối chiếu phép đếm từ PDF. Vấn đề khoa học là thiếu mô tả và đường truy vết của phần có thể kiểm tra. Tôn trọng ngoại lệ quyền đối với phần phải giữ nội bộ. C2, P0.1. |
| AI và con người | Tr. 3 §3.3, “OpenAI ChatGPT and Codex”, “independent human validation”. Tr. 2 §3.2 “No private reviewer judgments…” | Disclosure ở đúng phần phương pháp, có các chức năng chính. Nên ràng từng hoạt động có ảnh hưởng với ba lớp bằng chứng và mức xác minh. Việc không có phán quyết riêng trong kết quả không chứng minh tất cả upstream activity đã được xác nhận về ethics. P0.2, C3. |
| Kết luận | Tr. 7 §8, “this particular efficacy comparison should not be interpreted as designed” | Nhất quán với abstract về phạm vi và parity, nhưng câu hành động dễ hiểu là đã có kết quả efficacy để diễn giải. Nói panel không thể tạo matched comparison theo target đã khóa. C4. |
| References và trình bày | Tr. 7–8 References, [10], [11], [21]–[22], Bảng 1–6 tr. 3–6 | 22 mục, trang cuối thưa, 6 bảng văn bản đọc được, không có đồ thị. Tr. 1 hiển thị Anonymous Author(s), không thấy clipping hay overlap. Không cần thêm hình trang trí hoặc lấp trang 8. Chú thích Bảng 4–5 cần tự đủ mẫu số. C6. Thiếu metadata phụ theo receipt, C7. |

## B. CFP và chính sách áp dụng

Nguồn trực tuyến đối chiếu ngày 05/12/2026. Trang Research Papers 2027 truy cập được qua điều hướng chính thức từ trang hội nghị. [CFP Research Papers 2027](https://conf.researchr.org/track/ease-2027/ease-2027-papers) · [Important Dates](https://conf.researchr.org/dates/ease-2027)

| Phân loại | Điều kiện xác minh | Trạng thái của bản đọc |
| --- | --- | --- |
| Scope / tiêu chí khoa học | Meta-science, đánh giá công cụ/quy trình SE, testing, AI4SE và SE4AI đều trong scope. Quantitative simulation là một phương pháp được liệt kê. Kết quả âm tính/không có ý nghĩa thống kê được hoan nghênh. | **PASS** cho scope và phương pháp. Đánh giá negative result dựa trên đóng góp và căn cứ, không dựa vào dấu của hiệu ứng. |
| Bắt buộc · định dạng | PDF qua EasyChair, tối đa 10 trang nội dung kể cả bảng/hình/phụ lục và thêm tối đa 2 trang chỉ references. ACM Primary Article Template, `sigconf,review,anonymous` và conference line theo CFP. | **PASS** trên bản review, 8 trang, nội dung kết thúc tr. 7. Ghi nhận formatting từ PDF và receipt G10. EasyChair chưa được dùng. |
| Bắt buộc · ẩn danh | Không tên/tổ chức trong review PDF. Tự trích dẫn ngôi thứ ba. Mọi supplement được dẫn phải ẩn danh. | **PASS** trên bề mặt PDF đã đọc và metadata theo receipt. **NOT_VERIFIABLE** cho release candidate chưa giao reviewer. G09 có notice bản quyền cần giữ, có thể làm lộ danh tính. |
| Bắt buộc · nguyên gốc và trung thực | CFP yêu cầu kết quả nguyên gốc chưa xuất bản, dẫn chính sách ACM về đạo văn, misrepresentation và falsification. Áp dụng chính sách ACM về prior publication/simultaneous submissions theo phạm vi ACM. | **NOT_VERIFIABLE** về lịch sử gửi/đăng từ PDF. Trạng thái nội bộ là bản tác giả, chưa có nộp theo receipt này. Xác nhận trên bản thực nộp. Không biến khác biệt endpoint thành bằng chứng ưu tiên khoa học. [ACM policy](https://www.acm.org/publications/policies/simultaneous-submissions) · [Bản diễn giải chính sách ACM](https://2027.sigcse-ts.acm.org/info/authorship-policies) |
| Bắt buộc · Open Science | CFP yêu cầu tuân thủ SIGSOFT Open Science Policy. Chính sách yêu cầu statement về khả dụng sau kết luận, khuyến khích chia sẻ những gì có thể phát hành, có ngoại lệ hợp lý về quyền, ethics và khả thi. | **PARTIAL**. Tr. 7 §7 có tuyên bố thực trạng nhưng nằm trước kết luận. Đổi heading và vị trí, nêu riêng lý do giữ dữ liệu nguồn và tình trạng gói có thể chia sẻ. Không coi việc thiếu ZIP công khai tự nó là desk rejection. GitHub dev không thay kho lưu trữ bền vững. [SIGSOFT Open Science Policy](https://github.com/acmsigsoft/open-science-policies/blob/master/sigsoft-open-science-policies.md) |
| Bắt buộc · AI và authorship | 2027 dẫn chính sách ACM. Cách dùng AI có ảnh hưởng trực tiếp đến kết luận phải mô tả chi tiết trong Methods, AI hỗ trợ việc viết có thể được dẫn tự nguyện theo bản chính sách ACM được trích dẫn. Tác giả con người chịu trách nhiệm và xác minh nội dung. | **PARTIAL**. Tr. 3 §3.3 đã có công cụ và hoạt động. Chi tiết còn lại là ràng mỗi tác vụ nghiên cứu với hiện vật, ai/cách nào đã kiểm, điều nào thực sự chưa biết. Không giả định phiên bản model, prompt hoặc xác nhận tác giả cuối. [ACM Policy on Authorship](https://www.acm.org/publications/policies/new-acm-policy-on-authorship) · [Trích dẫn policy ACM hiện hành và phạm vi disclosure](https://2027.sigcse-ts.acm.org/info/policies-ai) |
| Bắt buộc nếu áp dụng · ethics | CFP dẫn chính sách ACM cho nghiên cứu liên quan human participants/subjects. ACM yêu cầu tuân thủ chuẩn và phê duyệt tại địa phương nếu áp dụng. Tác giả chịu trách nhiệm. | **PARTIAL** cho mô tả secondary provenance. **NOT_VERIFIABLE** với bất kỳ kết luận pháp lý, institutional approval, consent ban đầu nằm ngoài hồ sơ. Không có endpoint lấy từ phiếu người trong bài. Không áp standard thiết kế experiment with human participants cho bài này. [ACM human-subject policy](https://www.acm.org/publications/policies/research-involving-human-participants-and-subjects) · [Trích policy ACM](https://2027.sigcse-ts.acm.org/info/authorship-policies) |
| Bắt buộc · hạn nộp | Abstract 15/01/2027 AoE, paper 22/01/2027 AoE. Thông báo 12/03/2027 AoE. Hội nghị 15–18/06/2027 tại Hà Nội. Sau nhận có đăng ký và trình bày của ít nhất một tác giả, xuất bản OA theo ICPS, có thể có APC. | Mốc CFP đã xác minh. Điều kiện sau nhận chưa phát sinh. |
| Scientific review | Soundness, Significance, Novelty, Verifiability and Transparency, Presentation. Reviewer được khuyến khích dùng đánh giá theo chuẩn. | Điểm ở D. Thang 1–5 là nội bộ, CFP không cung cấp thang hoặc xác suất chấp nhận. |
| Desirable | Supplement ẩn danh có thể tái lập, nơi lưu bền vững và license phù hợp khi được phép. Mô tả đầy đủ giao thức và bất định. | Ưu tiên hiện vật đang có. Exact-version release hiện chờ. |
| Không áp dụng | Quy định riêng của Short Papers, Reproducibility and Negative Results, AI Models/Data, Journal First. Artifact badge. Experiment with participants hoặc khảo sát để xác nhận checklist. | **NOT_REQUIRED** cho lần phản biện này. Không suy yêu cầu từ track khác. |

**So sánh CFP lịch sử.** Năm 2024 giới hạn 10 trang tính cả references, có nêu rõ không đồng thời nộp/đang review nơi khác và yêu cầu Data Availability, có điều chỉnh khi không thể chia sẻ về ethics/quyền. Năm 2025 và 2026 dùng 10+2 references-only, ACM review/anonymous, double anonymity, SIGSOFT Open Science, policy về ethics khi liên quan, và đều nhận nghiên cứu kết quả âm tính. Năm 2027 tiếp tục 10+2, ghi riêng liên kết ACM AI authorship, conference line và lịch nộp của năm đó. Nội dung bắt buộc năm 2027 lấy từ CFP và policy được dẫn, không gán các điều khoản riêng của 2024–2026. [EASE 2024](https://conf.researchr.org/track/ease-2024/ease-2024-papers) · [EASE 2025](https://conf.researchr.org/track/ease-2025/ease-2025-research-papers) · [EASE 2026](https://conf.researchr.org/track/ease-2026/ease-2026-research-papers) · [EASE 2027](https://conf.researchr.org/track/ease-2027/ease-2027-papers)

**Giới hạn truy cập.** URL chính sách trung tâm ACM trả lỗi truy xuất trong công cụ. Phần cần thiết đối chiếu qua trang SIGCSE do ACM tổ chức, nơi dẫn và trích policy chung. Không mượn quy định của SIGCSE cho EASE. Không xác minh tài khoản, màn hình EasyChair, danh sách tác giả cuối hoặc ngoại lệ chưa được quyết định.

## C. ACM SIGSOFT Empirical Standards

Áp dụng General cho toàn bài, Quantitative Simulation cho phần P5B, Methodological Guidelines and Meta-Science cho hệ quả §5, Multi-Methodology cho cách nối ba lớp bằng chứng, Sampling cho panel lịch sử. Đây là một audit điều kiện nghiên cứu dùng phần mềm đóng băng và ca dựng có chủ đích. Engineering Research không chi phối vì bài không đưa ra đánh giá một artifact mới hay checklist đã được xác nhận như phương pháp mới. Các thuộc tính được ghi bằng diễn giải ngắn theo thứ tự chuẩn. Mức **cao** là rủi ro ảnh hưởng kết luận hoặc sẵn sàng nộp, **vừa** là thiếu báo cáo ảnh hưởng đánh giá, **thấp** là chỉnh nhỏ. Các mã C/P0/U trỏ đến H và hiện vật chỉ bổ sung mức có thể kiểm trong nội bộ. [ACM SIGSOFT Standards](https://www2.sigsoft.org/EmpiricalStandards/docs/standards) · [Supplements](https://www2.sigsoft.org/EmpiricalStandards/docs/supplements)

### General · 18 essential attributes

| Thuộc tính | Kết quả và mốc PDF | Bằng chứng thêm / thiếu sót / mức / sửa tối thiểu |
| --- | --- | --- |
| G1. Purpose/problem/RQ | **PASS** · tr. 1 §1. Tr. 2 §3 | Ba RQ và câu hỏi chung rõ. |
| G2. Motivation | **PASS** · tr. 1 §1 “decision affected” | Có quyết định tuyển panel cụ thể. U1 giới hạn ý nghĩa ngoài case. |
| G3. Definitions | **PARTIAL** · tr. 2–3 §§3.1–3.2. Tr. 5 §4.2 | FAR và F/N/D được định nghĩa. “All-fault” dễ đọc như latent all faults, MATH xác định denominator có truth. Thấp, C6. |
| G4. Names methodologies | **PASS** · tr. 2 §3. Tr. 4–5 §4.2 | Matched controls, finite-frame method, synthetic calibration, historical technical audit. |
| G5. Appropriate method | **PASS** · tr. 2 §3, tr. 5 §4.3 | Phù hợp để xác nhận nhánh, nhận dạng và eligibility. U1–U3 giới hạn ngoại suy. |
| G6. What/where/when/how data obtained | **PARTIAL** · tr. 2 §3.2. Tr. 5 §4.3 | G04.5 có ngày, joins và đối sánh native, P5B design có generator và date. Thiếu trong bài. Vừa, C2–C3. |
| G7. Detailed analysis | **PARTIAL** · tr. 4–5 §4.2, tr. 5 §4.3 | Giải tích đủ để theo dõi, mô phỏng và pipeline audit thiếu chi tiết. Vừa, C2–C3. |
| G8. Results | **PASS** · tr. 3–6 §4, Bảng 2–5 | Có denominators và kết quả âm tính, giữ số liệu. |
| G9. Direct RQ answers | **PASS** · tr. 3–6 §§4.1–4.3, tr. 5 §5 | RQ1 transition, RQ2 bounds/calibration, RQ3 eligibility. |
| G10. Test assumptions and checks | **PARTIAL** · tr. 4–6 §§4.2, 6 | Wilson pointwise, shared truth và threats đã có. Chi tiết independence theo procedure, issuance và calibration điểm cần nêu. Cao, C2 và U3. |
| G11. Implications | **PASS** · tr. 5–6 §5, Bảng 6 | Liên kết năm kiểm tra với hành động, C1, C4 làm chính xác hơn. |
| G12. Major limitations | **PASS** · tr. 6–7 §§6–7 | Đã nêu controls, template, thiếu truth, parity, mô hình giả định và giới hạn availability. C2 cụ thể hóa. |
| G13. Clear evidence-linked conclusions | **PASS** · tr. 7 §8. Tr. 3–6 §4 | Bounded conclusion có căn cứ. C4 sửa câu hành động. |
| G14. Contribution to collective knowledge | **PARTIAL** · tr. 2 §2, tr. 5–6 §5 | Một case diagnostic có thể dùng được. Thêm giá trị ngoài schema/protocol hiện chưa được thiết lập. Cao, C4 và U1. |
| G15. Accurate language | **PARTIAL** · tr. 5 §§4.3, 5 | Hai predicate có bằng chứng. Câu “checksum-only criterion” dễ chuyển thành một đối chứng chưa chạy. Cao, C1. |
| G16. Risks/harms/mitigation | **PARTIAL** · tr. 2 §3.2, tr. 5 §4.3, tr. 7 §7 | Nêu không dùng phiếu và giữ dữ liệu hạn chế. Thiếu lý do rights minimization, provenance và ranh giới sử dụng. Xem secondary ethics. Vừa, C3/P0.1. |
| G17. Visual fidelity | **NOT_APPLICABLE** với đồ thị · tr. 3–6 Bảng 1–6 | Không có quantitative graphics. Bảng chữ đọc được, C6 cải thiện chú thích. |
| G18. Applicable empirical standards | **PARTIAL** · tr. 2–7 §§3–7 | Xem các chuẩn bên dưới. Vừa, C2–C4 và P0.1. |

### Simulation (Quantitative) · tất cả essential attributes

| Thuộc tính | Kết quả và mốc PDF | Bằng chứng thêm / thiếu sót / mức / sửa tối thiểu |
| --- | --- | --- |
| S1. Suitability of simulation | **PASS** · tr. 2 §3.2, tr. 4–5 §4.2 | Operating characteristics đòi hỏi lặp cohort với luật truth có thể kiểm soát, không cần natural reader run. Hạn chế mô hình ở U3. |
| S2. Model, inputs, responses | **PARTIAL** · tr. 4–5 §4.2, tr. 6 Bảng 4 | `design.json` và `p5b_simulation.py` có probabilities, clustering, tham số và luật thiếu truth. PDF thiếu flow và giá trị chính. Cao, C2. |
| S3. Underlying simulation approach | **PARTIAL** · tr. 4–5 §4.2 | Hiện vật mô tả joint categorical Monte Carlo, dùng chung draw cho cả ba phương pháp và template stress. Vừa, C2. |
| S4. Tools, versions, environment | **FAIL** về báo cáo · tr. 4–5 §4.2 và tr. 7 §7 | Không thấy pinned simulation runtime trong bài. `receipt.json` ghi Python/NumPy/SciPy và Windows AMD64. Vừa, C2. |
| S5. Calibration data, procedures and context | **PARTIAL** · tr. 4–5 §4.2, tr. 6 §6 “assumed probability mixtures” | Có stage calibration một tập sinh. Không fit tham số bằng dữ liệu thực. Design ghi scenario đầu vào. Thiếu phân biệt tuning của procedures, Monte Carlo calibration và real-world model calibration. Cao, C2/U3. |
| S6. Verification and validation across abstraction levels | **PARTIAL** · tr. 6 §6, tr. 7 §7 | Receipt P5B có kiểm cell, same-seed và saved summary. Thực tế khớp model không thể xác minh. Báo tách conceptual invariants, verification code và giới hạn validation. Cao, C2/U3. |
| S7. Protocol, variables, scenarios, runs and termination | **PARTIAL** · tr. 4–5 §4.2 | Có 23/24, 800/1.600, điểm ngân sách. Thiếu full decision set, seed provenance, labels và stop rule. `design.json` có đủ. Cao, C2. |
| S8. Threats based on data/model | **PASS** · tr. 5 §4.2 và tr. 6 §6 | Thiếu calibration từ panel thực, independence vỡ theo template, issuance và lựa chọn được nêu ở mức chính. C2 định lượng/đặc tả. |
| S9. Explicit assumptions | **PARTIAL** · tr. 4–6 §§4.2, 6 | Hiệu ứng, truth missingness và dependence chỉ có tên trong PDF. Kịch bản và giới hạn có trong design/G10. Cao, C2/U3. |

### Methodological Guidelines and Meta-Science, Multi-Methodology

| Thuộc tính essential | Kết quả và mốc PDF | Thiếu sót / mức / cách xử lý |
| --- | --- | --- |
| M1. Information useful to researchers | **PARTIAL** · tr. 5–6 §5, Bảng 6 | Audit cho một quyết định cụ thể, còn khoảng cách với thực hành thông thường. Cao, C4/U1. |
| M2. Recommendations for future research | **PASS** · tr. 6 §5, tr. 7 §8 | Cần frame tương thích, matched outputs, truth và calibration. Đã nêu. |
| M3. Clear valid supporting arguments | **PARTIAL** · tr. 4–6 §§4.2–5 | Phép đếm và ví dụ hỗ trợ phân biệt. Câu checksum-only và sức mạnh chuyển giao cần giới hạn. Vừa, C1/C4. |
| MM1. Justifies combining methods | **PASS** · tr. 1 §1, tr. 5 §5 | Các prerequisite nối nhau và answer types khác nhau. |
| MM2. Overall purpose of mix | **PASS** · tr. 1 §1, tr. 2 §3 | Một quyết định về phép so sánh. |
| MM3. Describes combined design | **PASS** · tr. 2 §3.2, tr. 5 §5 | Ba lớp riêng, không gộp denominator hay giả thuyết. |
| MM4. Describes phases/timing | **PARTIAL** · tr. 2 §3.2, tr. 4–5 §4.2 | Dùng từ archived/historical nhưng thiếu mốc phân lớp và giao thức khóa. Vừa, C2/C3. |
| MM5. Aligns design with RQs | **PASS** · tr. 2 §3, tr. 5 §5 | Một lớp hoặc lập luận chính theo từng RQ. |
| MM6. Integrates answers | **PASS** · tr. 5–6 §5, Bảng 6 | Tích hợp ở quyết định/điều kiện, không dùng nhiều nguồn làm xác nhận cùng một effect. C4 giữ thứ tự ứng dụng. |
| MM7. Limits of integration | **PASS** · tr. 5–7 §§5–6 | Không nối P5B thành estimate cho 37 ca. Không suy kết quả này sang quan hệ/structure. |

**Engineering Research** · **NOT_APPLICABLE** với hồ sơ chính, tr. 6 §5 và tr. 7 §8. Nếu đọc thành paper giới thiệu artifact mới, mô tả artifact, lý do liên quan, đánh giá khái niệm, giả định và notation có phần đáp ứng (§§2–5), phương pháp matched controls được đặt tên, nhưng hiệu quả trên study/benchmark độc lập và so với state of the art chưa có căn cứ. Shared-resolver parity không hỗ trợ claim hơn một công nghệ khác. Giữ cách đặt vấn đề về điều kiện đánh giá (C4), không nhập G05.6 để tạo thêm novelty giả. Benchmarking đầy đủ không áp dụng cho một branch/conformance characterization. Cũng không áp các tiêu chí systematic review cho tìm tài liệu có mục tiêu. [Engineering Research và Benchmarking](https://www2.sigsoft.org/EmpiricalStandards/docs/standards)

### Supplements

| Thuộc tính / phạm vi | Kết quả và mốc PDF | Căn cứ, mức, xử lý tối thiểu |
| --- | --- | --- |
| Sampling · mục tiêu | **PASS** · tr. 2 §3.2, tr. 5 §4.3 | Khảo sát khả năng dùng panel cố định, không ước lượng tần suất. |
| Sampling · bước lọc | **PARTIAL** · tr. 5 §4.3 | 45 → 37 theo quyền. Căn cứ tám loại trừ và binding chưa đủ. Vừa, G04.5 và D10 → C3. |
| Sampling · phù hợp mục tiêu | **PARTIAL** · tr. 5 §4.3 | Hợp cho chẩn đoán panel dự kiến. Thêm lý do vì sao giới hạn quyền không liên quan observed effects. Vừa, C3. |
| Sampling · căn cứ lựa chọn đối tượng | **PARTIAL** · tr. 2 §3.2, tr. 5 §4.3 | 58+14 có mục đích. Điểm thuộc panel và join chưa mô tả đủ. Vừa, C3. |
| Sampling · sample size | **PASS** · tr. 2 §3.2, tr. 5–6 §4.3/Bảng 5 | 72 lặp tier, 37 trên 18 và 3 templates. Số synthetic theo pha. |
| Sampling · bốn mục chỉ khi cần đại diện | **NOT_APPLICABLE** · tr. 5 §4.3 và tr. 6 §6 | Không có mục tiêu đại diện, nên không cưỡng ép population, thuật toán lấy mẫu đại diện, kiểm độ đại diện hay chứng minh bias sampling như sampling xác suất. Chọn thông tin provenance đủ kiểm tra theo C3. |
| Open Science · availability statement / ngoại lệ / archive / license | **PARTIAL** · tr. 7 §7 | Supplement đánh dấu desirable. Phân biệt với CFP yêu cầu tuân policy. G09 receipt nội bộ. Lý do giữ chi tiết hợp lý, cần heading/vị trí đúng và ranh giới gói. Cao, P0.1. |
| Statistical analysis · assumptions và coverage | **PARTIAL** · tr. 4–6 §4.2/Bảng 4 | Danh mục supplements công khai không có mục riêng tên Statistical Analysis. Dùng General G10 và Simulation S2–S9. Ghi test intersection–union, strict margin, n cố định, số event/issued, bootstrap guard, không có bảo đảm simultaneous hoặc coverage ngoài grid. Cao, C2/C6. |
| Information Visualization | **NOT_APPLICABLE** · tr. 3–6 | Supplement loại bảng mã hóa dữ liệu bằng chữ. Giữ số đếm dễ đọc và chú thích, C6. |
| Human Participants, IRR/IRA, Registered Reports | **NOT_APPLICABLE** với claim hiện hành · tr. 2 §3.2, tr. 5 §4.3 | Không dùng kết quả phiếu, identity, rationale, adjudication hoặc agreement làm biến, truth hay điều kiện phân tích. Đây không phải registered report. Commit thiết kế có trước không đồng nghĩa public preregistration. Không yêu cầu tác vụ người mới. |

**Ethics (Studies with Secondary Human Data).** MIDV-2020 được mô tả là mock documents. Không gán status nghiên cứu chủ thể người chỉ vì chủ đề giấy tờ, nhưng dùng checklist secondary data thận trọng với lớp hình/annotation kế thừa có chân dung nhúng và điều khoản nguồn. Có provenance cấp audit và tài liệu quyền sử dụng. Không suy từ D10 rằng có ethics approval hay consent bao quát. Căn cứ ở tr. 2 §3.2, tr. 5 §4.3, tr. 7 §7, G04.5, đánh giá rights D10 và G09 scan. [Ethics (Studies with Secondary Human Data)](https://www2.sigsoft.org/EmpiricalStandards/docs/supplements)

| Thuộc tính essential | Trạng thái, lỗ hổng và sửa |
| --- | --- |
| E1. Harms đối với custodian/subjects | **PARTIAL** · tr. 7 §7, ảnh và reuse ngoài phạm vi nhắc gián tiếp. Vừa, C3/P0.1 nêu rủi ro rights và tái định danh khi phát dữ liệu kèm. |
| E2. Mitigations | **PARTIAL** · tr. 5 §4.3, tr. 7 §7, có loại theo quyền và hạn chế phân phối. Thêm nguyên tắc aggregate-only từ hồ sơ hiện có. Vừa, C3. |
| E3. Risk/benefit justification | **PARTIAL** · tr. 1 §1, tr. 7 §7, dùng tối thiểu cho kết luận eligibility. Gắn lợi ích vào số đếm thay vì phổ biến ảnh. Vừa, C3. |
| E4. Legitimate grounds for access | **PARTIAL** · tr. 2 §3.2, tr. 5 §4.3. Citation và subset có sẵn. Bổ sung provenance và license audit, không mở rộng quyền. Cao, C3. |
| E5. Original permissions | **NOT_VERIFIABLE** · tr. 5 §4.3. License bộ dữ liệu là căn cứ phạm vi đã ghi. Chain quyền chân dung nhúng chưa được xác minh toàn bộ. Cao, mô tả giới hạn C3. Không tuyên bố consent. |
| E6. Capture provenance and consent | **PARTIAL** · tr. 2 §3.2, ghi tên nguồn nhưng không ghi native annotation, acquisition controls và phần không xác minh về nguồn gốc. Cao, C3. |
| E7. Privacy/reputation and joins | **PARTIAL** · tr. 7 §7, loại ảnh/phiếu. Chỉ mô tả join hash/physical-ID nội bộ và công bố tổng hợp ở mức panel. Vừa, C3/P0.1. |
| E8. Use and downstream disclosure under terms | **PARTIAL** · tr. 7 §7, chủ trương giữ copyright có sẵn. Tách giới hạn corpus/candidate và rủi ro anonymity artifact riêng. Cao, P0.1. |

Các mục khảo sát/multiple raters hoặc stakeholder validation thuộc phương pháp khác hoặc mức desirable/extraordinary. Không đổi nhiệm vụ nghiên cứu chỉ để đáp ứng một thuộc tính không áp dụng.

## D. Điểm theo năm tiêu chí EASE

| Tiêu chí | Điểm | Bằng chứng mạnh nhất và phản đối hợp lý nhất | Có thể xử lý đến đâu |
| --- | ---: | --- | --- |
| Soundness | **3/5** | §§3–4 giữ matched pair, endpoint, truth và eligibility tách biệt. Công thức joint capacity có kiểm độc lập nội bộ, hai pha P5B có thất bại nhất quán theo gate, G04.5 cố định native field. Phản đối mạnh nhất là §5 gợi ý baseline checksum-only và §4.2 cho quá ít chi tiết để xét liệu case sinh kịch bản hay hiệu chuẩn có ý nghĩa. | C1–C3 sửa diễn giải và làm bằng chứng có sẵn đánh giá được. Không nâng model thành đã fit external data. Kết luận hợp lệ trong panel và luật sinh đã ghi. |
| Significance | **2/5** | §§4.3, 5, Bảng 5–6 hỗ trợ quyết định giảm một rủi ro diễn giải cụ thể: không tiến hành phép so sánh trên endpoint không thể tạo. Reviewer có thể hỏi một nhóm đã có schema và preflight chuẩn sẽ làm khác điều gì, và liệu kiểm điểm dừng chỉ ghi lại một quyết định hiển nhiên. | C4 làm rõ giá trị sau bước eligibility: tách rút alarm khỏi sửa lỗi và tách high pass-rate khỏi calibrated decision. Đây là điểm giải thích. Không có quan sát giảm chi phí, thay đổi quyết định của nhóm khác hoặc tác động triển khai. |
| Novelty | **2/5** | §2/Bảng 1 phân biệt đóng góp cố định reference/output rồi kiểm admission với việc xây lại reference basis của [11] và sửa assertion [7–9,19]. Chuỗi điều kiện có ví dụ thật ở mức compatibility. RQ1 withdrawal-only là hệ quả implementation. Parity 144/144 với same resolver làm yếu mọi đóng góp kiến trúc. Các tiên lệ về reference construction, abstention và đánh đổi false alarm đã có. | C4 định vị case cụ thể, có thể giữ đóng góp meta-science hẹp. Không có nguồn chứng minh ưu tiên hoặc đóng góp thuật toán. Không có counterfactual phân biệt checklist với strong schema/protocol review. |
| Verifiability and Transparency | **2/5** | §§3.3, 6–7 minh bạch về AI, lỗi môi trường ban đầu, scope và không có link. Bài có denominators, nhưng reviewer không đủ dữ liệu để tái lập luật sinh hoặc tự kiểm những phần không bị cản bởi quyền. | C2/C3 tăng khả năng kiểm từ Methods, P0.1 tăng minh bạch về thực trạng, access nếu được cấp tăng khả năng kiểm tra chứ không tăng evidence về hiệu quả. Không trừ chỉ vì giữ raw/private evidence hợp lý. |
| Presentation | **4/5** | 8 trang, bố cục ổn, bảng đọc được, abstract và kết luận hẹp, threats cụ thể. Cụm “checksum-only”, “all-fault”, phần run history dài và nhiều tỷ số ở Bảng 4 cản trở đọc nhanh. | C1/C4/C6/C7 là sửa văn bản hoặc caption. Không đổi RQ, số, protocol hay kết quả đóng băng. |

### Các phản đối quyết định

1. **“Đây chỉ là schema validation.”** Sửa được cách trình bày so sánh với standard practice: một schema đúng không tự cho biết H và K trong tập alarm bị rút, cũng không biến high pass-rate thành kiểm định đạt size. Chưa có cách từ dữ liệu hiện có chứng minh checklist làm tốt hơn một nhóm đã làm cả ba lớp kiểm tra. Hành động dừng vẫn là kết luận hữu dụng tại chỗ.
2. **“Phần RQ1 chỉ chạy code để chứng minh quyết định cài trong code.”** Withdrawal-only là thuộc tính code-bound với cùng frame, active source và non-substitution. Phản ví dụ tr. 4 §4.1 về substitute B hoặc gate áp sai thứ tự cho thấy điều kiện không hiển nhiên với mọi comparator. Controls là branch conformance. Flat parity xác lập không cần thêm sức biểu đạt để giải thích tested states/grades, không biến đồng nhất thí nghiệm về phần code chung thành đánh giá kiến trúc.
3. **“Mô phỏng thất bại do người viết chọn tham số.”** Các giá trị khả thi tài nguyên và endpoint được đóng trên giấy trước run. Hai pha kiểm fixed procedures ở full decision set. Các điểm có khả năng thất bại riêng khác nhau, không chỉ một joint null. Căn cứ cho realism và lý do chọn ngưỡng cụ thể vẫn hạn chế, vì vậy chỉ nói về ba thủ tục và grid. Thay đổi ngân sách hoặc thresholds sẽ là câu hỏi khác.
4. **“0/37 không có kết quả thực nghiệm.”** Có kết quả quan sát kỹ thuật về matching slot/precision trên panel đã khóa. Không có cặp real outputs hoặc adjudicated truth để ước lượng efficacy. Special-purpose filtering và thiết kế endpoints làm yếu khả năng tổng quát. Cỡ 37 hay 18 không có ý nghĩa như sampling prevalence. §5 cần tránh đánh tráo hai loại claim.

## E. Đối chiếu với bằng chứng hiện có

Các đường dẫn đầu mục dưới đây tương đối từ `research/evidence_contract/`. Kiểm hồ sơ sau khi đã chốt ghi chú PDF-only. Các con số diagnostic bên dưới đọc từ kết quả đã lưu, không chạy lại simulator hoặc test.

| Hồ sơ đã xem | Điều xác định được và phần nên đưa vào bài |
| --- | --- |
| `paper/B_MANUSCRIPT_SCIENTIFIC_FINALIZATION_20261204.md`, `paper/EASE_2027_SCIENTIFIC_GAP_CLOSURE_20261205_VI.md`, `paper/SCIENTIFIC_FINALIZATION_HANDOFF_20261204_VI.md` | Các RQ và bốn bảng định lượng đã được giữ qua tích hợp. Gap closure đã đưa thresholds/Wilson vào bản, nên lỗi là thiếu mô hình và rationale, không phải thiếu toàn bộ lựa chọn. Handoff gọi 37/0 là so hai predicate, xác nhận cần sửa câu checksum-only tr. 5. Nêu sớm một quyết định thứ bậc thay vì mô tả ba bằng chứng là xác nhận lặp. |
| `paper/g10_final_20261205/REVIEW.md`, `paper/g10_final_20261205/build.json` | Review source, SHA, 22 citation, metadata, 14 cảnh báo bibliographic phụ và preflight. Khớp bản đã đọc. Receipt đã phân biệt 153 pass và một lỗi trust overlay, 224 targeted tests ở tracked configuration, 9 và 194 là checks saved results. Giữ lịch sử khi rút gọn. |
| `paper/g10_v4_20261203/MATH.md` | Các đếm nhận dạng đúng khi shared truth, đủ paired frame, N/F dương và constraints đã nêu. 12.596 count configurations / 74.612 feasible allocations là kiểm phép đếm hữu hạn, 94% và 98,12% là hai conditioning trên một mixture. N/F = 0 là NA. Đây đã được mô tả đủ để lập luận, ưu tiên hiệu chỉnh thuật ngữ hơn kiểm lại. |
| `paper/g10_v4_20261203/PROVENANCE.md` | Có chi tiết AI trợ giúp tests, statistical recount, reference screening, artifact QA, không tự quy ai viết frozen reader từ Git. Owner chấp thuận bản disclosure làm việc. Mức kiểm human cuối và per-run model histories còn UNKNOWN. G05.6 nằm ngoài kết quả bản này. |
| `paper/G04_NEAREST_METHODS_AUDIT_20261202_VI.md`, `paper/G05_7_RESEARCH_CONTRIBUTION_DECISION_20261203_VI.md`, `paper/g05_6_20261203/TECHNICAL_VERIFICATION_20261204.md` | Broncano et al. đã kiểm consistency/check digits và phân biệt số tài liệu/DNI, Lim–Connie làm authentication endpoint. Công việc QA/abstention đã tách answerability. G05.7 xem CORD/DocVQA ở mức spec chứ không chứng minh utility. G05.6 interval baseline và staged strategy đồng nhất trong grid, cả hai mất 336/1.224 determinate stress queries khi reference biết correlation riêng. Giữ nó ngoài manuscript. Thêm grid lớn không trả lời objection novelty. |
| `execution/master_01/p5b_calibration_20261121/design.json`, `calibration.json`, `held_out.json`, `receipt.json` cùng thư mục | Pha calibration n=800, held-out n=1.600, 23 kịch bản chạy mỗi pha. Một luật joint bất khả thi bị reject trước sampling, không có adaptive extension. Ba phương pháp cùng cohort, `616014a` ghi thiết kế trước output theo receipt. Xem bảng giải trình dưới đây và C2. |
| `human_gate/receipts/g04_5_20261128/compatibility.json`, `G04_5_C2_37_COMPATIBILITY_AUDIT_VI.md` | 37/18, 11 slot, 26 precision, 0 structurally compatible, 0 real D4 evaluations, 0 assessor results opened. Mỗi candidate nối annotation qua physical ID và SHA-256 pre-image, native source/field/precision. TD3 profile gốc kiểm cú pháp, ngày và check digits của policy. Agreement với declared reference tại runtime §3.1 là yêu cầu riêng. Audit ghi 25/26 projection match, polygon pixels 37/37, full crop bytes 32/37. Không đổi declared target bằng projection. |
| `B_PROTOCOL_V3_20261121.md`, `oracle_reliability/p5b_simulation.py`, `oracle_reliability/protocol_v4_candidate.py` | Protocol ghi nguồn của ngưỡng và trần thiết kế, FAR strictly greater than .05. Chỉ đọc generator và inference để xác định cell law, seed, template group và guard. Không đào lại bộ regression. |
| `replication/g09_20261129/G09_REPORT_20261129_VI.md`, `PRIVACY_AND_RELEASE_SCAN.md` cùng thư mục, `C2_37_D10_REASSESSMENT_20261129.md`, tổng hợp trong `MASTER_EXECUTION_STATUS.md` | G09 chỉ nội bộ, 62 payloads + manifest, clean-run receipt có trước, không có pixel-audit/frozen-oracle/Monte Carlo rerun. Notice bắt buộc chưa có cách xử lý anonymous release đã duyệt. Nguồn composite mock có license được ghi và tám ca giữ ngoài. Historical portrait rights chain chưa xác minh toàn bộ. Chủ dự án giới hạn sử dụng và chia sẻ theo phạm vi D10, không mở dữ liệu chi tiết của panel. |

### P5B · điều gì thực sự dẫn đến INFEASIBLE

- **Đầu vào mặc định.** `mixed_200` gồm 200 physical ID × 4 ca. Prevalence .20, truth availability .90 với multiplier 1 trong reference, within-ID copy probability .20, template size 1/copy 0. Checked binary coverage .88, latent sensitivity .94, tuyệt đối FAR reduction .10, reverse 0, shared invalid .01, lost-fault transition .015. Ở stress menu, `template` gồm nhóm 5 ID/copy .35, `dependent` dùng .65, `missing_mcar` dùng .52 và `missing_mnar` nhân .30 với fault cells không được checked phát hiện. `rare` .02 và có guard stopping. Không gán các giả định này cho panel 37.
- **Cách tạo và kiểm mô hình.** Dùng joint categorical law của latent fault, checked/asserted states và truth availability. Từ chối joint probabilities không khả thi. Copy uniform đầu tiên trong cụm ID hoặc trong template theo thiết kế, dùng draw độc lập khác ở các cụm không chia sẻ. Windows AMD64, Python 3.11.4, NumPy 2.4.6, SciPy 1.17.1 trong receipt. Seed cohort là cặp base stage `11032617` hoặc `98073163` và 4 byte đầu SHA-256 UTF-8 của scenario label, big endian, dùng NumPy `default_rng`. Seed của bootstrap là khái niệm riêng, dùng thiết kế v3 10.000 lượt với seed 20261121. Kiểm tra xác suất, nhánh/guard, đối chiếu aggregate và same-seed là verification. Held-out kiểm operating characteristics của cùng model dưới nguồn random khác, không xác nhận realism của model.
- **Quy tắc quyết định.** Cận một phía cho coverage ≥ .80, labeled-fault sensitivity ≥ .80 và FAR reduction > .05 (5 điểm phần trăm). Yêu cầu đồng thời. Kết luận mỗi pha xét joint power ở `mixed_200`, joint + marginal tương ứng ở từng isolated null, joint và ba marginal ở `null_joint`, và từng marginal 95%-bound coverage có điều kiện issued tại `mixed_200`. Điểm rare/template là diagnostic. Null sensitivity/coverage .7999, FAR .05. Wilson 95% pointwise cho Monte Carlo gate, không phải bảo đảm trên toàn grid. Điều kiện probability, denominator, ≥30 contributing independent units mỗi lớp, constant/undefined bootstrap, constant score hoặc weak denominator giải thích khi nào không phát hành bộ cận. Non-issuance tính như không pass khi tính joint size/power và loại khỏi denominator conditional coverage. Không có issuance thì coverage NA.
- **Ngưỡng và tài nguyên.** .80/.80/>.05 là ngưỡng thiết kế trên giấy do dự án chọn, các mục tiêu power .80, size .05, coverage .95 được ghi trước. Chưa tìm thấy validation từ chi phí, deployment outcomes hay calibration thực địa để xem chúng là chuẩn chung. 200×4 giới hạn cỡ nghiên cứu, 1.600 lượt đọc, 120 giờ, 7 ngày, 50 GiB là trần lập kế hoạch. P5B chỉ mô phỏng cap/cases, không đo khả năng đáp ứng giờ công, runtime hoặc storage khi triển khai. Tính khả thi vận hành giữ `INSUFFICIENT_EVIDENCE`.
- **Diễn giải kết quả.** `calibration` mixed_200 joint 778/800, 775/800, 0/800. Sensitivity coverage 694/799, 684/799, 800/800. `held_out` mixed_200 joint 1553/1600, 1544/1600, 0/1600. Coverage sensitivity 1381/1599, 1366/1599, 1600/1600. Isolated sensitivity null held-out joint 147/1600, 148/1600, 0/1600. Joint null 0/1600 cả ba. Rare 0/1600 issued cả ba. Template là stress về dependence: v3 resample ID, trong khi hai phương pháp còn lại gom ở template đã khai. Issued 1582, 370, 374, nên confusion giữa estimated joint pass và conditional rates có thể lớn. Nguồn trong cả hai stage verdict ghi cả ba `INFEASIBLE` tại tiêu chí đã khóa. Sizing không suy minimum calibrated sample từ grid. Không có bằng chứng để đổi quy tắc bootstrap suy biến hoặc gọi thiết kế khả thi thống kê.

## F. Đối chiếu ấn phẩm Research Track 2024–2026

Chọn một paper mỗi năm theo tiêu chí câu hỏi phương pháp gần với việc chấm đánh giá, testing hoặc AI. Trạng thái accepted xác nhận từ danh sách track tương ứng. Đã đọc abstract và các phần full-text liên quan trên bản tác giả, không đối chiếu bản typeset cuối của publisher hay thực thi artifact. Không đưa dữ liệu của các paper này vào project.

| Bài và mức đọc | Đóng góp, động lực và thiết kế | Bằng chứng, định vị, threats và hàm ý cho Paper B |
| --- | --- | --- |
| 2024 · *A Catalog of Transformations to Remove Test Smells From Natural Language Tests* · full-text §§1, 3–8 | Đặt vấn đề test smell ở manual tests, phát triển bảy transformations và tool NLP. Khảo sát 15 người làm testing, thử trên Ubuntu và kiểm tay mẫu 264 occurrences. | Tách usefulness của catalog khỏi precision/recall của tool, F-measure 83,70%. §7 xác định rõ bài trước đã nhận biết smells, khoảng trống là transformations/removal. §§4.4,6.4 giới hạn do tuyển người, một hệ thống và kiểm tay chủ quan. §8 thảo luận ứng dụng. Đây là minh họa claim cụ thể gắn phương pháp, không tạo nghĩa vụ khảo sát cho Paper B. [Research Track 2024](https://conf.researchr.org/track/ease-2024/ease-2024-papers) · [Bản tác giả](https://arxiv.org/html/2404.16992) |
| 2025 · *Tracking the Moving Target: A Framework for Continuous Evaluation of LLM Test Generation in Industry* · full-text §§1, 3–10 | Khi sản phẩm và model thay đổi nhanh, point-in-time benchmark khó dùng cho quyết định adoption. Nối metric white-box/black-box/code quality, expert test suites và đo theo nhiều giai đoạn tại một công ty. | §6 Bảng 5 cho thấy endpoint/metric nào đổi, §7 liên kết sử dụng nội bộ. §§8–9 phân biệt academic benchmarks với case industry, nêu prompt và thời gian là confound, đơn vị tổ chức duy nhất và độ chủ quan. Bài B có quyết định dừng tốt tương tự về cấu trúc trình bày, song không có quan sát adoption hay utility rộng. [Research Track 2025](https://conf.researchr.org/track/ease-2025/ease-2025-research-papers) · [Bản tác giả](https://arxiv.org/html/2504.18985) |
| 2026 · *Evaluating Software Defect Prediction Models via the Area Under the ROC Curve Can Be Misleading* · full-text PDF §§2–8 | Mô tả khi AUC hay ROC dominance che hiệu suất ở threshold đang dùng, bằng phản ví dụ và audit hai tập nguồn, 65+11 dataset, logistic regression và random forest. | §6 ghi 9.128 fitted models, phân tích điều kiện AUC cao nhưng kết luận TPR/FPR đổi. §8 đặt cạnh những cách đọc ROC trước đây, §6.2 giới hạn mô hình/dataset và construct xác suất, §7 cho quyết định threshold-aware. Gần nhất về định vị negative result. Bài B có phản ví dụ hữu hạn và một panel, chưa định lượng lỗi diễn giải qua nhiều study designs thật. Không đòi quy mô tương tự. [Research Track 2026](https://conf.researchr.org/track/ease-2026/ease-2026-research-papers) · [Bản tác giả](https://arxiv.org/pdf/2604.20742) |

Bài học là mức cụ thể của **quyết định thay đổi**, chuẩn so sánh và phạm vi bằng chứng, không phải cỡ mẫu thực nghiệm tối thiểu. Ba case được chọn có thiên lệch lựa chọn và không dùng để suy tỷ lệ hay xác suất chấp nhận.

## G. Simulated peer review

**Tóm tắt.** Bài kiểm ba điều kiện trước khi quy hiệu ứng cho một test-oracle guard trong nghiên cứu trích xuất tài liệu: hành vi khi giữ reference/output cố định, khả năng suy luận khi verdict bị rút và truth thiếu, khả năng cung cấp đầu vào tương thích của panel thực đã chọn. Các controls kiểm phần mềm và P5B kiểm operating characteristics có điều kiện. Audit panel cho thấy một điểm dừng về eligibility. Không có quan sát efficacy ở reader trên panel này.

**Điểm mạnh.** Tách chính xác denominators, có ví dụ hữu hạn minh họa mất nhận dạng, và tránh diễn giải pass-rate cao thành hiệu chuẩn đạt. Tóm tắt 37/37 literal, 0/37 native compatibility, 11 slot / 26 precision đủ cụ thể để audit. Giữ kết quả parity và failure có ý nghĩa.

**Major concerns.** Tính khác biệt với schema/reference/protocol review chuẩn chưa đủ. Việc mô tả P5B chưa đủ để reviewer xét luật sinh, các kịch bản quyết định và giả định cụm. Câu checksum-only ở tr. 5 làm mờ nghĩa kết quả RQ3. Thiếu đường kiểm độc lập của phần có thể chia sẻ và thiếu provenance tối thiểu trong Methods đối với phần cá biệt.

**Minor concerns.** Thuật ngữ “all-fault” và Bảng 4–5 cần denominator/audience rõ hơn. §7 lặp chi tiết test đã có ở threats. Nên dành chỗ cho hướng tái lập và nguồn của output. 14 cảnh báo BibTeX là phụ theo receipt, không có citation unresolved. Giữ giới hạn full-text của [10] khi định vị novelty.

**Câu hỏi gửi tác giả trong giả lập.**

1. Sau khi một preflight thông thường đã loại panel ở bước native schema, nội dung nào vẫn thay đổi cách một nghiên cứu khác đo hoặc diễn giải effect? Chỉ ra một quyết định và một locator.
2. Những world nào thỏa luật chuyển D4 dùng cho P5B, world nào chỉ là stress? Vì sao .20/.90/.20 là lựa chọn minh họa thích hợp, và ba endpoint thresholds là design choices hay đã có validation?
3. Reviewer có thể kiểm bảng nào từ aggregate, fixture hoặc mã nhận được trong review? Phần nào cần quyền ngoài scope? Không cần đưa raw evidence.
4. Có trường hợp hợp lý nào một người dùng số literal pass hoặc số alarm withdrawal làm bằng chứng chất lượng mà phương pháp có sẵn chưa phân biệt được? Nêu có căn cứ, hoặc giữ phạm vi một case diagnostic.
5. Những hoạt động AI nào trực tiếp ảnh hưởng đến từng kết quả chính, và xác nhận cuối của tác giả bao gồm những điều gì?

**Quyết định.** **Weak Reject**. Độ tin cậy **4/5** về đánh giá bản đọc, có giới hạn bởi việc chưa có artifact reviewer-facing và không thể xác minh documentation bên ngoài scope. Soundness 3, Significance 2, Novelty 2, Verifiability/Transparency 2, Presentation 4. Không hạ điểm vì kết quả âm hoặc thiếu superiority. Để có cơ sở cân nhắc Borderline, cần sửa căn cứ hai predicate, thêm spec/dấu vết P5B và làm rõ một phương pháp tránh sai diễn giải có giá trị ngoài thao tác kiểm schema đơn lẻ. Văn bản tốt hơn có thể nâng đánh giá soundness và transparency. Nó không tự tạo chứng cứ về practical utility hoặc novelty. Những giới hạn khoa học không thể giải quyết trong nhiệm vụ nằm ở U1–U3.

## H. Phương án sửa tối thiểu, chưa áp dụng

Các đoạn tiếng Anh là đề xuất để tác giả xem xét. Chỉ dùng phiên bản có thể đối chiếu với bằng chứng hiện có và giữ nguyên số, RQ, protocol, comparator, dữ liệu.

| Mức | Việc tối thiểu | Tiêu chí dừng |
| --- | --- | --- |
| **P0.1** | Tr. 7 §7/§8. Đưa **Data Availability** sau Conclusion. Tách nghĩa vụ rights/ẩn danh và mức tái lập của từng stratum. Giữ trạng thái gói đúng thực tế. | Statement giải thích được hạn chế. Chỉ dùng link nếu exact-version đã duyệt và kiểm anonymity thật. Không gỡ copyright notice. |
| **P0.2** | Tr. 3 §3.3. Gắn từng AI use ảnh hưởng kết luận với hiện vật và kiểm tra đã làm, giữ phần chưa xác minh. Tác giả chịu trách nhiệm bản nộp và tình trạng prior/parallel publication. | Author review thông thường với bản PDF cuối và xác nhận metadata/disclosure đúng. Không thêm phiếu hoặc ký một gate nghiên cứu. |
| **P1 · C1** | Tr. 5 §5. Thay câu “A checksum-only criterion would admit all 37…” bằng so sánh hai predicate lưu. | Không dùng checksum-only như đối chứng chạy thật, không khẳng định 37 false accepts. |
| **P1 · C2** | Tr. 4–6 §4.2/Bảng 4. Bổ sung spec P5B gồm joint cells, reference, nulls, diagnostics, seed, runtime, guards, chọn/ngừng và rationale. | Reviewer truy được từ phần Methods tới stored config/outputs ở mức được phép. Giữ 23/24, 55.200, không chạy lại. |
| **P1 · C3** | Tr. 2 §3.2, tr. 5 §4.3, tr. 7 Data Availability. Mô tả cohort flow, provenance, mapping audit và việc không dùng đánh giá người. | Hình dung được pipeline chọn 37, ranh giới về quyền và vì sao endpoint không thể tạo. Không đọc phiếu/ảnh để sửa. |
| **P1 · C4** | Tr. 1 §1, tr. 5–6 §5 và tr. 7 §8. Xác định từng quyết định RQ1–RQ3, comparator role và đóng góp hẹp với prior art. | Một câu nêu phần quyết định ngoài schema và một câu nêu giới hạn evidence. Giữ title và RQ. Nếu độc giả vẫn không thấy giá trị tăng thêm, giữ HOLD. |
| **P2 · C5** | Tr. 6 §6, tr. 7 §7. Gọn lịch sử kỹ thuật, giữ initial failure, điều kiện trust, test và check phân biệt. | Không biến receipt thành external peer review hoặc full regression trên production. |
| **P2 · C6** | Tr. 2–3 §3.2 và tr. 6 Bảng 4–5. Sửa labels/captions về truth, không phát hành, sample unit và category overlap. | Người đọc tự suy được denominators, không sửa tên chính thức trong bản interface. |
| **P2 · C7** | Tr. 6–8 §6 và References. Ưu tiên sửa metadata xác minh được, giữ [10] access scope. | 22 refs vẫn resolve, không đoán thông tin publisher/page. Giữ bố cục hiện có. |
| **UNRESOLVABLE_WITHIN_SCOPE** | U1 utility/novelty so với quy trình chuẩn, U2 natural endpoint effect và independent architecture advantage, U3 mức sát thực dữ liệu và mức power khác grid. | Sửa claim về đúng bằng chứng. Không kéo nghiên cứu sang yêu cầu mới. |
| **ALREADY_COMPLETE** | Technical finalization/claim verification, anonymous author-review build, G05.6 technical audit, provenance audit theo phạm vi. Finite-frame verification và archival P5B. | Dùng receipts và bản đúng hash. |
| **NOT_REQUIRED** | Thu dữ liệu/benchmark, inference/training, nhãn, chữ ký hoặc phân xử mới. Sản xuất reference để đưa 37 ca “qua gate”. Biểu đồ cho đủ form. Chuyển track, tự nộp hoặc tự công bố. | Giữ `GO_PREPARATORY_ONLY`, `NO_GO_SUPERIORITY`, P5B `INFEASIBLE`, frozen D4 và `RESEARCH_SUBMISSION_HOLD`. |

### Câu sửa đề xuất

**P0.1 · Data Availability sau Conclusion.** Giữ nội dung về các thao tác hỗ trợ của gói ở đoạn cạnh bên, để lý do không công bố gói khỏi hòa lẫn với quyền ảnh/phiếu.

> The evidence comprises authored controls, archived synthetic operating-characteristic summaries, and aggregate counts from a technical compatibility audit. Source images, derived crops, individual records and candidate-level evidence are withheld under the study's rights and privacy restrictions. An internal reproduction package supports saved-output recounts and selected synthetic tests. Its distribution remains pending a version-specific rights and anonymity decision, including preservation of required notices. The package is currently unavailable to reviewers. Its documented scope excludes rerunning the frozen evaluator or the simulation generator and reproducing the private pixel audit.

Nếu trạng thái access thay đổi dưới quyết định riêng, thay hai câu về availability bằng link ẩn danh đã kiểm thực tế, version và phạm vi truy cập. Quyền phát hành aggregate và mã có giới hạn không tự động cấp quyền phân phối exact-version ZIP. Dùng source notes Điều 3–4 của [CC BY-SA 2.5](https://creativecommons.org/licenses/by-sa/2.5/legalcode) và G09 scan hiện có khi quyết định release. Việc đọc báo cáo phản biện này không phát sinh phê duyệt.

**P0.2 · chi tiết AI sau câu đầu §3.3.**

> AI assistance in the reported analyses included reviewing the authored-control fixtures, checking the finite-frame calculations by enumeration, recounting the archived comparator and simulation summaries, and checking the references and anonymous build. These checks address software behavior, saved counts, or manuscript consistency. The preparation of this manuscript did not regenerate the archived simulations. Historical model snapshots and the extent of per-artifact human validation could not be reconstructed from the available records.

Giữ tên ChatGPT/Codex và vai trò đã có trong câu đầu. Thêm nhiệm vụ ở cấp hiện vật nếu tác giả xác minh từ receipts, không quy tool cụ thể cho frozen implementation khi chỉ biết từ Git hoặc người quản lý. Giữ phần human responsibility theo ACM ở quyết định nộp bản cuối, không viết rằng đã independently human-validated. Đối với P0.1–P0.2, kiểm manuscript cuối, quyền và track trước nộp theo CFP đang có hiệu lực.

**C1 · chính xác hai predicate.** Thay câu checksum-only và phần giải thích kế tiếp tại tr. 5 §5.

> In the saved audit, 37 of 37 candidates passed the recorded TD3 literal predicate and 0 of 37 met the locked native-field and precision requirements. These are counts for two archived predicates. The TD3 check covers the syntax, date and check-digit rules enforced by the frozen profile.

Full predicate bao gồm check-digit. Logic “pass full implies pass required component” không tạo dữ liệu về một executable screening baseline. Không trộn “native TD3 validation” ở §4.3 với “agrees with an active declared value” ở §3.1.

**C2 · P5B trong Methods và caption.** Chuyển ngay phần rule ở tr. 4–5 lên protocol mô phỏng và giữ Bảng 4 trong Results. Bổ sung các đoạn từ design và receipt.

> We generated paired cohort counts from categorical cells indexed by latent fault, the two oracle states and truth availability. Cases within an ID shared the first uniform draw with the specified copy probability. Template stress scenarios could also copy a draw across IDs within a template. The reference alternative used 200 IDs with four cases per ID, fault prevalence 0.20, truth availability 0.90, within-ID copy probability 0.20 and no template copying. Its checked binary coverage was 0.88, latent sensitivity 0.94, and absolute FAR reduction 0.10. The mixed scenarios used no checked-only alarms. Dependence, rare faults and informative truth missingness were varied separately. The cell probabilities and resource thresholds were specified design inputs, without fitting to the historical panel.

> Each scenario used NumPy default_rng with the stage seed (11032617 or 98073163) and the first four bytes of the SHA-256 digest of the UTF-8 scenario name interpreted as a big-endian integer. The archived environment was Windows AMD64 with Python 3.11.4, NumPy 2.4.6 and SciPy 1.17.1. The fixed design ran 800 calibration cohorts and 1,600 held-out cohorts at each of 23 feasible points, shared across procedures. The remaining planned probability law was rejected before sampling. Verification checked the probability and comparator constraints and the saved summaries. The separately seeded stage checks behavior under the same assumed model.

> The three design criteria were lower bounds of at least 0.80 for coverage and labeled-fault sensitivity and strictly greater than 0.05 for absolute FAR reduction. These thresholds and the 200-ID cap were planning choices. The selection used power at the reference alternative, joint and corresponding marginal size at each isolated null, joint and marginal size at the joint null, and conditional marginal coverage at the reference alternative. The grid and stopping rule were fixed before execution. Cohorts issuing no bounds contributed no decision passes and were excluded from conditional coverage. The upper limits on reads, labour, elapsed time and storage were planning constraints whose operational feasibility was unmeasured.

Giữ Wilson pointwise và tiêu chí phân ba trạng thái hiện có. Ở bản có chỗ, thêm bảng nhỏ gồm default và delta của isolated/joint null (coverage/sensitivity .7999, FAR .05) và diagnostics trong E. Nếu sử dụng template stress trong nội dung chính, nêu v3 dùng ID, hai phương pháp khác dùng nhóm template đã khai, và guard tối thiểu 30 đơn vị đóng góp vào từng lớp truth. Mô tả riêng threshold thực của comparator với input stress. Không đổi rules khi gặp sparse hoặc constant cases.

**C3 · provenance và tuyển 37 ca.** Chèn tr. 5 §4.3, trước kết quả.

> The technical audit used the fixed rights-screened subset of 37 of 45 historical candidates from MIDV-2020 mock documents. Eight candidates were excluded on source-rights grounds independently of any oracle outcome. In the November 2026 audit, each retained candidate was linked to its source record by physical document ID and pre-intervention image hash. The audit compared provider annotation, native field, slot and precision with the frozen comparator. Historical assessor responses, agreement measurements and adjudications were outside this analysis. We report panel-level aggregates and cite the source dataset under its recorded licence. The study does not document all upstream permissions for embedded material.

Nếu bổ sung mô tả pixel, giữ Polygon RGB after coordinate alignment khác byte identity của toàn crop và khác semantic/readability. Ghi rõ không có review-derived fault labels. Không biến access authorization thành ethics-board statement.

**C4 · đặt đóng góp và quyết định dừng.** Tr. 1 §1 hoặc tr. 5 §5.

> The compatibility audit answers whether the selected panel can supply the locked endpoint. For a compatible frame, the withdrawal analysis answers the separate question of what can be inferred about errors when binary decisions disappear. Our third check asks whether the fixed statistical design can support a joint decision even when the specified effect exists. The contribution is a worked diagnosis of these prerequisites for one attempted study.

Ở tr. 7 §8 thay “should not be interpreted as designed”.

> Under the locked field and precision, this panel cannot instantiate the planned matched efficacy comparison. The archived results support a scoped preflight for this design. They leave the checklist's incremental practical value over established evaluation practices unmeasured.

Giữ các đối sánh source/label [11], assertion [7–9,19] và QA/abstention ở §2. Một baseline mạnh được kỳ vọng đã thực hiện schema và preflight thích hợp vẫn là phản biện hợp lệ. Không đổi abstract về bounded scope.

**C5 · rút gọn tr. 7 §7.**

> A tracked-configuration follow-up completed 144 pointwise comparisons and 224 targeted tests after one configuration-sensitive failure in the initial local-overlay run (153 passes). Separate saved-output checks covered nine comparator and 194 calibration items.

Giữ số chính xác và archived status. Không gọi các số 9/194 là runs mới của comparator hay P5B.

**C6 · Bảng 4–5 và definition.** Trong Methods dùng “sensitivity among faults with available truth, including nonbinary verdicts in the denominator”. Bảng 4 thêm:

> Joint pass and false pass are counted over all 1,600 cohorts. Sensitivity coverage is counted among cohorts issuing all three bounds. In the rare-fault scenario, none of the procedures issued bounds, so conditional coverage is undefined.

Bảng 5 thêm:

> Candidate counts are disjoint across the classification rows. The same physical document may contribute to more than one category, so the category-level document counts need not sum to 18.

**C7 · references.** Giữ statement trung thực ngay đoạn hạn chế literature ở tr. 6–7 §6:

> The literature comparison is targeted. The publisher full text for [10] was unavailable in the source audit, so we restrict our comparison to the documented endpoint and avoid claims about exhaustive coverage.

Chỉ chỉnh metadata BibTeX từ nguồn có căn cứ. Trang 8 references-only và cảnh báo khoảng trắng nhẹ không phải lỗi cản nộp.

### Giới hạn khoa học và quy tắc kết thúc

- **U1.** Không xác định được incremental novelty, transfer hoặc value/cost của checklist ngoài ca này. Case chứng minh kết luận nào cần giữ lại, chưa cho biết công cụ hay quy trình khác sẽ có hành vi tốt hơn.
- **U2.** Không có denominator real paired-output và independent fault truth cho efficacy. Flat parity đánh giá state/grade với resolver chung. Không có thêm phê duyệt reference nào làm cho 0/37 structural compatibility đổi giá trị dưới comparator đã khóa.
- **U3.** P5B kiểm model đặt trước và grid hữu hạn. Các ngưỡng và resource cap có nguồn quản lý thiết kế, chưa có căn cứ tổn thất/utility thực địa. Không suy tỷ lệ lỗi thật, minimum calibrated size, thời gian thực tế hoặc bảo đảm khi giả định thay đổi.

Gom các sửa được chấp thuận vào **một lượt** trước bất kỳ quyết định nộp nào. Trình tự là P0.1–P0.2, C1–C4, rồi C5–C7 nếu còn cần. Quyết định Research Track chỉ đổi khi tác giả có lý do khoa học rõ cho added value và đã xử lý compliance của bản định nộp. Nếu không, kết thúc đợt phản biện ở HOLD. Phương án Short/Emerging có thể cân nhắc trong một quyết định riêng theo CFP của track đó. Audit này chỉ lưu và đồng bộ báo cáo đã rút gọn.

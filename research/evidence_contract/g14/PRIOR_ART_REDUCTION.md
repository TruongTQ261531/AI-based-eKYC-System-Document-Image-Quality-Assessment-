# G14 · Gate 0 · Kiểm định khác biệt phương pháp

Ngày 11/12/2026 · Snapshot 4cbb7bcba29f59f080d165fe9f32f4d19e45343d · Nhánh research/g14-paired-upgrade-qualification

**Kết luận Gate 0 · NO_GO_AS_SPECIFIED.** Thiết kế G14-A với cỡ mẫu cố định quy về lấy mẫu phân tầng trên phần dư của ước lượng sai phân kết hợp Learn then Test (LTT). Phần chọn nhãn thích ứng theo chênh lệch loss đã có đối chứng trực tiếp. Lộ trình chưa xác định một quy tắc phân bổ đồng thời theo nhiều ràng buộc có định lý và đối chứng đủ mạnh. Dừng ứng viên thuật toán hiện tại ở Gate 0. G13 là phương án nghiên cứu thực nghiệm dự phòng và vẫn ở **RESEARCH_SUBMISSION_HOLD**.

## 1 · Đại lượng cần chứng nhận

Đơn vị nhận nhãn là physical ID. Cả hai reader và mọi policy dùng chung một lần đọc bộ nhãn của ID. Gọi $A_m$ là quyết định nhận từ đầu ra, $Y_m$ là chỉ báo đúng toàn bộ trường đủ điều kiện, $H_m=A_m(1-Y_m)$ và $C_m=A_mY_m$. Trên từng ảnh, $D=H_1-H_0$, $N=H_1(1-H_0)$ và $R=H_0(1-H_1)$. Lấy trung bình trong ID rồi trên pool với trọng số khóa trước. ID không có trường đủ điều kiện nằm ngoài mẫu số được định trước.

Hai đẳng thức $D=N-R$ và $C_1-C_0=(A_1-A_0)-D$ đúng từng ảnh. Trong finite pool, chênh lệch admission $\Delta A$ và coverage đã biết. Với cùng mẫu số và trọng số, yêu cầu $\Delta C\ge-\delta_C$ chuyển thành $\Delta H\le\Delta A+\delta_C$. Gộp với yêu cầu $\Delta H\le\delta_H$ bằng lấy ngưỡng nhỏ hơn. NewH vẫn là ràng buộc riêng. Một lỗi mới và một lỗi được sửa trong hai ảnh cho $\Delta H=0$ và $\operatorname{NewH}=1/2$. Tối đa hóa số nhận đúng tuyệt đối giữa các policy vẫn cần ước lượng $C_1$ hoặc $H_1$ trên từng policy khi coverage thay đổi. Chọn một policy đạt ràng buộc và chứng minh policy tối ưu là hai mục tiêu thống kê khác nhau.

## 2 · Quy về đối chứng cùng thông tin

| Quan sát trước khi mở nhãn | D | N | R |
| --- | --- | --- | --- |
| Cả hai reject | 0 | 0 | 0 |
| Cả hai admit, hai đầu ra tương đương dưới cùng scorer và eligibility | 0 | 0 | 0 |
| Chỉ target admit | [0, 1] | [0, 1] | 0 |
| Chỉ incumbent admit | [−1, 0] | 0 | [0, 1] |
| Cả hai admit, chưa chứng minh tương đương | [−1, 1] | [0, 1] | [0, 1] |

Tương đương ở dòng hai nghĩa là cùng verdict với mọi GT hợp lệ trên cùng tập trường và quy tắc chuẩn hóa đã khóa. Hai dự đoán giống nhau có thể cùng sai. Khi cùng admit và cùng sai, $D=N=R=0$ dù $H_0=H_1=1$. Giá trị thiếu, abstain hoặc malformed xác định $Y_m=0$ nếu trường đó đủ điều kiện. Giữ số 0 đầu khi đối chiếu ID. Nếu eligibility chưa xác định hoặc khác giữa hai reader, dùng cận hợp lệ cho scope đó. Hai output giống nhau cho verdict khác nhau nếu chỉ một bên cần trường ngày. Cận theo từng ảnh cho cận hợp lệ theo ID, dù GT chung có thể làm miền khả dĩ của cả cặp hẹp hơn. [Scorer G13](../g13/score.py)

### Ước lượng sai phân theo thiết kế

Với một loss $X_i$ cho một policy và endpoint, chốt cận $l_i\le X_i\le u_i$ từ thông tin cả hai phương pháp đều có. Đặt $Z_i=X_i-l_i$. Biết chính xác $\sum_i l_i$ và $Z_i=0$ tại ID có $l_i=u_i$. Trong tầng $h$, rút SRS không hoàn lại cỡ $n_h$ cố định trên $M_h$ ID còn bất định. Với pool kích thước $P$ và mỗi tầng bất định có mẫu, ước lượng là

$$\widehat\mu_X=\frac{\sum_i l_i}{P}+\sum_h\frac{M_h}{P}\overline Z_{h,s}.$$

Mỗi trung bình mẫu không chệch cho trung bình residual trong tầng. Khi $0<n_h<M_h$, một cận Hoeffding một phía dùng $r_h\sqrt{\log(1/\eta_h)/(2n_h)}$, với $r_h=\max_i(u_i-l_i)$ trong tầng. Cộng cận theo trọng số $M_h/P$ và budget sai số đã chia qua các tầng. Census đóng góp chính xác. Tầng bất định chưa lấy mẫu dùng cận khả dĩ. Nhiều endpoint có thể dùng cùng một ID. Cỡ mẫu, xác suất và cận phải tương ứng với thiết kế chung thực sự, chẳng hạn phân tầng chung trên mã bất định. Một ID có residual chưa biết cần xác suất dương nếu áp dụng LURE/IPW trên tập residual đó.

Cấp cho đối chứng cùng cận, ID, nhãn dùng chung, candidate, chi phí, xác suất, lịch lấy mẫu và bộ cận. Với cùng offset và residual, hai cách cho cùng cận và quyết định trên mọi chuỗi nhãn khi dùng cùng phép cập nhật. Lợi ích so với SRS không tận dụng cấu trúc đo giá trị của thông tin support, vốn có sẵn cho đối chứng. Nếu mọi ID đều bất định với cận như nhau, bước tách zero không giảm được số ID cần đọc. [Cassel, Särndal và Wretman](https://academic.oup.com/biomet/article-abstract/63/3/615/270941) · [Denis và Haddou](https://journals.sagepub.com/doi/full/10.1177/0282423X261451320) · [Waudby-Smith và Ramdas, mục 1.1 và 3](https://proceedings.neurips.cc/paper/2020/file/e96c7de8f6390b1e6c71556e4e0a4959-Paper.pdf)

### Nhiều ràng buộc và nhiều policy

Viết các yêu cầu ngẫu nhiên dưới dạng $\mu_{kq}\le b_{kq}$. Có thể đổi dấu loss utility và đổi thang $D$ từ $[-1,1]$ sang $[0,1]$. Coverage được lọc chính xác trên pool. Một candidate không đạt khi ít nhất một ràng buộc vi phạm. Cho $p_{kq}$ hợp lệ theo thiết kế lấy mẫu, $p_k=\max_q p_{kq}$ là p-value cho hợp các null. Nếu null thành phần $q$ đúng, $\Pr(p_k\le a)\le\Pr(p_{kq}\le a)\le a$. Áp dụng FWER qua các candidate và lịch kiểm tra đã định. Giữ bước LTT/IUT/FWER khi dùng p-value theo thiết kế không hoàn lại. Với cỡ mẫu hoặc thời điểm dừng thích ứng, p-value cố định cần thay bằng thiết kế có bảo đảm thích hợp. ACCEPT nếu policy đương nhiệm đã được chứng nhận, RECALIBRATE nếu policy thay thế đã được chứng nhận theo quy tắc chọn khóa trước, còn lại HOLD. Bảo đảm là xác suất chứng nhận nhầm ít nhất một policy. Báo đồng thời các khoảng số cho mọi đại lượng là yêu cầu mạnh hơn. [LTT, Theorem 1 và mục 2.4](https://arxiv.org/html/2110.01052#S2.SS4) · [Pareto Testing, mục 5](https://arxiv.org/html/2210.07913#S5)

## 3 · Đối chiếu từng claim

| Claim | Đối chứng và điều kiện kiểm tra | Verdict |
| --- | --- | --- |
| Chứng nhận nhiều giới hạn risk, utility và workload rồi chọn candidate | LTT §2.4 dùng max p-value và FWER qua policy. Pareto Testing §5 tách dữ liệu để chọn frontier và thứ tự kiểm định. Chạy trên cùng vector loss, candidate set và chi phí. | SUBSUMED |
| Bỏ các nhãn có loss xác định và lấy mẫu residual | Generalized difference và phân tầng cộng chính xác phần biết rồi ước lượng phần còn lại. Với cùng bảng support, cùng draw và cùng công thức cận, hai cách có cùng certificate. | SUBSUMED |
| Chọn nhãn từ chênh lệch loss old/new | Sawade et al. §3, Theorem 1 và Algorithm 1 tối ưu proposal cho paired risk difference ở budget cố định, với kiểm định Wald tiệm cận. Hara et al. §3.2, Theorem 1 và phương trình (7)–(8) trực tiếp giảm variance của LURE cho chênh lệch loss trên pool. Kossen et al. §2.2–3.1 dùng LURE và acquisition qua surrogate. Các đối chứng nhận cùng paired loss, support và chi phí ID. | SUBSUMED cho lấy mẫu paired loss |
| Hỏi nhãn thích ứng, dừng có bảo đảm và dùng predictor biết một phần loss | Xu et al. §2.1–2.2, phương trình (14), (18) và Proposition 2–3 dùng xác suất hỏi nhãn dự đoán được và residual control-variate cho risk stream. Predictor khớp loss trên các ca đã biết. Muốn đặt xác suất zero ở đó cần tách phần biết hoặc chứng minh lại điều kiện của trọng số và e-process. Confidence sequence của Waudby-Smith và Ramdas cho rút uniform không hoàn lại, với điều kiện phải giữ trong từng stream được chứng minh. | SUBSUMED cho cơ chế stream. UNRESOLVED cho quy tắc joint finite-pool cụ thể |
| Cấp nhãn thích ứng trên finite pool | Imberg et al. §2–3 tối ưu xác suất rút theo các tham số cần ước lượng. Pilot rồi chốt cỡ mẫu trên pool còn lại có thể phân tích bằng điều kiện hóa theo pilot nếu rút ngẫu nhiên theo thiết kế đã chọn. G14 chưa đặc tả allocation có chứng minh sẽ cấp ít nhãn hơn đối chứng cùng thông tin và bảo đảm. | SUBSUMED cho ước lượng chung. UNRESOLVED cho chi phí chứng nhận joint |
| CRC thay trực tiếp toàn bộ certificate | CRC Theorem 1 kiểm soát expected test loss với loss đơn điệu và dữ liệu exchangeable. Có thể áp dụng cho harmful prevalence riêng của target dưới điều kiện phù hợp. Khi cùng đổi cutoff của cả hai reader, $D$ có thể là $(0,1,0)$ nếu cả hai đều sai và chỉ target admit ở giữa. CRC 2026 mở rộng sang loss không đơn điệu dưới stability và vẫn xét expected test loss. | SUBSUMED cho hiệu chỉnh một risk đơn điệu. UNRESOLVED cho certificate đồng thời trên finite pool |
| Đo lỗi mới khi nâng cấp và tác động downstream | Srivastava et al. §3.2 và §7 đã đo lỗi mới và downstream OCR. Träuble et al. §2 tối ưu rerun và thay dự đoán dưới ngân sách inference. G13 có bằng chứng thực nghiệm riêng ở tầng gate. | SUBSUMED như claim phương pháp |

Nguồn lựa chọn nhãn. [Sawade, Landwehr và Scheffer](https://proceedings.neurips.cc/paper/2012/file/92fb0c6d1758261f10d052e6e2c1123c-Paper.pdf) · [Hara et al.](https://link.springer.com/article/10.1007/s10994-024-06603-1) · [Kossen et al.](https://proceedings.mlr.press/v139/kossen21a/kossen21a.pdf) · [Phụ lục Active Testing](https://proceedings.mlr.press/v139/kossen21a/kossen21a-supp.pdf) · [Imberg et al.](https://research.chalmers.se/publication/545792/file/545792_Fulltext.pdf) · [Xu et al.](https://arxiv.org/html/2406.10490) · [Mã cập nhật martingale của Xu et al.](https://github.com/neilzxu/active-rcps/blob/flat_release/IwUpperMartingale.py)

Nguồn kiểm soát risk và tương thích. [CRC, Theorem 1](https://arxiv.org/pdf/2208.02814) · [CRC với loss không đơn điệu](https://arxiv.org/pdf/2602.20151) · [Srivastava et al.](https://arxiv.org/html/2008.04572#S7) · [Träuble et al.](https://proceedings.neurips.cc/paper/2021/file/012d9fe15b2493f21902cd55603382ec-Paper.pdf)

Đã lần theo các nguồn liên quan từ Hara tới Sawade và Kossen, từ Xu tới prediction-powered inference và finite-population betting, và từ LTT tới Pareto Testing. Văn liệu partial verification giải thích bias khi chỉ mở nhãn ca mà gate đã chọn và có tiền lệ dùng vùng khả dĩ theo nhãn chưa quan sát. Roadmap gắn Lukasik et al. 2024 với lỗi do nâng cấp. Bài đó xét hồi quy số và decoding MBR, nên loại khỏi nhóm nghiên cứu trực tiếp về lỗi mới khi nâng cấp. [Partial verification](https://onlinelibrary.wiley.com/doi/10.1002/sim.1517) · [Lukasik et al., Findings EMNLP 2024](https://aclanthology.org/2024.findings-emnlp.799.pdf)

Đối chiếu mã công khai theo đường chạy liên quan. Hara cộng epsilon vào trọng số chênh lệch loss trước khi chuẩn hóa proposal. Xu tính control variate cho từng beta rồi cập nhật log wealth. Kiểm tra mã này xác nhận cơ chế đối chứng, không cung cấp kết quả so sánh thực nghiệm với G14. [Proposal của Hara](https://github.com/sato9hara/active-model-selection/blob/main/src/query.py#L302-L331) · [Cập nhật của Xu](https://github.com/neilzxu/active-rcps/blob/flat_release/IwUpperMartingale.py)

## 4 · Kiểm tra phản ví dụ

    python -B research/evidence_contract/g14/check_gate0_examples.py

Đã liệt kê **432 thế giới nhãn tổng hợp và 64 phép chọn mẫu nhỏ**. Kiểm tra cả hai reject, cả hai admit, cùng sai, thiếu/abstain/malformed, scope khác hoặc rỗng, pure threshold shift, cùng marginal nhưng có lỗi mới, singleton, không nhãn và census. Với cùng ID, nhãn, candidate và cận, tính trực tiếp và tách residual cho cùng ước lượng, cận trên và quyết định. Phản ví dụ không nhãn có hai thế giới không thể phân biệt từ dữ liệu đang thấy, nhưng một thế giới vi phạm margin. HOLD là kết quả hợp lệ dù một completion an toàn. Các phép kiểm xác minh đẳng thức và trường hợp biên trên fixture hữu hạn. [Mã tái lập](check_gate0_examples.py)

## 5 · Khóa G13, ledger và nguồn ngoài

Đã đối chiếu HEAD GitHub của G13 với snapshot và kiểm tra số đếm từ lock, báo cáo và JSON tổng hợp. Ledger trước G13 WP2 có 192 ID phơi nhiễm lịch sử, 30 ID phát triển bổ sung và 778 ứng viên. G13 đã tuyển 360 ID và kiểm tra tám ca bị thay trước suy luận. Số dư 418 chưa tuyển gồm cả tám ca đã kiểm tra. Vì vậy phép trừ chỉ cho tối đa 410 ID ngoài các ca đã tuyển hoặc bị thay trong sổ đã kiểm. Tập thực sự khả dụng và chưa phơi nhiễm cho G14 cần audit lineage, quyền và lịch sử truy cập riêng. Toàn bộ 360 ID xác nhận G13 đã được dùng cho bằng chứng G13. Gate 0 chỉ dùng receipt công khai của G13. [Lock G13](../g13/confirmatory_lock.json) · [Kết quả G13](../g13/CONFIRMATORY_RESULTS_20261211.md)

MIDV-500 có 500 clip thuộc 50 loại, có annotation vùng và văn bản. Nhiều clip ghi cùng source document, nên 500 không phải số cluster độc lập. Hồ sơ attribution của dự án đã chỉ ra các nền dùng chung giữa MIDV-500 và MIDV-2020. Việc chọn external pool cần đối chiếu template, giấy phép theo nguồn, trường đủ điều kiện và lịch sử phơi nhiễm. Trạng thái hiện tại **METADATA_ONLY / NOT_QUALIFIED**. Gate 0 dùng metadata bài báo và hồ sơ quyền sẵn có. Quyền và khả năng truy cập payload của một cohort cụ thể còn chờ xác minh. [Bài báo MIDV-500](https://arxiv.org/pdf/1807.05786) · [MIDV-2020](https://l3i-share.univ-lr.fr/MIDV2020/midv2020.html) · [Hồ sơ attribution](../MIDV2020_ATTRIBUTION_AND_DERIVATIVES_VI.md)

## 6 · Handoff

**NO_GO_AS_SPECIFIED** áp dụng cho ứng viên đã mô tả và phạm vi các nguồn đã đọc. Hướng joint adaptive finite-pool chưa được giải quyết. Cần một objective phân bổ xác định, chứng minh bảo toàn guarantee, và ví dụ tách biệt hoặc định lý cải thiện trên đối chứng cùng support, nhãn, chi phí và FWER để xem lại Gate 0. Dừng ở audit và phép kiểm tổng hợp. Handoff thực nghiệm quay về kết quả G13 với protocol gốc đã khóa. [Kết quả G13](../g13/CONFIRMATORY_RESULTS_20261211.md)

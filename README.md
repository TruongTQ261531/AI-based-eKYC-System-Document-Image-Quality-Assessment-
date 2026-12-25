# eKYC cục bộ: camera → giấy tờ → xác nhận thông tin → selfie

## Trạng thái hiện hành — EASE 2027 RENE (25/12/2026)

**Private author-side repository.** Bản RENE v5 đã biên dịch, artifact v2 đã kiểm hash. Chưa có phê duyệt manuscript hoặc nộp bài. Không công bố repository này như artifact ẩn danh.

| Hồ sơ | Đường dẫn |
| --- | --- |
| Manuscript v5 | [PDF](paper_ease2027_rene_v5/main.pdf) · [LaTeX](paper_ease2027_rene_v5/main.tex) · [Supplementary](paper_ease2027_rene_v5/supplementary/supplementary_results.pdf) · [Author source ZIP](rene_upgrade_out/EASE2027_RENE_v5_author_source.zip) |
| Artifact v2 | [Reviewer ZIP gốc](rene_upgrade_out/ease2027_rene_artifact_v2.zip) · [Clean-room receipt](rene_upgrade_out/clean_room_receipt.json) · [Kiểm tra 25/12](rene_upgrade_out/ARTIFACT_VERIFICATION_20261225.json) |
| Bằng chứng nghiên cứu | [Novelty expansion](research/evidence_contract/novelty_expansion/) · [G13](research/evidence_contract/g13/) · [G14 Gate 0 NO_GO](research/evidence_contract/g14/PRIOR_ART_REDUCTION.md) |
| Quản trị nhánh | [Biên nhận hợp nhất & phạm vi](research/evidence_contract/RENE_SYNC_20261225.md). G17/application feasibility giữ nhánh riêng để nghiên cứu tiếp, không tính là bằng chứng RENE. |

`TECHNICAL_READY=PASS` · `REVIEW_BUILD=PASS` · `FIGSHARE_LINK=OWNER_CONFIRMED` · `SUBMISSION_READY=HOLD`. Không thay đổi kết quả khóa hay bài báo v5. Hướng nghiên cứu, trạng thái và README cũ bên dưới là lịch sử; không đồng nhất G11/G13/G14/BASS/G17 với tình trạng nộp RENE.

---

## Điểm bắt đầu hiện hành — EASE 2027 (06/12/2026)

Repository này giữ cả ứng dụng eKYC mentor, các nghiên cứu tiền nhiệm và nghiên cứu **Paper B / Research Track** hiện hành. Các báo cáo cũ là snapshot lịch sử, không phải trạng thái nộp bài mới nhất. Khi có khác biệt về tiến độ, dùng hai tài liệu trạng thái bên dưới và receipt có phiên bản tương ứng.

| Mục đích | Tài liệu hiện hành |
| --- | --- |
| G12-R3 · Kiểm thử hồi quy OCR và KIE | [Kết quả và điều kiện mở đánh giá độc lập](research/evidence_contract/g12_r3/VALIDATION_VI.md) |
| G12-R2 · Kiểm chứng tính mới bằng dữ liệu ngoài | [Phát hiện và giới hạn](research/evidence_contract/g12_r2/FINDINGS_VI.md) · [Biên nhận tái lập](research/evidence_contract/g12_r2/receipt.json) |
| Bản thảo G11 để tác giả đọc | [Markdown](research/evidence_contract/paper/B_MANUSCRIPT_G11_20261206.md) · [LaTeX](research/evidence_contract/paper/g11_20261206/main.tex) · [Bibliography](research/evidence_contract/paper/g11_20261206/references.bib) |
| Kết quả, protocol và tái lập G11 | [Results](research/evidence_contract/experiments/g11_20261206/RESULTS.md) · [Protocol](research/evidence_contract/experiments/g11_20261206/PROTOCOL.md) · [Reproduction](research/evidence_contract/experiments/g11_20261206/README.md) · [Receipt](research/evidence_contract/experiments/g11_20261206/receipt.json) |
| G12-R1 RAVEN | [Checkpoint, mã và cách tái lập](research/evidence_contract/g12_raven/README.md) · [Kết quả và phản biện](research/evidence_contract/g12_raven/RESULTS_AND_RED_TEAM.md) · [Điều kiện tiếp tục](research/evidence_contract/g12_raven/DATA_AND_GATE.md) |
| Trạng thái và việc tiếp theo | [Master execution status](research/evidence_contract/MASTER_EXECUTION_STATUS.md) · [Next actions](research/evidence_contract/NEXT_ACTIONS.md) |
| Bằng chứng D4, C2-37, thiết kế thống kê | [D4 characterization](research/evidence_contract/P6_D4_CHARACTERIZATION_VI.md) · [Claim-to-evidence](research/evidence_contract/P6_CLAIM_TO_EVIDENCE_MATRIX.md) · [P5B calibration](research/evidence_contract/P5B_STATISTICAL_CALIBRATION_VI.md) |

G11 đã thực thi endpoint tổng hợp trên 192 profile, 5.760 cặp và 1.920 hàng thiếu đầu ra. D4 checked và typed MRZ độc lập khớp 5.760/5.760 verdict; không xác lập superiority. Theo trạng thái G11, `RESEARCH_SUBMISSION_HOLD`, `NO_GO_SUPERIORITY`, P5B `INFEASIBLE` và G09 `RELEASE_PENDING` vẫn áp dụng. Đây không phải bản đã nộp hay supplement đã duyệt phát hành.

### Phân biệt các khu vực lịch sử và runtime

- `ekyc/`, `web/`, `scripts/`, `models/`, `data/` và các launcher: ứng dụng mentor và đầu vào/kiểm thử liên quan; không phải toàn bộ phạm vi Paper B.
- [Research extension](research/README.md), `research/results/` và các thế hệ V1–V4/VLM/HP/FC: nghiên cứu tiền nhiệm, bao gồm kết quả âm và bằng chứng provenance; không dùng làm nguồn trạng thái nộp bài hiện tại.
- `research/evidence_contract/execution/`, các bản manuscript cũ, các gói replay và `engineering/`: lịch sử thí nghiệm, bản mã đông băng, receipt và bằng chứng đối chiếu. Không xóa chỉ vì trùng nội dung hoặc cũ; xem [chính sách bảo toàn](AGENTS.md) và [đồng bộ](PROJECT_SYNC_POLICY.md).

## Lịch sử phát triển, bằng chứng và hướng dẫn ứng dụng

Các mốc và hướng dẫn dưới đây được giữ nguyên theo thời điểm ghi nhận; những câu mô tả trạng thái đang chờ hoặc kết quả cũ không thay thế trạng thái G11 phía trên.

[Audit P6 ở cấp checkpoint](research/evidence_contract/P6_CHECKPOINT_LEAKAGE_AUDIT_VI.md) xác nhận 24 nhóm pixel V4 được dùng khi train 12 adapter LoRA ở các nghiên cứu sau. Lượt đo V4 sử dụng RapidOCR. [Đặc tính D4](research/evidence_contract/P6_D4_CHARACTERIZATION_VI.md) và [ma trận claim](research/evidence_contract/P6_CLAIM_TO_EVIDENCE_MATRIX.md) ghi phạm vi của từng kết luận.

Xem [kết quả P5B](research/evidence_contract/P5B_STATISTICAL_CALIBRATION_VI.md) cho quyết định chuyển trọng tâm sang mô tả hành vi D4. Ba phương pháp đã thử đều chưa đủ để mở đánh giá superiority trong trần 200 ID.

[Mô phỏng khả thi P5](research/evidence_contract/P5_STATISTICAL_FEASIBILITY_VI.md) cho thấy với 200 ID, kết luận thống kê phụ thuộc cả power, độ phủ và sai số loại I. Thiết kế tham chiếu chưa đạt điều kiện mở thực nghiệm.

[Checklist P0–P4 cập nhật 21/11](research/evidence_contract/CHECKLIST_P0_P4_20261121.md) ghi kết quả tái lập D4, giới hạn dữ liệu, protocol v3 và bảng bằng chứng cho các claim hiện tại.

Ngày 21/11, audit P2 kiểm kê 5.428 khung chính và xác định 362 nhóm ảnh có thể gần trùng. Trong 1.100 cặp nguồn C2 trên 400 mã giấy tờ, hiện có 0 cặp đủ cả tám điều kiện. [Kết quả P2 và phần bằng chứng còn thiếu](research/evidence_contract/P2_AUDIT_VI.md)

[Hồ sơ bàn giao tổng thể](PROJECT_HANDOFF_20261120_VI.md)
ghi mục tiêu sản phẩm và EASE 2027, sơ đồ tài liệu, bằng chứng A/B, trạng thái
D4 P1, giới hạn, việc còn lại và lệnh tái kiểm tra. Ngày 20/11, bộ kiểm tra D4
đã đối chiếu 144 cặp kết quả trên 72 ca dựng sẵn. Bộ Evidence Contract chạy đạt
585 kiểm thử và 6 subtest. Scientific gate vẫn ở `NO_GO_SUPERIORITY`.

Repository chứa luồng eKYC mentor và các nghiên cứu OCR trong namespace riêng.
Luồng camera → thông tin → kiểm tra cử động → đối chiếu vẫn chạy ở **8000**.
Web OCR nghiên cứu hiện tại chạy ở **8003**, có chế độ thử được xác nhận rõ và
không phê duyệt danh tính. Xem [rà soát tích hợp branch](BRANCH_INTEGRATION_REVIEW.md),
[kết quả đã audit](research/V3_RESULTS_VI.md), [bản thảo tiếng Anh](research/V3_PAPER_DRAFT.md)
và [hướng dẫn chạy nghiên cứu](research/V3_RUNBOOK.md).

Các mốc `mentor/ekyc-v3.2.0`, `research/document-recovery-core-b` và
`research/vlm-v2-evidence` được lưu bằng tag để đối chiếu sau khi gộp vào main.
Ngày 16/11, toàn bộ tiến độ đã được gộp vào **main**, branch làm việc và đồng bộ
duy nhất; branch progress đã được xóa sau khi kiểm main chứa đầy đủ lịch sử.
Xem [chính sách đồng bộ](PROJECT_SYNC_POLICY.md). Kết quả V1/V4 được bảo toàn;
weights VLM/LoRA và ảnh nghiên cứu vẫn ở máy, không đưa lên Git.
Các checkpoint chất lượng đã có trong lịch sử repository được giữ nguyên.

Nghiên cứu EASE 2027 hiện nằm trong [Evidence-Contract Testing](research/evidence_contract/PUBLICATION_NOTES.md).
Ngày 20/11, R03 đã hoàn tất 86/86 mục pha 1 và 46/46 ca pha 2. Trên 42 ca chính, R02 và R03 thống nhất ở 32 ca về giá trị OCR trên ảnh biến đổi và 34 ca về quan hệ giữa hai ảnh. [Kết quả khảo sát và các ca cần phân xử](research/evidence_contract/R03_PHASE2_REVIEW_INTAKE_20261120.md).
R03 khai đã gặp ảnh hoặc giá trị ở 68/86 mục. [Kết quả pha 1 và giới hạn về tính độc lập](research/evidence_contract/R03_PHASE1_REVIEW_INTAKE_20261120.md).
[Kết quả pha 2 ngày 17/11](research/evidence_contract/R02_PHASE2_REVIEW_INTAKE_20261117.md) ghi lại mốc tác giả và R02 đã nộp.
Tại snapshot review ngày 17/11, cả tác giả và R02 đã hoàn tất hai pha; 1 người
ngoài theo xác nhận organizer.
Agreement primary: pointwise 30/42 (κ=0,5862), relation 33/42 (κ=0,6619),
chưa phân xử hoặc gộp nhãn. Theo riêng R02, A vẫn FN=5/9 lỗi pointwise;
C2 còn 0/9 primary có nhãn binary. **432 tests + 6 subtests PASS**, 3.645 tệp
lịch sử không đổi. Round 1 đang chờ quyết định chốt vòng và phân xử. Raw review
giữ local, code/aggregate/receipt và tiến độ đồng bộ main. Các mốc tiếp theo
bên dưới mô tả trạng thái trước lần tiếp nhận này.

Mốc Oracle Reliability mới **20/11** được tổng hợp trong [bản bàn giao](PROJECT_HANDOFF_20261120_VI.md);
D4 P1 đã được triển khai sau mốc P0 ngày 17/11. Mốc mới **17/11**:
[continuation B](research/evidence_contract/B_CONTINUATION_REPORT_20261117.md)
hoàn tất strict intake, semantic/exposure audit, workflow reference/adjudication
synthetic và accounting/sizing: **411 tests + 6 subtests PASS**. Quét 22.861 JSON,
xác nhận ít nhất 192 instance đã exposure; 1.100 C2 candidates chưa có cặp đủ
điều kiện. Có [protocol v2](research/evidence_contract/B_PROSPECTIVE_PROTOCOL_DRAFT_v2_20261117.md),
384 sizing scenarios, outline/claim ledger và [D1–D12 cần chốt](research/evidence_contract/B_OWNER_DECISIONS_20261117.md).
`GO_PREPARATORY_ONLY`, vẫn `NO_GO_SUPERIORITY`; không có inference/training hoặc
phiếu/phê duyệt thật mới. Các mốc ngày 16/11 dưới đây là lịch sử đã bảo toàn.

Mốc B mới 16/11: [Oracle Reliability & Abstention](research/evidence_contract/B_ORACLE_RELIABILITY_20261116.md)
đã có policy v2, 58 control logic, replay pilot và verifier độc lập;
**336 tests và 6 subtests PASS**. Hai nguồn cùng sai vẫn gây false alarm, không có superiority.
[Protocol B](research/evidence_contract/B_PROSPECTIVE_PROTOCOL_DRAFT.md) là dự thảo;
reviewer vẫn chấm song song, chưa mở confirmatory hoặc training/inference mới.
Lượt trước 16/11: [phân tích readiness và kết quả chạy thực](research/evidence_contract/READINESS_ANALYSIS_20261116.md)
giải thích A/flat bằng 255 cấu hình nguồn và 164 control; kiểm 2 lỗi parser lịch sử
trên 118 ca với before/fix/revert. Có [evidence map phương pháp](research/evidence_contract/METHODS_EVIDENCE_MAP_20261116.md)
và bản thảo Emerging riêng; chưa có claim superiority hoặc scientific GO mới.
Xem [trạng thái master_01](research/evidence_contract/MASTER_EXECUTION_STATUS.md),
[quyết định GO/NO-GO](research/evidence_contract/REVISED_GO_NO_GO.md) và
[bản thảo paper](research/evidence_contract/paper/MANUSCRIPT_DRAFT.md).
IFV cá nhân đã hoàn tất 86 ô pha 1 và 46 ca pha 2. Đã nhận thêm
[R02 pha 1 đủ 86/86 mục](research/evidence_contract/R02_REVIEW_INTAKE_20261116.md),
giữ nguyên raw export và lưu đính chính vai trò riêng. Đã tính agreement pha 1
và tạo gói pha 2 riêng 46 ca cho R02; pha 2 ngoài dự án và R03 vẫn đang chờ.
Ngày 16/11 đã có [biến thể A exploratory](research/evidence_contract/A_DEVELOPMENT_20261116.md)
và [gói gửi người chấm độc lập](research/evidence_contract/REVIEWER_HANDOFF_VI.md).
TASK 6B/7B giữ NO-GO cho superiority. Bản thảo chưa phải bài báo đã hoàn thành.
Trong lúc gửi phiếu, đã làm thêm [reference controls và prototype kiểm tham chiếu](research/evidence_contract/REFERENCE_CONTROLS_20261116.md):
252 lượt injected, 131 so sánh khác nhau; 245 Python + 6 subtests và 15 JS qua.
Không có inference/training hoặc đánh giá độc lập mới trong mốc này.

Vòng cải thiện hai nhóm lỗi OCR dùng cặp che/giữ đã có hai LoRA mới, đối chiếu
hai checkpoint V3 cùng ID/lượt ảnh/số update trên 48 giấy tờ mới (192 view).
Xem [kết quả, audit và giới hạn](research/HARD_PAIR_RESULTS_VI.md),
[phương pháp đã khóa](research/HARD_PAIR_PROTOCOL.md) và
[cách tiếp tục tiến trình](research/HARD_PAIR_RUNBOOK.md).
Cổng thay model không đạt trên development; web8003 tiếp tục dùng model đã
chọn trước đó. Các lượt ảnh và bước học khớp nhau, số token đáp án khác nhau.

**Mục 4 đã hoàn tất:** thêm bốn LoRA đối chứng random/repeat, so sánh cùng bốn
checkpoint uniform/hard lịch sử trên test mới 192 view của 48 ID (180 raster
khác nhau). Hard/random/repeat khớp tổng token, ID, lượt ảnh và update;
uniform là đối chứng phụ vì khác ngân sách token. Cả bốn so sánh chính đều có
CI chứa 0 và p Holm = 1: chưa đủ bằng chứng hard vượt random/repeat. Web8003
tiếp tục dùng `partial_42`. Xem [kết quả mục 4 và giới hạn](research/FAIR_CONTROLS_RESULTS_VI.md),
[audit](research/results/fair_controls_v1/audit.json),
[protocol trước huấn luyện](research/FAIR_CONTROLS_PROTOCOL.md),
[cách chạy/tiếp tục](research/FAIR_CONTROLS_RUNBOOK.md) và
[kiểm thử mã nguồn cuối](research/results/fair_controls_v1/software_verification.json).

**Mục 1 đã hoàn tất phần dữ liệu và kiểm chứng tự động.** Bản xuất local có
21.050 ảnh và 229.866 vùng chữ có đáp án tác giả, tọa độ và nguồn, gồm đủ 50 ảnh
tham chiếu MIDV-2019 bổ sung thuộc Clean. Nhãn chất lượng và phần chữ người đọc
được là hai dữ liệu riêng. Bộ kiểm chứng đã khóa có 304 ảnh từ 56 ID, trong đó
224 ảnh test; ảnh chụp mới chọn từ MIDV-2020 không phải bộ camera mới tự thu thập.

Đã chạy 912 lượt chính và 24 lượt đọc lặp. Audit tái tính đủ 912 hàng điểm và
24 output đọc lặp khớp hash, không có lượt chạy lỗi hoặc gián đoạn. VLM
`partial_42` đạt F1 0,8833 trên ảnh giả lập đầy đủ và 0,6061 trên ảnh chụp đầy đủ;
hai bộ RapidOCR đạt lần lượt 0,5841/0,2471 và 0,6354/0,0649. Đây là benchmark
theo tham chiếu tác giả, với 16 ID ảnh chụp ở test; chưa huấn luyện lại, chưa thay
model trên web và chưa xác nhận đủ bằng chứng CORE B.

Mở [trang đánh giá OCR](http://127.0.0.1:8005/) hoặc chạy `.\start-ocr-labels.ps1`
từ thư mục repository. Xem [báo cáo mục 1](research/OCR_LABELS_RESULTS_VI.md),
[audit dữ liệu](research/results/ocr_labels_v1/data_audit.json),
[audit điểm](research/results/ocr_labels_v1/audit.json),
[biểu đồ bố cục và font](research/results/ocr_labels_v1/font_layout_f1.svg),
[cách chạy và xuất nhãn](research/OCR_LABELS_RUNBOOK.md) và
[hướng dẫn pilot một người](research/OCR_LABELS_SINGLE_REVIEW.md). Bản xuất
trong báo cáo có 6/48 mẫu được một người đánh giá, 30 lượt trường và 0 nhãn
đạt đối chiếu nhiều người. Phiếu gửi tiếp vẫn được giữ ở localhost. Mẫu cần
sửa có thể báo riêng; mẫu không bị xóa hoặc loại khỏi benchmark đã công bố.

[Tiến độ từng ưu tiên](research/PRIORITY_PROGRESS_VI.md) là snapshot R2/V3
**trước** vòng cặp che/giữ. `python -m research.priority_progress` chỉ tái tạo
snapshot lịch sử đó; không gọi model hoặc thay kết quả của vòng mới. Nhãn
legibility độc lập của người và bộ camera mới vẫn chưa có.

Trên máy hiện tại, chạy OCR nghiên cứu bằng:

```powershell
.\start-source-v3.ps1
```

Nếu server đúng app đã chạy, launcher chỉ báo URL. V2 là chế độ nghiên cứu
trước; để mở giao diện riêng có thể dùng `.\start-vlm-v2.ps1 -Port 8004`.
Các benchmark GPU được đo tuần tự, không phải phép đo nhiều model chạy đồng thời.
F1 test V3 đạt 0,3947/0,4063 theo hai seed; CI của cải tiến so với partial cùng
seed vẫn chứa 0. Đây là kết quả pilot minh bạch, chưa xác nhận đóng góp đủ CORE B.

API **3.2.0** cải thiện chọn toàn vùng thẻ/góc bo tròn và đọc thông tin theo nội dung từng giấy tờ. Form chỉ hiện các mục đã đọc, có cả mã/lớp học sinh hoặc hạng bằng lái, cùng phần văn bản chưa phân loại. [Cách sửa và kiểm thử](docs/document_recovery_and_fields.md). Giữ FastAPI, `.venv`, 4 động tác/180 giây và PAD MiniFASNet; hệ thống không tự phê duyệt eKYC.

## Chạy

Để mở server trong cửa sổ PowerShell:

```powershell
.\start.ps1
```

Hoặc chạy `open-ekyc.ps1` để khởi động server ẩn ở localhost nếu cần rồi mở trình duyệt mặc định.

Mở http://127.0.0.1:8000 trên máy này. `start.ps1` dùng `.venv` sẵn có và kiểm tra cổng 8000; nếu eKYC đã chạy, script báo phiên bản và weights thay vì mở một server thứ hai. Nếu cổng đó bị ứng dụng khác dùng, dừng đúng ứng dụng đó hoặc đổi cổng. Không chạy `setup.ps1` cho thay đổi workflow này.

Nếu PowerShell báo không được phép chạy file `.ps1`, chỉ mở quyền trong cửa sổ hiện tại rồi chạy lại:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\start.ps1
```

Lệnh chạy trực tiếp không qua script:

```powershell
Set-Location D:\laptrinhcuatao\Ekyc
.\.venv\Scripts\python.exe -m uvicorn ekyc.api:app --host 127.0.0.1 --port 8000
```

1. Mở camera (ưu tiên camera sau), căn toàn bộ thẻ vào khung.
2. Chụp, xem lại và xác nhận. Có thể chụp lại trước khi gửi.
3. Module 1 kiểm tra chất lượng → Module 2 nắn phối cảnh → Module 3 OCR và lấy chân dung. Thất bại sẽ hiện nguyên nhân và hướng dẫn điều chỉnh.
4. Kiểm tra các mục đã đọc và phần toàn bộ văn bản OCR. Không ép mọi loại thẻ có cùng trường CCCD; các mục xuất hiện có thể sửa. Dữ liệu sửa được đánh dấu `user_confirmed`, không phải đã xác minh.
5. Mở camera trước và bấm **Bắt đầu kiểm tra cử động**. Làm 4 động tác theo thứ tự ngẫu nhiên trong tối đa 180 giây, nhìn thẳng lại sau mỗi động tác. Không có hạn riêng cho từng động tác. Trang hiển thị góc đầu, trạng thái hai mắt, ánh nhìn và chất lượng vùng mặt. Đạt thử thách thì chụp ảnh chân dung gốc, xem lại và xác nhận trong 45 giây. Module 5 so cả các mẫu thử thách và ảnh cuối với giấy tờ. Kết quả có `liveness_checked=true`, `liveness_passed=true`, `presentation_attack_detection=not_certified`; `identity_verified=false`.

`ImageCapture.takePhoto()` được ưu tiên để lấy ảnh độ phân giải cảm biến; fallback canvas dùng đúng `videoWidth × videoHeight`, không lấy kích thước CSS và không cắt theo khung hướng dẫn. Camera yêu cầu độ phân giải ưu tiên 2560×1440; độ phân giải thực tế tùy thiết bị. Giới hạn đầu vào: 30 MB và 32 megapixel.

Camera tắt khi chuyển bước/rời trang. UI xử lý từ chối quyền, thiếu camera, camera bận, cấu hình không hỗ trợ, môi trường không an toàn, mất kết nối và phiên hết hạn.

## Module 1: giảm loại nhầm và giải thích lỗi

Trong lần audit nền trước khi fine-tune, quy tắc quality cũ yêu cầu argmax = Clean và confidence Clean ≥ 0,60. Cả 50 ảnh tham chiếu bổ sung vào Clean bị quy tắc đó loại (45 Cropped, 5 Blur). Chỉ hạ ngưỡng Clean không sửa được vấn đề dự đoán sai lớp. Việc fine-tune và weights đang dùng được ghi ở phần training bên dưới.

Quy tắc mới `corroborated_defects_v2`:

Từ API 3.2, đây là đánh giá riêng từng ảnh; pipeline web vẫn thử cứu vùng thẻ trước khi từ chối vì Blur/Dark của toàn cảnh. Xem [quy tắc khôi phục và điều kiện còn phải chụp lại](docs/document_recovery_and_fields.md).

- Chặn sớm ảnh quá nhỏ, gần như không có chi tiết, quá tối; hoặc dự đoán Blur/Dark mạnh có phép đo ảnh xác nhận.
- Blur: confidence Blur ≥ 0,80 và phương sai Laplacian < 75 sau khi chuẩn hóa cạnh dài về tối đa 960 px.
- Dark: độ sáng trung bình < 25 và percentile 90 < 60; hoặc confidence Dark ≥ 0,80, trung bình < 55 và percentile 90 < 110.
- Ảnh gần đồng màu: độ lệch chuẩn grayscale < 3. Cạnh ngắn < 160 px không đủ đầu vào.
- Cropped/Distorted hoặc Clean confidence thấp không còn tự động chặn. Chúng được ghi là **nghi ngờ**, cần kiểm tra biên thẻ/OCR ở các bước tiếp theo.
- Ngưỡng 0,60 hiện dùng để đánh dấu độ chắc chắn của Clean, không còn là veto cho mọi ảnh.
- Không đọc được dòng OCR đáng tin cậy nào hoặc không tìm đủ biên thì yêu cầu chụp lại. Nếu OCR đọc được nhưng chưa tách được chân dung, vẫn hiện form và yêu cầu chụp lại trước khi sang bước selfie.

Các ngưỡng đo ảnh là heuristic, chưa hiệu chỉnh trên camera thực tế của khách hàng. Việc vượt Module 1 chỉ cho phép xử lý tiếp, không có nghĩa ảnh đạt chuẩn cuối cùng. Báo cáo `outputs/quality_audit.json` ghi so sánh trên 150 ảnh: 100 ảnh validation (20 mỗi lớp) và 50 tham chiếu. Đây là mẫu chẩn đoán, không phải benchmark độc lập vì nguồn training của checkpoint cũ chưa rõ.

`ekyc/feedback.py` cung cấp mã lỗi, mô tả, mức độ chắc chắn và hướng dẫn cụ thể. Ví dụ mờ → lau ống kính/giữ máy/chờ lấy nét; tối → tăng ánh sáng đều; chưa tìm biên → lùi máy/giữ cả bốn góc/nền tương phản; không đọc được OCR → chữ lớn hơn/tránh lóa. Không kết luận “bị cắt góc” chỉ vì contour không tìm được biên; không khẳng định có lóa khi chưa đo được.

## API và quyền riêng tư

| Endpoint | Chức năng |
|---|---|
| POST /api/document | Nhận ảnh camera qua trường multipart `card`; trả yêu cầu chụp lại hoặc form OCR và mã phiên |
| POST /api/verify | Alias giữ URL cũ, nay chỉ xử lý giấy tờ; không xử lý video |
| POST /api/confirm | Xác nhận form JSON, yêu cầu header `X-Session-Token` |
| POST /api/liveness/start | Khởi tạo thử thách ngẫu nhiên, cần form đã xác nhận |
| POST /api/liveness/frame | Khung hình camera qua trường `image`, nonce/thứ tự do server kiểm tra |
| DELETE /api/liveness | Hủy thử thách, giữ bước giấy tờ để thử lại |
| POST /api/selfie | Ảnh gốc qua trường `image`; cần form đã xác nhận và thử thách đạt chưa quá 45 giây |
| DELETE /api/session | Hủy phiên bằng mã phiên |
| GET /api/health | Trạng thái assets, API version và phương thức liveness; cần `face_landmarker.task` |
| GET /api/results/... | Đã đóng; luôn 404, không phục vụ PII cũ |

- Luồng camera không ghi ảnh, text OCR, thông tin đã sửa hay embedding thành tệp. Multipart được giới hạn và giữ trên RAM, không spool ảnh ra đĩa.
- Phiên chứa embedding và form trên RAM, hạn tối đa 10 phút; dọn nền mỗi 15 giây, kiểm tra expiry ngay khi truy cập. So khớp xong (kể cả không khớp) tiêu thụ phiên. Chụp lỗi selfie vẫn cho thử lại trong cùng phiên.
- Frame được gửi sau khi bấm bắt đầu thử thách, không ghi video/ảnh ra tệp. Thử thách tối đa 180 giây, 3 lần/phiên. Trình duyệt không tự gửi kết quả góc đầu/đã chớp mắt/đã đạt để server tin theo.
- Token chỉ nằm trong RAM của trang, không đưa vào URL/localStorage/cookie. Reset gửi yêu cầu xóa phiên. Khi rời trang, xóa là best-effort; TTL phía server vẫn áp dụng.
- Trả `Cache-Control: no-store`, CSP, no-referrer; chặn cross-origin và Host không được cấu hình. Lỗi validation không phản chiếu dữ liệu cá nhân; lỗi xử lý không trả đường dẫn nội bộ.
- Chạy một worker vì phiên/model ở RAM của tiến trình. Chưa triển khai đăng nhập hoặc khả năng vận hành công khai.
- Các artifact CLI cũ trong `outputs/` không bị xóa; API web không phục vụ chúng. Bộ nhớ RAM được giải phóng khi hết phiên, không cam kết xóa vật lý swap/crash dump của hệ điều hành.

## Điện thoại và HTTPS

`getUserMedia()` cần secure context. HTTP localhost dùng được trên chính máy đó; HTTP IP LAN của máy tính không phải secure context cho điện thoại.

Để chạy từ điện thoại, quản trị viên phải cấu hình hostname trong `EKYC_ALLOWED_HOSTS`, chứng chỉ HTTPS được thiết bị tin cậy, và reverse proxy/TLS phù hợp. Không bỏ qua cảnh báo chứng chỉ. Chỉ tin `X-Forwarded-Proto` từ reverse proxy đã kiểm soát. Mặc định `start.ps1` bind 127.0.0.1, không công khai mạng LAN.

Tài liệu: [getUserMedia](https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia), [ImageCapture.takePhoto](https://developer.mozilla.org/en-US/docs/Web/API/ImageCapture/takePhoto).

## Cấu trúc

- `web/index.html`, `web/app.js`, `web/style.css`: giao diện camera, review, form và selfie.
- `ekyc/api.py`: API, phiên, giới hạn upload và bảo vệ dữ liệu.
- `ekyc/pipeline.py`: tái sử dụng Module 1–3 và Module 5 cho camera.
- `ekyc/module1_quality.py`, `module2_homography.py`, `module3_ocr.py`, `module5_matching.py`, `faces.py`: xử lý model hiện có.
- `ekyc/module4_liveness.py`: giữ cho CLI nghiên cứu cũ, **không gọi trong luồng web mới**.
- `ekyc/face_observation.py`, `ekyc/live_challenge.py`: đo khuôn mặt bằng MediaPipe và quản lý thử thách chủ động cho web v3.
- `ekyc/feedback.py`: chẩn đoán và hướng dẫn khách hàng.
- `ekyc/document_portrait.py`: tìm chân dung theo hướng xoay/kích thước, không tra cứu dataset. Nếu thiếu chân dung nhưng OCR đọc được, vẫn hiển thị form; cần chụp lại giấy tờ trước khi selfie. [Chi tiết và giới hạn](docs/portrait_and_training.md).
- Các file `Module1.py`, `Module2*.py`, `Module3.py` cũ không bị ghi đè.

OCR dùng `ekyc/scanocr.py`: ScanOCR phát hiện vùng chuyên dụng, CRAFT có sẵn tìm chữ tổng quát, VietOCR đọc tiếng Việt. `ekyc/document_fields.py` trích thông tin để dựng form động; không dùng nhận dạng English của EasyOCR. `ekyc/presentation_attack.py` kiểm tra chống giả ở mỗi frame có mặt và ảnh cuối; thiếu kết quả không được chuyển sang Module 5. Xem [workflow giấy tờ](docs/document_recovery_and_fields.md) và [PAD](docs/ocr_and_pad.md).

## Dataset và training

Manifest `data/manifest.csv` gồm **21.050 TIFF gốc**: 9.050 Clean, 3.000 cho mỗi nhóm Blur/Cropped/Dark/Distorted. `data/midv2019_extra_clean.csv` là 50 tham chiếu MIDV2019 được bổ sung theo yêu cầu; 50 tham chiếu MIDV500 khác không đưa vào manifest. Không di chuyển hoặc nhân bản TIFF.

20.770 liên kết JPEG→TIFF khớp duy nhất theo thumbnail; 230 liên kết thuộc nhóm frame gần giống và cùng nhãn (`visual_equivalent_label`), không coi tên JPEG tương ứng là bằng chứng tuyệt đối. Báo cáo nằm trong `data/dataset_report.json`.

Tách theo 50 giấy tờ vật lý xuyên hai dataset: train 14.314, val 3.368, test 3.368. Ảnh tham chiếu cùng giấy tờ luôn cùng split. Gán nhãn Clean vào manifest không tự thay đổi weights.

```powershell
.\.venv\Scripts\python.exe -m ekyc.train_quality --epochs 15 --batch-size 32
```

Đã chạy `python -m ekyc.train_quality_transfer` trên TIFF gốc, fine-tune **classifier của MobileNet**, giữ backbone từ checkpoint có sẵn. 7 epoch; weights được chọn bằng validation và đã kích hoạt tại `models/quality_original_transfer.pth`. Đây không phải huấn luyện bộ định vị thẻ/khuôn mặt; nhãn hiện có chỉ phục vụ đánh giá chất lượng. Script `train_quality` ở trên là lựa chọn huấn luyện toàn mạng riêng, chưa chạy trong lần này.

Validation macro-F1: 0,9638 → 0,9662; 8 tham chiếu Clean validation: 0/8 → 8/8. Test mới macro-F1 0,9833, tham chiếu Clean 8/8. Checkpoint khởi tạo có lịch sử training chưa rõ nên **không coi đây là kết quả tổng quát hóa độc lập**, cũng không phải độ chính xác eKYC. Báo cáo: `outputs/training_original_transfer/training_report.json`; bản sao cạnh weights: `models/quality_original_transfer.report.json`. Dataset/manifest/cache không được tải khi xử lý camera.

CLI nghiên cứu cũ vẫn dùng được, nhưng `ekyc.cli`/`EKYCPipeline.run()` lưu ảnh/JSON ra outputs và có nhánh video/liveness heuristic riêng; không dùng chúng thay API camera.

## Kiểm thử

```powershell
.\.venv\Scripts\python.exe -m pytest tests -q
node --test tests/camera_frontend.test.cjs
.\.venv\Scripts\python.exe -m scripts.audit_quality
.\.venv\Scripts\python.exe -m scripts.smoke_identity_models
```

Frontend test dùng DOM/media/network giả lập; test chuỗi đạt dùng observation giả lập. Smoke mới dùng dòng chữ tổng hợp và 3 ảnh demo của tác giả PAD ở `outputs/pad_samples`; báo cáo `outputs/identity_models_smoke.json`. Chưa thử CCCD thật hoặc cuộc gọi Zalo/Messenger. Các script/report `smoke_camera_workflow` và `smoke_active_liveness` cũ dùng MIDV và OCR tiếng Anh, là kiểm thử phiên bản trước. [Giới hạn và bằng chứng hiện tại](docs/ocr_and_pad.md).

Ngưỡng SFace 0,363 là tham chiếu LFW, cần hiệu chỉnh cho ID/selfie. Nguồn: [OpenCV YuNet/SFace](https://docs.opencv.org/4.x/d0/dd4/tutorial_dnn_face.html), [EasyOCR](https://github.com/JaidedAI/EasyOCR).

## Module 2: cải thiện và đánh giá riêng

Luồng đang chạy dùng `ekyc/module2_homography.py`: thêm ứng viên biên/vùng, bằng chứng từng cạnh, tinh chỉnh góc và giảm chọn khung nhỏ bên trong giấy tờ. Ảnh nắn lấy pixel gốc; không tự làm sáng hoặc ép mọi loại giấy tờ về tỷ lệ CCCD. Bản mới vẫn có thể chọn sai vùng trên nền phức tạp và chạy chậm hơn bản cũ.

- [Phương pháp, luồng xử lý và cách chạy](docs/module2_method.md)
- [Kết quả trước–sau và lỗi còn tồn tại](docs/module2_results.md)
- `scripts/rectify_document.py`: chạy một ảnh riêng qua Module 2.
- `scripts/evaluate_module2.py`: so sánh baseline/current trên mẫu cố định, có chế độ đưa góc chuẩn để tách lỗi định vị khỏi lỗi nắn.

Các script chẩn đoán ghi ảnh ra thư mục output do người chạy chọn; khác với luồng web xử lý trên RAM.

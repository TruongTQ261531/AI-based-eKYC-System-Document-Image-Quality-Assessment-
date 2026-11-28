# Production authority và chuẩn bị ký Round 1 · 29/11/2026

Baseline 3e83e42b6bc77f1074a26627d42b14b07af9a0a8. Trạng thái
GO_PREPARATORY_ONLY. Đã xuất draft ký từ ba view IFV niêm phong với cutoff
21/11/2026. SHA-256 trùng biên nhận lịch sử. [Checklist offline](HUMAN_GATE_OFFLINE_CHECKLIST_VI.md)
· [Quyết định Round 1](ROUND1_CLOSURE_20261122_VI.md)

## Rà workflow

| Thành phần | Kiểm tra và giới hạn |
|---|---|
| Trust | Loader kiểm đúng schema, mode và trường cấp cao của cấu hình chỉ định. Mỗi authority ID có một role. Roster draft yêu cầu đủ năm slot, fingerprint xác thực riêng và năm khóa phân biệt. Chỉ định trust là bước riêng. |
| Registry | Schema mô tả envelope và bindings. Verifier kiểm Ed25519 trên canonical UTF-8 JSON cùng ID, role, mode và timestamp. Replay kiểm chuỗi hash, binding, hai reviewer, adjudicator riêng, rights record và approver. Checkpoint đã chỉ định cần khớp trước khi lấy approved references. |
| Closure | Adapter frozen đối chiếu bản gốc IFV, roster, cutoff, normalized views và agreement. Công cụ điền authority_id và timestamp lúc ký. build_packet kiểm chữ ký round_owner theo trust, bind toàn bộ views và giữ từng quan sát cùng agreement trước phân xử. |
| Phân xử | record_decision kiểm role, chữ ký, packet, case, disposition và basis. Toolkit bổ sung grant owner ký, gắn closure, tập ca, khóa người nhận và digest hồ sơ quyền. Organizer kiểm lại ca với packet niêm phong và đối chiếu digest căn cứ. |
| Phê duyệt | ACCEPT ghi kết quả phân xử. Reference cần journal event phê duyệt riêng. Chữ ký xác minh người giữ khóa đã ký payload cụ thể. Tính độc lập, quyền dữ liệu và độ đúng của reference cần chứng cứ riêng. |

[Schema](oracle_reliability/reference_registry_schema.json) · [Registry](oracle_reliability/reference_registry.py)
· [Trust](oracle_reliability/production_trust.json) · [Closure](human_gate/closure.py)
· [Adjudication](adjudication/workflow.py) · [Ed25519 API](https://cryptography.io/en/50.0.2/hazmat/primitives/asymmetric/ed25519/)

## Bàn giao

Chủ dự án dùng hai slot OWNER-CLOSURE và OWNER-REFERENCE với hai khóa riêng.
R02/R03 là reviewers. Người phân xử đã đồng ý tham gia theo chủ dự án. Xác
nhận người giữ khóa, xung đột lợi ích, fingerprint và chỉ định trust còn chờ.

Toolkit chạy offline, xuất đăng ký khóa công khai có proof of possession.
Lệnh ký kiểm SHA-256 của draft và hiển thị payload trước khi xác nhận. Lệnh
organizer tạo roster draft, draft closure và gói phân xử theo phạm vi đã cấp.
[CLI ký](human_gate/authority_offline.py) · [CLI organizer](human_gate/authority_prepare.py)

Production authorities = 0. Round 1 SIGNATURE_PENDING, adjudication PENDING,
reference được duyệt = 0. Quyền với phiếu C2 đang chờ. Closure trong mốc này
là IFV Round 1. [D10](C2_37_D10_VI.md) · [D11](C2_37_D11_EXPOSURE_POLICY_VI.md)
· [Biên nhận](human_gate/receipts/authority_prep_20261129/validation.json)

## Quyết định D12

Chủ dự án tiếp tục hướng **Research Papers có điều kiện**. C2-37 là
descriptive source characterization trên panel lịch sử gồm 37 ca và 18 giấy
tờ. Nghiên cứu mô tả nguồn chính và nguồn dự phòng theo từng điều kiện có
căn cứ và được cấp quyền. **0/37 ca tương thích frozen D4** ở trường và
precision đã khóa. Claim D4 thực nghiệm trên panel này vẫn bị chặn.
Giữ GO_PREPARATORY_ONLY và NO_GO_SUPERIORITY. Quyết định nộp phụ thuộc bằng
chứng, độ mới, quyền, khả năng tái lập và bản thảo được duyệt.
[Kiểm tra tương thích](G04_5_C2_37_COMPATIBILITY_AUDIT_VI.md) ·
[Protocol](C2_37_ANALYSIS_PROTOCOL_VI.md) · [EASE 2027](https://conf.researchr.org/home/ease-2027)

# Checklist offline · Authority và IFV Round 1

Mở PowerShell trong thư mục toolkit. Cần Python 3.11 và cryptography 50.0.2.
Có thể thay py -3.11 bằng đường dẫn Python sẵn có. Toolkit gồm authority_offline.py,
strict.py và workflow_requirements.txt. Organizer đối chiếu SHA-256 bộ mã với
bản đã duyệt trước khi chuyển.

Khi dùng mã từ worktree, mở PowerShell ở gốc repo và chạy
`python -m research.evidence_contract.human_gate.authority_offline` cùng các
tham số tương ứng. Chọn Python đã cài dependency cho workflow.

## 1. Mỗi người tạo khóa trên máy của mình

| Người | Slot | Vai trò |
|---|---|---|
| Chủ dự án | OWNER-CLOSURE | round_owner |
| Chủ dự án | OWNER-REFERENCE | reference_approver |
| R02 | R02 | reviewer |
| R03 | R03 | reviewer |
| Người phân xử | ADJUDICATOR | adjudicator |

Mỗi dòng tạo một khóa. Chỉ chuyển file *.public.json qua kênh riêng. Xác nhận
fingerprint SHA-256 bằng một kênh xác thực độc lập. Giữ file *.key.pem và mật khẩu
tại máy cá nhân, trong thư mục private ngoài repo và khu vực đồng bộ.

~~~powershell
$slot = 'OWNER-CLOSURE'
$privateDir = 'C:\path\to\your\private-folder'
py -3.11 .\authority_offline.py keygen --mode PRODUCTION --slot $slot --key "$privateDir\$slot.key.pem" --out ".\$slot.public.json"
py -3.11 .\authority_offline.py verify-registration --registration ".\$slot.public.json"
~~~

Nếu đã có PEM nhưng lần xuất public bị gián đoạn, chạy export-public với cùng
slot và một tên *.public.json mới.

## 2. Organizer chuẩn bị roster

Từ gốc repo, đặt các biến fingerprint dưới đây bằng giá trị đã xác nhận độc lập.
Đặt đường dẫn đến thư mục chứa năm file *.public.json.

~~~powershell
$py = '..\..\.venv\Scripts\python.exe'
$module = 'research.evidence_contract.human_gate.authority_prepare'
$registrations = 'C:\path\to\private-registration-folder'
$roster = @(
  '--registration', "$registrations\OWNER-CLOSURE.public.json", '--fingerprint', "OWNER-CLOSURE=$fpClosure"
  '--registration', "$registrations\OWNER-REFERENCE.public.json", '--fingerprint', "OWNER-REFERENCE=$fpReference"
  '--registration', "$registrations\R02.public.json", '--fingerprint', "R02=$fpR02"
  '--registration', "$registrations\R03.public.json", '--fingerprint', "R03=$fpR03"
  '--registration', "$registrations\ADJUDICATOR.public.json", '--fingerprint', "ADJUDICATOR=$fpAdjudicator"
)
& $py -m $module roster --mode PRODUCTION --run authority_roster_review_01 @roster
~~~

Đầu ra local là roster_draft.json dưới run được chọn. Organizer kiểm người giữ
khóa, quyền và xung đột lợi ích. Việc chỉ định production trust là bước riêng.
Registry reference cần hồ sơ phê duyệt protocol và checkpoint journal.

## 3. Chủ dự án ký IFV Round 1

Organizer đưa file local authority_prep_20261129/round1_closure_draft.json cho
chủ dự án và xác nhận SHA-256 qua kênh đã xác thực. Khi cần xuất lại từ repo,
chạy & $py -m $module prepare-closure --run closure_draft_recheck_01.

Chủ dự án mở PowerShell trong toolkit, đưa draft vào thư mục hiện tại và chạy
lệnh dưới. Xem preview, kiểm IFV-Round-1, cutoff 21/11/2026 và ba view niêm phong.
Gõ SIGN rồi nhập mật khẩu. Công cụ điền authority ID và thời điểm ký thực từ
máy. Gửi lại round1_closure_signed.json.

~~~powershell
$draftSha = 'ebce9c02ac81ec415ef40adf85fb68423b86201f0e35a7e53d5bb7eb0921f4c4'
py -3.11 .\authority_offline.py sign --registration .\OWNER-CLOSURE.public.json --key "$privateDir\OWNER-CLOSURE.key.pem" --draft .\round1_closure_draft.json --expect-sha256 $draftSha --out .\round1_closure_signed.json
~~~

Organizer kiểm chữ ký với fingerprint đã xác nhận. Từ repo, sau khi authority
đã được chỉ định hợp lệ, chạy check-closure để kiểm chữ ký theo trust và đối
chiếu cutoff/roster. Lệnh closure ghi packet đã xác minh vào run private mới.

~~~powershell
py -3.11 .\authority_offline.py verify --registration .\OWNER-CLOSURE.public.json --fingerprint $fpClosure --envelope .\round1_closure_signed.json
& $py -m $module check-closure --closure .\round1_closure_signed.json
& $py -m research.evidence_contract.human_gate.closure signed_ifv_round1_01 .\round1_closure_signed.json
~~~

## 4. Organizer và chủ dự án cấp đúng phạm vi phân xử

Sau signed closure, xác nhận adjudicator đã được chỉ định, có quyền với hồ sơ
cụ thể và đã khai xung đột lợi ích. Đối chiếu số thứ tự từ check-closure với
identity trong packet private. Truyền --case cho mỗi ca được cấp. Chỉ thêm
--candidate "2=$candidateSha" khi đã kiểm liên kết candidate của ca số 2.
Ca thiếu candidate có thể ghi REJECT hoặc UNRESOLVED.

~~~powershell
& $py -m $module prepare-access --closure .\round1_closure_signed.json --rights-record .\checked_rights_record.txt --adjudicator-registration .\ADJUDICATOR.public.json --case 2 --run adjudication_access_01
~~~

Chủ dự án nhận access_draft.json, digest xuất từ prepare-access,
adjudication_handoff.json và hồ sơ quyền. Xem danh sách ca, đối chiếu quyền
rồi ký bằng OWNER-CLOSURE. Sau khi xác minh quyền và chữ ký, organizer giao
riêng gói cùng tài liệu bổ trợ được phép.

~~~powershell
py -3.11 .\authority_offline.py sign --registration .\OWNER-CLOSURE.public.json --key "$privateDir\OWNER-CLOSURE.key.pem" --draft .\access_draft.json --expect-sha256 $accessDraftSha --handoff .\adjudication_handoff.json --rights-record .\checked_rights_record.txt --out .\access_signed.json
~~~

## 5. Người phân xử xem gói và xuất quyết định

Nhận adjudication_handoff.json, access_signed.json, OWNER-CLOSURE.public.json,
fingerprint chủ dự án qua kênh xác thực và tài liệu được phép. Chạy open-cases.
Ghi lý do vào file UTF-8 riêng. Chọn số thứ tự hiển thị trong gói. Dùng --basis
với từng file bổ sung. Chọn ACCEPT, REJECT hoặc UNRESOLVED và xác nhận SIGN.

~~~powershell
$bundle = @('--handoff', '.\adjudication_handoff.json', '--access', '.\access_signed.json',
  '--owner-registration', '.\OWNER-CLOSURE.public.json', '--owner-fingerprint', $fpClosure,
  '--registration', '.\ADJUDICATOR.public.json')
py -3.11 .\authority_offline.py open-cases @bundle
py -3.11 .\authority_offline.py adjudicate @bundle --case 1 --disposition UNRESOLVED --rationale .\reason-case-01.txt --key "$privateDir\ADJUDICATOR.key.pem" --out .\decision-case-01.json
~~~

Gửi organizer quyết định đã ký, lý do và căn cứ được dẫn. Organizer dùng
verify-adjudication với cùng danh sách --basis nếu có. Đầu ra riêng tư là
verified_adjudication.json. ACCEPT ghi nhận kết quả phân xử. Reference cần sự
kiện phê duyệt riêng.

~~~powershell
& $py -m $module verify-adjudication --closure .\round1_closure_signed.json --rights-record .\checked_rights_record.txt --adjudicator-registration .\ADJUDICATOR.public.json --handoff .\adjudication_handoff.json --access .\access_signed.json --decision .\decision-case-01.json --owner-registration .\OWNER-CLOSURE.public.json --rationale .\reason-case-01.txt --run verified_adjudication_01
~~~

Khi organizer có draft journal hợp lệ, R02/R03 dùng sign để ký REVIEW_PROPOSED,
adjudicator ký sự kiện ADJUDICATED_* nếu workflow yêu cầu, và chủ dự án dùng
OWNER-REFERENCE cho sự kiện OWNER_APPROVED, REVOKED hoặc SUPERSEDED. Organizer
đưa draft và SHA-256 qua kênh xác thực, rồi kiểm envelope bằng registry replay
và checkpoint đã chỉ định. Riêng C2-37 còn chờ D10 và adapter tiếp nhận thật.

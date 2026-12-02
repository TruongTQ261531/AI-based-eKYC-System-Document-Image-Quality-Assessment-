# C2-37 · Amendment giao nhận và thu đăng ký khóa · 30/11/2026

## Quyết định đang chờ duyệt

Đây là amendment sau khi thu phiếu. Giới hạn ở 74 phiếu đã niêm phong trên 37 ca/18 giấy tờ và phân tích mô tả nguồn nội bộ. Hai giao nhận có ngày và kênh do chủ dự án ghi nhận. Số giao nhận được kiểm chứng độc lập là 0/2. Hai batch khớp queue và bằng chứng theo intake. Hash manifest chỉ xác định workspace local đã kiểm. ZIP đến tay người chấm và phiên bản giao diện họ mở giữ UNKNOWN. Phạm vi, thứ tự ca, mẫu số, exposure đã khai, tám ca Hy Lạp HOLD và tiêu chí khoa học theo protocol đã khóa.

Protocol yêu cầu quyền D10, authority, khóa ca và provenance. Điều kiện ZIP chính xác là guard giao nhận của quy trình kỹ thuật hiện tại. Đánh giá lại quyền ngày 29/11 cung cấp căn cứ cho phạm vi nội bộ trên dữ liệu non-Greek đã mô tả. Giữ credit và nghĩa vụ CC BY-SA 2.5. Chuỗi quyền lịch sử với chân dung và phiên bản UI vẫn có giới hạn. Amendment chỉ thay cách ghi provenance giao nhận của hai lần nộp hiện có. Quyền của bên thứ ba, thông báo tham gia và giới hạn lưu giữ có điều kiện riêng. Nếu xuất hiện căn cứ mâu thuẫn về quyền, giữ D10 pending và đánh giá lại điểm đó. [Protocol](C2_37_ANALYSIS_PROTOCOL_VI.md) · [Rà soát quyền 29/11](C2_37_D10_REASSESSMENT_20261129.md)

D10 schema v1 tiếp tục đòi ZIP và chứng cứ giao nhận đúng. Đường v2 giữ `zip_sha256`, `delivered_ui_sha256` và `delivery_evidence_sha256` bằng JSON null, gắn SHA-256 của hai phiếu, hai manifest, queue và hai biên nhận chính sách. Đường v2 cần amendment ký riêng bởi `OWNER-CLOSURE`, sau đó mới có thể dựng payload ký D10 khi đủ minh chứng lưu giữ. Proposal v2 gắn digest của amendment và luôn ghi `OWNER_REPORTED_ZIP_AND_UI_UNVERIFIED`. Chữ ký IFV Round 1 đã có giữ trạng thái offline verified.

## Chủ dự án ký amendment đã chuẩn bị

Mở PowerShell tại gốc worktree nghiên cứu. Khối lệnh sau dùng CLI mới từ source đã kiểm. Đọc bản record trước, kiểm phạm vi 74 phiếu, 37 ca/18 giấy tờ, phân tích mô tả nội bộ và ZIP/UI chưa xác minh. Dùng khóa đã có, tự gõ SIGN và passphrase. Nếu PEM được cất ở thư mục khác, sửa biến `$privateDir` thành đường dẫn bạn đang dùng.

```powershell
$repo = (Get-Location).Path
$ec = Join-Path $repo 'research\evidence_contract'
$local = Join-Path $ec 'local\human_gate'
$followup = Join-Path $local 'owner_followup_20261130'
$record = Join-Path $followup 'delivery_amendment_record.json'
$draft = Join-Path $local 'c2_37_delivery_amendment_20261130\amendment_signing_payload.json'
$registration = Join-Path $local 'authority_prep_20261129\offline_toolkit\OWNER-CLOSURE.public.json'
$privateDir = Join-Path $env:LOCALAPPDATA 'EkycPrivateKeys'
$signed = Join-Path $followup 'delivery_amendment_signed.json'
Get-Content -LiteralPath $record -Raw -Encoding utf8
Set-Location -LiteralPath $repo
py -3.11 -m research.evidence_contract.human_gate.authority_offline sign --registration $registration --key "$privateDir\OWNER-CLOSURE.key.pem" --draft $draft --expect-sha256 'db49ae1c966a04812a033f311d6b11935903925c7328b0690f2ff6b3c4844e4e' --amendment-record $record --out $signed
```

## Duyệt một lần việc chuyển phiếu và xử lý vị trí cũ

Đề xuất dùng `%LOCALAPPDATA%\EkycResearchPrivate\C2-37\returns`. Probe mới trên NTFS kiểm Windows profile của organizer, quyền đọc/ghi và kiểm ACL trước/sau. Đã cấp quyền tường minh cho owner và SYSTEM trước khi bỏ quyền kế thừa rộng. Tệp thử mới thừa kế đúng hai ACE. Đã khôi phục thứ tự ACE và chế độ kế thừa của probe. Lần thử đầu dùng full descriptor gặp thiếu privilege khi khôi phục. Đã phục hồi chế độ thừa kế của probe đầu và dùng DACL-only cho lần đạt. Thư mục đích và phiếu thật chưa bị sửa.

Đề nghị chủ dự án duyệt gộp thư mục, áp dụng ACL thật và cách xử lý hai bản intake cũ. Organizer tạo thư mục trống, lưu DACL phục vụ khôi phục rồi chạy thử theo tài khoản hiện hành. Chỉ sau khi đạt mới sao chép nguyên byte hai phiếu theo tên trong adapter và đối chiếu SHA-256 intake. Cho adjudicator quyền đọc theo tài khoản đã xác thực sau khi có phạm vi cấp quyền. Reviewer chỉ xử lý phiếu của mình. Duy trì bản intake tới khi đối chiếu xong và thực hiện phương án được bạn duyệt. Với bản intake dư, có thể phê duyệt cách ly ở thư mục giới hạn quyền hoặc xóa sau khi xác nhận bản đích và mọi bản sao liên quan.

Trước D10 cuối, ghi kết quả kiểm ACL đích, chính sách backup hoặc quyết định về bản sao còn lại, tình trạng nháp và quy trình rút phiếu. Luồng rút phiếu do chủ dự án tiếp nhận qua kênh riêng, xác thực người yêu cầu, đánh dấu dừng dùng, xác định bản hoạt động và các bản sao, ghi kết quả xử lý theo quyền đã được duyệt. Cung cấp cho người tham gia thông báo phạm vi sử dụng, lưu 12 tháng, quyền xem và cách rút phiếu. Xác nhận nháp chỉ cần còn, đã xử lý hoặc chưa rõ. Chưa có bằng chứng thực thi backup, thao tác nháp trên máy người chấm hoặc xử lý một lượt rút thật.

Mẫu v2 đã điền chính sách nằm trong `owner_followup_20261130/d10_final_record.pending_v2.json`. Organizer hoàn thiện record mới sau khi có signed amendment, ACL thực tế, chứng cứ lưu giữ và ngày hiệu lực do chủ dự án xác nhận. Ngày lấy theo giờ Bangkok, từ ngày ký D10 trở đi. Lệnh `d10-draft` nhận record v2, `--amendment-record`, `--amendment` và bốn tệp minh chứng bảo vệ. Khi hoàn tất sẽ trả đường dẫn draft và SHA-256 để chủ dự án ký bằng `OWNER-CLOSURE`. Lệnh `d10-verify-offline` kiểm chữ ký và binding trước khi chỉ định trust. [Hướng dẫn D10 và quyền](HUMAN_GATE_HANDOFF_20261130_VI.md)


Sau khi có đủ đầu vào, organizer chạy đoạn này từ gốc worktree. Bốn biến `$acl`, `$backup`, `$drafts` và `$withdrawal` trỏ tới bốn minh chứng private đã đối chiếu.

```powershell
$repo = (Get-Location).Path
$ec = Join-Path $repo 'research\evidence_contract'
$local = Join-Path $ec 'local\human_gate'
$followup = Join-Path $local 'owner_followup_20261130'
$amendmentRecord = Join-Path $followup 'delivery_amendment_record.json'
$signedAmendment = Join-Path $followup 'delivery_amendment_signed.json'
$d10Record = Join-Path $followup 'd10_final_record.json'
$py = '..\..\.venv\Scripts\python.exe'
$module = 'research.evidence_contract.human_gate.integration37_proposals'
& $py -B -X utf8 -m $module d10-draft --record $d10Record --run c2_37_d10_v2_signing `
  --amendment-record $amendmentRecord --amendment $signedAmendment `
  --proof-acl $acl --proof-backup $backup --proof-browser-drafts $drafts --proof-withdrawal $withdrawal
```

Draft sẽ nằm ở `local/human_gate/c2_37_d10_v2_signing/d10_signing_payload.json`. Chủ dự án kiểm ngày hiệu lực, quyền xem, hạn lưu, giới hạn công bố, evidence và SHA-256 do lệnh in. Dùng lệnh `authority_offline.py sign` với draft và SHA-256 vừa duyệt, `--rights-record $d10Record`, và đầu ra `delivery_d10_signed.json` trong thư mục follow-up. Organizer dùng `d10-verify-offline` với `--record`, `--d10` và hai tham số amendment để kiểm chữ ký. Trong lượt proposal v2, truyền cùng hai tham số amendment cho cả `draft` và `verify`.

## Thu ba đăng ký khóa song song

Gửi ZIP toolkit sạch theo kênh riêng. Mỗi người chạy một khối dưới đây trong PowerShell mở tại thư mục đã giải nén. Nếu đã có khóa hợp lệ, giữ khóa đó và gửi đăng ký công khai hiện có. Có thể dùng `export-public` thay cho `keygen` để xuất từ PEM hiện có. Chỉ gửi riêng file `*.public.json` và xác nhận fingerprint SHA-256 qua kênh xác thực thứ hai.


Thông báo riêng có thể gửi cùng lúc thu khóa cho R02 và R03:

> Dự án dự kiến dùng phiếu C2-37 bạn đã nộp để phân tích mô tả nguồn nội bộ. Dự án có thể công bố số liệu tổng hợp đã khử định danh, phương pháp và mã. Phiếu gốc lưu riêng trên máy organizer trong 12 tháng kể từ ngày D10 có hiệu lực. Chủ dự án và người phân xử được cấp quyền có thể xem trong phạm vi nhiệm vụ. Bạn chỉ xem phiếu của mình. Bạn có thể yêu cầu rút phiếu bằng cách liên hệ riêng với chủ dự án. Vui lòng xác nhận đã nhận thông báo và cho biết nháp trình duyệt còn, đã xử lý hay chưa rõ. Giữ nội dung nháp trên máy của bạn.

**R02**

```powershell
$slot = 'R02'
py -3.11 --version
py -3.11 -m pip install -r .\workflow_requirements.txt
$privateDir = Join-Path $env:LOCALAPPDATA 'EkycPrivateKeys'
New-Item -ItemType Directory -Force -Path $privateDir | Out-Null
py -3.11 .\authority_offline.py keygen --mode PRODUCTION --slot $slot --key "$privateDir\$slot.key.pem" --out ".\$slot.public.json"
py -3.11 .\authority_offline.py verify-registration --registration ".\$slot.public.json"
```

Gửi `R02.public.json` và fingerprint qua kênh riêng. Xác nhận đã đọc phạm vi sử dụng/lưu và tình trạng nháp theo thông báo riêng của organizer. Chỉ báo tình trạng nháp.

**R03**

```powershell
$slot = 'R03'
py -3.11 --version
py -3.11 -m pip install -r .\workflow_requirements.txt
$privateDir = Join-Path $env:LOCALAPPDATA 'EkycPrivateKeys'
New-Item -ItemType Directory -Force -Path $privateDir | Out-Null
py -3.11 .\authority_offline.py keygen --mode PRODUCTION --slot $slot --key "$privateDir\$slot.key.pem" --out ".\$slot.public.json"
py -3.11 .\authority_offline.py verify-registration --registration ".\$slot.public.json"
```

Gửi `R03.public.json` và fingerprint qua kênh riêng. Xác nhận đã đọc phạm vi sử dụng/lưu và tình trạng nháp theo thông báo riêng của organizer. Chỉ báo tình trạng nháp.

**Người phân xử**

```powershell
$slot = 'ADJUDICATOR'
py -3.11 --version
py -3.11 -m pip install -r .\workflow_requirements.txt
$privateDir = Join-Path $env:LOCALAPPDATA 'EkycPrivateKeys'
New-Item -ItemType Directory -Force -Path $privateDir | Out-Null
py -3.11 .\authority_offline.py keygen --mode PRODUCTION --slot $slot --key "$privateDir\$slot.key.pem" --out ".\$slot.public.json"
py -3.11 .\authority_offline.py verify-registration --registration ".\$slot.public.json"
```

Gửi `ADJUDICATOR.public.json`, fingerprint và xác nhận bạn khác AUTHOR, R02 và R03. Khai quan hệ hoặc xung đột lợi ích với dự án. Giữ PEM và passphrase trên máy của từng người giữ khóa.

Organizer đưa ba đăng ký vào `local/human_gate/owner_followup_20261130/incoming_registrations`. Có 2/5 đăng ký đã kiểm proof of possession. Khi đủ năm và xác nhận fingerprint, tạo roster draft theo checklist rồi trình owner chỉ định trust. Sau khi trust hợp lệ, dùng workflow hiện có để kiểm production IFV và chuẩn bị access grant theo ca. G03.5B chỉ đọc batch sau signed D10 còn hiệu lực và đủ năm authority. Workflow C2 tách khỏi IFV. Mỗi reviewer ký một batch hiện có. [Checklist roster](HUMAN_GATE_OFFLINE_CHECKLIST_VI.md)

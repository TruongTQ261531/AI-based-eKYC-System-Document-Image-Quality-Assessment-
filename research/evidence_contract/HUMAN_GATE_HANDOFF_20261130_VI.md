# Bàn giao Human Gate · 30/11/2026

## Rà metadata C2 đã hoàn tất trong phạm vi grant · 02/12/2026

Đã đối chiếu 31/31 ca ghi chú theo số queue, trường bất đồng/UNKNOWN và các cột quan sát đã khóa. Lưu worksheet nguyên byte ở organizer. Đây là hồ sơ rà metadata nội bộ. Journal, checkpoint, phán quyết IFV và chữ ký C2 đã thu tiếp tục làm hồ sơ lịch sử. Các sự kiện reference chưa cần cho [G05 v2](paper/B_MANUSCRIPT_G05_V2_20261202.md) và giữ DEFERRED / NOT_REQUIRED_FOR_CURRENT_MANUSCRIPT. [Biên nhận tổng hợp](human_gate/receipts/authority_prep_20261129/g05_v2_and_c2_metadata_completion_20261202.json)

## Bàn giao hiện hành cho Research Paper B · 02/12/2026

IFV đã xác minh 28 quyết định. C2 có hai batch đã xác minh và grant đọc metadata 31 ca. Phần C2 hiện chỉ ghi trường bất đồng, căn cứ thực có, bằng chứng thiếu và UNKNOWN trên máy organizer theo grant. Bảng rà là hồ sơ nội bộ tùy chọn cho manuscript. Giữ nguyên hồ sơ quyền, chữ ký và journal/checkpoint. Registry hiện có 0 candidate, 0 event và 0 approved reference.

G05 dùng D4 controls, mô phỏng P5B và audit tương thích G04.5. 0/37 ca tương thích frozen D4 ở đúng field và precision. REVIEW_PROPOSED, ADJUDICATED và OWNER_APPROVED là DEFERRED / NOT_REQUIRED_FOR_CURRENT_MANUSCRIPT. Các bước mở quyền, ký và phân xử trong lịch sử bên dưới chưa được mở lại. Chỉ đề xuất mở rộng nếu xác định claim hoặc RQ thiết yếu thiếu bằng chứng và ca tương thích với comparator. [Audit và phạm vi hiện hành](paper/G05_MANUSCRIPT_SCOPE_AUDIT_20261202_VI.md)

## Cập nhật sau bàn giao · 30/11/2026

Hướng dẫn ký amendment, thử ACL và thu đăng ký ba khóa đã được cập nhật. Phần ký D10 và proposal bên dưới mô tả đường verified delivery v1. Với hai lần nộp hiện có, dùng hướng dẫn v2 sau khi amendment được chủ dự án ký. [Hướng dẫn hiện hành](C2_37_DELIVERY_AMENDMENT_AND_AUTHORITY_20261130_VI.md)

## IFV Round 1

**OWNER_SIGNATURE_CREATED / OFFLINE_VERIFIED.** Đã xác minh chữ ký Ed25519 từ `OWNER-CLOSURE` với đăng ký khóa công khai local. Payload khớp bản đóng băng từng trường sau khi thay hai trường được điền lúc ký. Cutoff 21/11/2026, ba view và sáu phiếu gốc khớp. SHA-256 draft là `ebce9c02ac81ec415ef40adf85fb68423b86201f0e35a7e53d5bb7eb0921f4c4`. Production vẫn `PENDING_TRUST`. [Biên nhận kiểm chữ ký offline](human_gate/receipts/authority_prep_20261129/closure_offline_20261130.json)

Hai đăng ký `OWNER-CLOSURE` và `OWNER-REFERENCE` đã qua proof of possession và có hai fingerprint khác nhau. Bản roster riêng `local/human_gate/owner_followup_20261130/partial_roster.json` đã có hai vai trò chủ dự án. Cần ba public registration R02, R03 và ADJUDICATOR, xác nhận fingerprint qua kênh xác thực và xác nhận người phân xử tách khỏi AUTHOR/R02/R03. Dùng `authority_prepare roster` khi đủ năm đăng ký. Quyết định chỉ định trust là bước riêng. [Checklist roster](HUMAN_GATE_OFFLINE_CHECKLIST_VI.md)

## D10 C2-37

Các quyết định của chủ dự án về phạm vi, công bố số liệu đã khử định danh, giới hạn truy cập, lưu 12 tháng và người phụ trách rút phiếu đã được ghi. Lần này so SHA-256 hai phiếu gốc với receipt intake và so hai manifest. Giao nhận độc lập vẫn 0/2. Hai ZIP đúng tên và bằng chứng Zalo giới hạn theo từng lần giao còn thiếu. Có một hash ZIP local lịch sử có thể dùng đối chiếu khi tìm được bản gửi thực tế. [Biên nhận D10 và tình trạng giao nhận](human_gate/receipts/c2_37_20261123/d10_operational_reconciliation_20261130.json)

HTML local có cơ chế nháp `localStorage`. Trạng thái nháp trên máy người đánh giá và phạm vi backup chưa xác minh. Chính sách rút phiếu giao chủ dự án thực hiện. Luồng vận hành cần ghi người yêu cầu, xác thực qua kênh riêng, chặn tiếp tục dùng phiếu, xác định bản gốc, bản sao, backup và nháp liên quan, rồi ghi biên nhận xử lý theo quyền đã chốt. Áp dụng cùng cách ghi khi đến hạn. Thời hạn tính từ ngày hiệu lực do chủ dự án ghi trong quyết định.

### Phương án lưu và ACL để duyệt trước

1. Dùng thư mục mới ngoài repo, chẳng hạn `%LOCALAPPDATA%\EkycResearchPrivate\C2-37\returns` trên NTFS. Organizer xác nhận thư mục nằm ngoài vùng đồng bộ công khai và xác định tài khoản Windows thật của chủ dự án. Hai tệp hiện tại có quyền đọc/sửa từ nhóm Windows rộng qua ACL kế thừa.
2. Dùng thư mục trống để thử ACL. Lưu ACL gốc phục vụ khôi phục. Đặt ACE tường minh giữ **Full Control** cho tài khoản chủ dự án và quyền hệ thống cần thiết. Kiểm khả năng đọc, ghi và mở lại ACL bằng chính tài khoản chủ dự án. Sau đó bỏ quyền thừa kế rộng trên thư mục thử và kiểm lại. Cấp quyền đọc tối thiểu cho adjudicator theo tài khoản được xác thực và phạm vi đã cấp. Reviewer nhận bản của họ qua luồng riêng.
3. Khi chủ dự án duyệt phương án, sao chép hai tệp nguyên byte vào thư mục đã kiểm, đối chiếu SHA-256 với receipt intake, kiểm ACL trên cả hai tệp và xác minh bản sao lưu chịu cùng phạm vi quyền. Xử lý bản ở vị trí intake sau khi kiểm thành công và theo quyết định của chủ dự án. Việc kiểm hiện tại chỉ đọc ACL và hash.
4. Ghi minh chứng kiểm ACL, backup, nháp và quy trình rút phiếu trong vùng riêng, cùng SHA-256 từng hồ sơ. Dùng chứng cứ giao theo đúng gói của từng assessor. Bản xác nhận người chấm về nháp có thể nêu tình trạng và cách xử lý mà không gửi nội dung nháp.

### Chuẩn bị và ký bản cuối

Mẫu điền sẵn chính sách và pin có tại `local/human_gate/owner_followup_20261130/d10_final_record.pending.json`. Sau khi có bằng chứng, lưu bản mới `d10_final_record.json`, điền ngày hiệu lực, thư mục private đã kiểm và các SHA-256 đúng trường. Ngày hiệu lực tính theo giờ Bangkok và phải từ ngày ký trở đi. Từ gốc repo:

```powershell
$py = '..\..\.venv\Scripts\python.exe'
$module = 'research.evidence_contract.human_gate.integration37_proposals'
& $py -B -X utf8 -m $module d10-draft --record $record --run d10_signing_01 `
  --zip-r02 $zip02 --zip-r03 $zip03 --delivery-r02 $delivery02 --delivery-r03 $delivery03 `
  --proof-acl $acl --proof-backup $backup --proof-browser-drafts $drafts --proof-withdrawal $withdrawal
```

Lệnh đối chiếu từng thành phần ZIP, hai SHA-256 vận chuyển, hai bằng chứng giao và bốn hồ sơ bảo vệ. Nội dung và căn cứ của các hồ sơ vẫn do organizer/chủ dự án đọc và xác nhận. Lệnh kiểm byte hai bản phiếu đã được đặt vào nơi lưu đã duyệt. Mở toolkit mới `local/human_gate/owner_followup_20261130/offline_toolkit`, đối chiếu record và digest draft rồi ký bằng khóa đang có.

```powershell
py -3.11 .\authority_offline.py sign --registration .\OWNER-CLOSURE.public.json `
  --key "$privateDir\OWNER-CLOSURE.key.pem" --draft $d10Draft --expect-sha256 $d10DraftSha `
  --rights-record $record --out $signedD10
```

Chủ dự án tự nhập mật khẩu và xác nhận SIGN. Chỉ chuyển record và envelope qua kênh riêng. Phiên bản toolkit mới có schema ký D10 và proposal. Toolkit ban đầu và envelope IFV hiện có được giữ riêng.

## G03.5B · Proposal C2-37

Adapter có ba bước `d10-draft`, `draft`, `verify`. Lệnh dành cho proposal yêu cầu đủ năm authority được chỉ định và D10 có chữ ký, còn hiệu lực trước khi đọc phiếu. Sau đó kiểm byte với SHA-256 intake, queue niêm phong, manifest, item và trích dẫn hai phía. Mỗi người ký một draft batch đúng 37 ca từ lần nộp hiện có. Digest bao phủ reviewer, candidate, item, observation, evidence, ZIP đã giao, D10 và hash byte của tệp phiếu. [Adapter](human_gate/integration37_proposals.py)

```powershell
& $py -B -X utf8 -m $module draft --record $record --d10 $signedD10 --assessor R02 --run proposal_r02_draft_01
py -3.11 .\authority_offline.py sign --registration .\R02.public.json `
  --key "$privateDir\R02.key.pem" --draft $reviewerDraft --expect-sha256 $reviewerDraftSha `
  --review-return $reviewerOwnReturn --out $signedProposal
& $py -B -X utf8 -m $module verify --record $record --d10 $signedD10 `
  --assessor R02 --envelope $signedProposal --run proposal_r02_verify_01
```

Chạy tương tự cho R03, mỗi người chỉ nhận draft và phiếu của chính họ. Gói output được lưu trong nơi lưu riêng đã duyệt. Biên nhận adapter là proposal xác thực ở cấp quan sát. Việc đánh giá và đưa proposal chuẩn hóa vào journal reference là bước có quyền riêng. Chữ ký proposal không duyệt giá trị tham chiếu hoặc ghi sự kiện registry.

## Sau khi có đủ quyền

Với IFV, xác minh lại envelope bằng production trust, dựng packet qua workflow hiện có rồi lập access grant gắn case, adjudicator và hồ sơ quyền. Chủ dự án ký grant và organizer xác minh trước khi cấp. Với C2, lập hồ sơ phân xử riêng từ hai proposal cùng ca sau khi D10 và quyền người phân xử được xác minh. Giữ phán quyết, evidence và rationale theo từng ca. Sau đó người có quyền phê duyệt reference ký sự kiện riêng bằng `OWNER-REFERENCE`. [Quy trình journal](oracle_reliability/REFERENCE_WORKFLOW.md)

GO_PREPARATORY_ONLY / NO_GO_SUPERIORITY. D4 đóng băng. G07B và G03.6 production đang chờ.

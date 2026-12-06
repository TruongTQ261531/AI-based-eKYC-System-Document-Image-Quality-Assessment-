# G12-R1 RAVEN · Kiểm định kết luận đánh giá ghép cặp

`CONTINUE_RESEARCH_WITH_CHECKPOINT`. Bộ giải xác nhận các cận hẹp trong mô hình hữu hạn. Phép tái phân tích G11 dev cho thấy cận ghép có thể thay đổi kết luận so với trừ hai cận biên. Logic đó có tiền lệ mạnh và scope dữ liệu tự nhiên chưa đạt tiêu chí Main Track.

| Hạng mục | Hiện vật |
| --- | --- |
| Baseline, SHA, frozen evidence, quyền/lịch sử | [Baseline audit](BASELINE_AUDIT.md) · [Receipt lịch sử](historical-receipt.json) |
| Prior art, reduction và proofs | [Search và ma trận](SEARCH_LOG.md) · [Formalism và proofs](FORMALISM.md) |
| Chương trình exact, independent verifier và tests | [Model](model.py) · [Z3 checker](smt_check.py) · [Integer baseline](stratified.py) · [Tests](test_g12.py) · [Corpus cases](fixtures.json) |
| Kết quả và hai lượt phản biện AI | [Development và red team](RESULTS_AND_RED_TEAM.md) · [Development receipt](development-receipt.json) · [External aggregate receipt](external-receipt.json) · [Claim ledger](CLAIM_EVIDENCE.csv) |
| Gate, nguồn dữ liệu, kế hoạch và trạng thái | [Data and gate](DATA_AND_GATE.md) · [Bước tiếp theo](NEXT_ACTIONS.md) · [Run state](RUN_STATE.json) · [SHA-256](checksums.txt) |

## Tái lập

PowerShell tại repo root. Python 3.11.4 và Node v26.13.1 đã được dùng trong lượt đo. Chỉ cần Z3 solver 4.15.4.0 ngoài Python standard library. Cài một lần, sau đó có thể chạy offline. Mỗi run tạo đường dẫn local riêng.

```powershell
$z3Dir = 'research/evidence_contract/local/g12_raven_dependencies'
python -m pip install --no-deps --only-binary=:all: --target $z3Dir 'z3-solver==4.15.4.0'
$env:PYTHONPATH = (Resolve-Path -LiteralPath $z3Dir).Path
$out = Join-Path 'research/evidence_contract/local' ('g12_raven_' + (Get-Date -Format 'yyyyMMdd_HHmmss_fff'))
New-Item -ItemType Directory -Path $out | Out-Null
python -B -m unittest research.evidence_contract.g12_raven.test_g12 -v
python -B -m research.evidence_contract.g12_raven.run "$out/development.json"
python -B -m research.evidence_contract.g12_raven.stratified "$out/stratified.json"
python -B -m research.evidence_contract.g12_raven.external_summary "$out/external.json"
python -B -m research.evidence_contract.g12_raven.historical "$out/historical.json"
python -B -m research.evidence_contract.g12_raven.verify_historical "$out/historical.json"
```

Hai lệnh cuối yêu cầu các frozen synthetic archive `local/g11_20261206/dev_02` và `final_01` từ lượt đã xác minh. Kiểm exact với ba fixture và 307 trường hợp sinh tự động không cần G11 archive. Corpus hash, cận hữu tỉ và definedness tái lập được. Thời gian chạy phụ thuộc máy. `checksums.txt` tính SHA-256 byte UTF-8 trong checkout hiện tại.

## Nhật ký quyết định

1. Fast-forward baseline `98ce57e` sau khi xác minh thay đổi README riêng. Giữ G11 và nội dung frozen.
2. Chọn common-support làm estimand quan trọng và giữ all/arm cho sensitivity analysis. Không đổi verdict theo thế giới. Gate definedness riêng.
3. Rút claim novelty rộng sau khi có mapping tới FAQ và sum-of-ratios. Kiểm exact trước khi so sánh tốc độ.
4. Dùng mask lịch sử trên G11 dev để kiểm giá trị thực tế của paired bounds dưới cùng evidence. Audit final ở chế độ kiểm lại kết quả cũ.
5. Đọc số liệu ngoại miền từ Chen và đối chiếu khả dụng/điều khoản nguồn dữ liệu. Xác định chưa đóng được gate external, novelty và manuscript; đồng bộ tooling và kết quả đúng phạm vi.

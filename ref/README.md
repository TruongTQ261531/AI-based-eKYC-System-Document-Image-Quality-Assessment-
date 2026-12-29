# Recovery index · 2026-12-29

[Full merged snapshot before cleanup](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/af8b2b39e7555bce0d84e9d119774cb247f3a0f4) contains both v12 and v13. All research tips below remain reachable through Git history. The application branch was left separate. This index depends on Git history. Keep a full clone for independent recovery.

| Branch at consolidation | Commit |
| --- | --- |
| main | [c2eca0f76cc9eb2aeb23c158a545b0ac8607d2de](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/c2eca0f76cc9eb2aeb23c158a545b0ac8607d2de) |
| research/application-algorithm-feasibility | [0601ac242cf8cc0b040087b13440ce3ed3289f5e](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/0601ac242cf8cc0b040087b13440ce3ed3289f5e) |
| research/rene-v10-evidence-recovery | [ac07e29b31dc11b04aa36e81acff2e5dcb8b4746](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/ac07e29b31dc11b04aa36e81acff2e5dcb8b4746) |
| research/rene-v11-empirical-audit | [b362e0d7f600b388859de88a93d8e8492612e9df](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/b362e0d7f600b388859de88a93d8e8492612e9df) |
| research/rene-v12-locked-replication | [d22a15c2ad1013475df87f37679cc2040d5bca55](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/d22a15c2ad1013475df87f37679cc2040d5bca55) |
| research/rene-v13-external-power | [b57616134bd581c8f4ac63b3feb4ee009a3b3371](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/b57616134bd581c8f4ac63b3feb4ee009a3b3371) |

## Historical builds

- [manuscript](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/af8b2b39e7555bce0d84e9d119774cb247f3a0f4/manuscript) · tree `21b4d976fdb127d7aa8b73fc7b2410cd30e3e425`
- [manuscript_v10](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/af8b2b39e7555bce0d84e9d119774cb247f3a0f4/manuscript_v10) · tree `e4ab6e74ef17db007d2673ee7c0255dc3642e11b`
- [manuscript_v11](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/af8b2b39e7555bce0d84e9d119774cb247f3a0f4/manuscript_v11) · tree `c08a0c05d2c4a4435fa8ec1d85ca0e79e48f9221`
- [manuscript_v7](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/af8b2b39e7555bce0d84e9d119774cb247f3a0f4/manuscript_v7) · tree `a3da42eb2564f28bd7fa01f4fc6b087990155d54`
- [manuscript_v8](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/af8b2b39e7555bce0d84e9d119774cb247f3a0f4/manuscript_v8) · tree `74c285ed3af117459a34df7053e564d14932fa41`
- [manuscript_v9](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/af8b2b39e7555bce0d84e9d119774cb247f3a0f4/manuscript_v9) · tree `ea6c72dc377050056fc83331f87ee1ce0802cc0b`

[Original workflows](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/af8b2b39e7555bce0d84e9d119774cb247f3a0f4/.github/workflows) include v8–v11 builds tied to the archived manuscript paths. Local copies of the old audit records, manifests and build receipts are under [history](history/). Historical paths in receipts refer to the original checkout.

## Evidence to retain

- Preserve reviewer_artifact_v8 through v12, replication and research/evidence_contract together. Older scripts may require the full historical checkout.
- V10 covers evidence recovery. V11 records the empirical audit. V12 includes the locked replication, anonymous package and exploratory S29. Keep the Doc45 plan for provenance.
- V13 preserves the XFUND roster, sources and prospective design. The design alone establishes no external result.

## Restore without overwriting current work

```sh
git fetch origin main
git worktree add --detach ../ekyc-before-cleanup af8b2b39e7555bce0d84e9d119774cb247f3a0f4
```

To recover one branch locally, run `git branch recovered-v13 b57616134bd581c8f4ac63b3feb4ee009a3b3371` or use another recorded research SHA.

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

[Original workflows](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/af8b2b39e7555bce0d84e9d119774cb247f3a0f4/.github/workflows) include v8–v11 builds tied to the archived manuscript paths. The 33 duplicate audit files and build receipts formerly under ref/history match the original paths in the merged snapshot byte for byte. Recover that directory from commit `93ff9d40e53370f4166796c735fb488ae6f7a431`. Historical paths in receipts refer to the original checkout.

## Artifact integrity

The following SHA-256 digests cover all ten ZIP files on main immediately before the branch cleanup. From the repository root, verify with `sed -n '/^[0-9a-f]\{64\}  /p' ref/README.md | sha256sum -c -`.

```
e05f740db5c71a00354650a8eb492aa9a0fa8d48c878dc98ab44c9f4df0f5d88  replication/EASE2027_RENE_v5_author_source.zip
64e3c76eec2abad0a430fed929ea7a27f38d952cf64b4c5a91ab20c0e49a06d9  replication/ease2027_rene_artifact_v2.zip
0f1d22d56e5b5d5d603a95749022c437169f3f522f2efdbfbcb8aa9cc32c6c81  research/evidence_contract/rene_acceptance_strengthening/artifact/reviewer_artifact_v8.zip
5195eb63fff9d4ffb135efb875bd8c15d7f3f301da872a046861c84d5033356d  research/evidence_contract/rene_v10/artifact/reviewer_artifact_v10.zip
baba0989c9a09a95df9529af4103a91027a376b83599dfe801659e11cb93afba  research/evidence_contract/rene_v11/artifact/reviewer_artifact_v11.zip
24715a93b1bce10fae5d6dba4967698337d1a2f95bb58a3388679dc7a678d6d2  research/evidence_contract/rene_v11/local/Desktop11.zip
f36605c09f9f7b62643343781fabb72bc15b0c93147a67bafcbfa2e910895e80  research/evidence_contract/rene_v12/artifact/anonymous_supplement.zip
009ba8bb7e8b19a572f4c4737e944bab7beb8c458e4ea41b2c4c83d8fa4c4bd5  research/evidence_contract/rene_v12/artifact/reviewer_artifact_v12.zip
49b586009bc45abacae9f11e886261838c8342b5dfae2b22d59648724d17824b  research/evidence_contract/rene_v12/local/Desktop12.zip
da078780ee77075279d9045b8ba2cebfeb41acb6c159fb10f6be987c0fdfda1f  research/evidence_contract/rene_v9/reproducibility/reviewer_artifact_v9.zip
```

## Evidence to retain

- Historical reviewer notes and handoffs under research are inputs to archived checksum manifests. Keep them with the protocols when restoring experiments. The individual v10 through v13 branch names can be recreated from the table above.


- Preserve reviewer_artifact_v8 through v12, replication and research/evidence_contract together. Older scripts may require the full historical checkout.
- V10 covers evidence recovery. V11 records the empirical audit. V12 includes the locked replication, anonymous package and exploratory S29. Keep the Doc45 plan for provenance.
- V13 preserves the XFUND roster, sources and prospective design. The design alone establishes no external result.

## Restore without overwriting current work

```sh
git fetch origin main
git worktree add --detach ../ekyc-before-cleanup af8b2b39e7555bce0d84e9d119774cb247f3a0f4
```

To recover one branch locally, run `git branch recovered-v13 b57616134bd581c8f4ac63b3feb4ee009a3b3371` or use another recorded research SHA.

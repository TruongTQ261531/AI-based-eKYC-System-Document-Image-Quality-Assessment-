# Recovery index

The [last complete author checkout](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/db0495d84c40552dd532087a823d72fca1bbd576) preserves the source trees, old papers, evidence, protocols and CI configuration as they stood before this cleanup. The current [paper](../manuscript_v13/Ekyc.pdf), [supplement](../manuscript_v13/supplementary/supplementary_results_ekyc.pdf) and [v13 reviewer ZIP](../research/evidence_contract/rene_v13/artifact/reviewer_artifact_v13.zip) retain their original paths. The [previous reviewer archive and PDFs](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/167f362623fb78d600b73b0b741e96d8d22d81af) remain recoverable by commit.

## Restore an earlier checkout

Run from a full clone. This creates a separate directory and leaves the current checkout untouched.

~~~sh
git fetch origin main
git worktree add --detach ../ekyc-author-db0495d db0495d84c40552dd532087a823d72fca1bbd576
~~~

| Material | Where to recover it |
| --- | --- |
| v12 paper, experiments and original packaging tools | [v12 paper](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/db0495d84c40552dd532087a823d72fca1bbd576/manuscript_v12) and [evidence](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/db0495d84c40552dd532087a823d72fca1bbd576/research/evidence_contract/rene_v12) |
| Earlier manuscripts and branch records | [Merged snapshot](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/af8b2b39e7555bce0d84e9d119774cb247f3a0f4) and [earlier index](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/blob/db0495d84c40552dd532087a823d72fca1bbd576/ref/README.md) |
| Source data preparation and historical test inputs | [Research tree](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/db0495d84c40552dd532087a823d72fca1bbd576/research) and [replication files](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/db0495d84c40552dd532087a823d72fca1bbd576/replication) |
| Application feasibility work | [Separate branch](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/research/application-algorithm-feasibility) |

| Branch at consolidation | Commit |
| --- | --- |
| main | [c2eca0f76cc9eb2aeb23c158a545b0ac8607d2de](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/c2eca0f76cc9eb2aeb23c158a545b0ac8607d2de) |
| research/application-algorithm-feasibility | [0601ac242cf8cc0b040087b13440ce3ed3289f5e](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/0601ac242cf8cc0b040087b13440ce3ed3289f5e) |
| research/rene-v10-evidence-recovery | [ac07e29b31dc11b04aa36e81acff2e5dcb8b4746](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/ac07e29b31dc11b04aa36e81acff2e5dcb8b4746) |
| research/rene-v11-empirical-audit | [b362e0d7f600b388859de88a93d8e8492612e9df](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/b362e0d7f600b388859de88a93d8e8492612e9df) |
| research/rene-v12-locked-replication | [d22a15c2ad1013475df87f37679cc2040d5bca55](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/d22a15c2ad1013475df87f37679cc2040d5bca55) |
| research/rene-v13-external-power | [b57616134bd581c8f4ac63b3feb4ee009a3b3371](https://github.com/TruongTQ261531/AI-based-eKYC-System-Document-Image-Quality-Assessment-/tree/b57616134bd581c8f4ac63b3feb4ee009a3b3371) |

## Archive integrity

These digests identify all 11 preserved archives. The v13 reviewer ZIP is the current distribution. Older archives support replication and recovery. Author and desktop archives are private-workflow tools and must stay out of the review submission.

From the repository root, run the following check.

~~~sh
sed -n '/^[0-9a-f]\{64\}  /p' ref/README.md | sha256sum -c --strict
~~~

~~~text
e05f740db5c71a00354650a8eb492aa9a0fa8d48c878dc98ab44c9f4df0f5d88  replication/EASE2027_RENE_v5_author_source.zip
64e3c76eec2abad0a430fed929ea7a27f38d952cf64b4c5a91ab20c0e49a06d9  replication/ease2027_rene_artifact_v2.zip
0f1d22d56e5b5d5d603a95749022c437169f3f522f2efdbfbcb8aa9cc32c6c81  research/evidence_contract/rene_acceptance_strengthening/artifact/reviewer_artifact_v8.zip
5195eb63fff9d4ffb135efb875bd8c15d7f3f301da872a046861c84d5033356d  research/evidence_contract/rene_v10/artifact/reviewer_artifact_v10.zip
baba0989c9a09a95df9529af4103a91027a376b83599dfe801659e11cb93afba  research/evidence_contract/rene_v11/artifact/reviewer_artifact_v11.zip
24715a93b1bce10fae5d6dba4967698337d1a2f95bb58a3388679dc7a678d6d2  research/evidence_contract/rene_v11/local/Desktop11.zip
f36605c09f9f7b62643343781fabb72bc15b0c93147a67bafcbfa2e910895e80  research/evidence_contract/rene_v12/artifact/anonymous_supplement.zip
009ba8bb7e8b19a572f4c4737e944bab7beb8c458e4ea41b2c4c83d8fa4c4bd5  research/evidence_contract/rene_v12/artifact/reviewer_artifact_v12.zip
49b586009bc45abacae9f11e886261838c8342b5dfae2b22d59648724d17824b  research/evidence_contract/rene_v12/local/Desktop12.zip
6e2282479d73db051c8796419033952f8fdb2e4f9f308147e11a6bf235117fa5  research/evidence_contract/rene_v13/artifact/reviewer_artifact_v13.zip
da078780ee77075279d9045b8ba2cebfeb41acb6c159fb10f6be987c0fdfda1f  research/evidence_contract/rene_v9/reproducibility/reviewer_artifact_v9.zip
~~~

## Build dependencies

The v13 analysis still imports the selected v11 and v12 measurements, OCR helpers and locked inputs on main. The optional evaluator supports offline fixture tests. The four archived documents and launcher inputs are hash-checked when packaging. A full clone can recover them from the pinned commit if the ZIP is absent. Rebuild historical versions in their own worktrees.

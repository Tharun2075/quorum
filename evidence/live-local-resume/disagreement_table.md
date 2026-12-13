# Per-Call Miner Disagreement Table

- Total calls: `10` | Split/retried calls: `5` (`50.0%`) | Mean agreement: `0.795` | Fallbacks: `0` | Timeouts: `0`

| Call | Claim | Cluster | Score | Retried | Status | Approval | Request IDs | Notes |
|---:|---|---|---:|---|---|---|---|---|
| 1 | `cluster-providers_and_llm` | `providers_and_llm` | 0.96 | no | **VERIFIED** | `not_needed` | `chatcmpl-de68b239-8b68-4a3c-bec1-a8e337009550, chatcmpl-031cfb15-e2af-45f8-935c-b000a0d47cf6, chatcmpl-09b4a8b5-9a72-4cdb-926d-542c6398002f` | consensus agreed |
| 2 | `cluster-cli_and_doctor` | `cli_and_doctor` | 0.96 | no | **VERIFIED** | `not_needed` | `chatcmpl-2cc30ff8-4438-4b80-81a9-c06e8adc40ee, chatcmpl-89d14745-fa25-4ca2-b366-6a6f731c5c50, chatcmpl-4813c5d8-edbe-4f29-be8e-3ac60c393285` | consensus agreed |
| 3 | `cluster-config_and_storage` | `config_and_storage` | 0.97 | no | **VERIFIED** | `not_needed` | `chatcmpl-0b337b32-1a85-49c1-a3aa-0bb9464c9d00, chatcmpl-94574fda-d9ef-4702-a053-6c27aa956bfb, chatcmpl-874ba66b-2d65-400f-80ff-97595f6ec09a` | consensus agreed |
| 4 | `cluster-tools_and_security` | `tools_and_security` | 0.97 | no | **VERIFIED** | `not_needed` | `chatcmpl-0f967115-c59e-4400-961b-8a4ec7d95f9f, chatcmpl-0d5e39b0-3194-4dc1-88bd-5fc5e75a8e38, chatcmpl-c0421023-53bf-4f1b-96ea-f019452087d8` | consensus agreed |
| 5 | `cluster-memory_and_runtime` | `memory_and_runtime` | 0.62 | yes | **UNVERIFIED** | `deny` | `chatcmpl-da076049-ded2-480b-a9e6-a83d55ffcdfa, chatcmpl-d3bb07e6-1147-404c-b305-cb1afcfcfacd, chatcmpl-5e63f285-003f-4ea3-baac-497ba5d826a8` | miner decision split (score=0.62 < threshold=0.67; majority label=memory_and_runtime; diss |
| 6 | `cluster-docs_and_dx` | `docs_and_dx` | 0.66 | yes | **UNVERIFIED** | `deny` | `chatcmpl-9776fca4-f991-4814-b018-4d617c4259eb, chatcmpl-d66ee3e8-f6af-4c03-ac02-d31aad2668bf, chatcmpl-42c3b0ef-6af8-4549-b2b8-de14890a3743` | miner decision split (score=0.66 < threshold=0.67; majority label=docs_and_dx; dissenting= |
| 7 | `issue-1141` | `providers_and_llm` | 0.58 | yes | **UNVERIFIED** | `deny` | `chatcmpl-fed2818d-7b93-444b-8ed8-bac60ea6b174, chatcmpl-ef7b174b-92f1-4c12-898d-f2d1b1b3ca82, chatcmpl-a6a0feef-c453-4cb8-9718-6dcd59c181c6` | miner decision split (score=0.58 < threshold=0.67; majority label=tools_and_security; diss |
| 8 | `issue-1133` | `providers_and_llm` | 0.97 | no | **VERIFIED** | `not_needed` | `chatcmpl-899e1228-93f7-4f47-bd3f-e0831ba0fd47, chatcmpl-86790c8d-9501-4788-aa53-31ebf1998803, chatcmpl-3cdb388c-1de5-4695-abb9-8a771770042d` | consensus agreed |
| 9 | `issue-1121` | `cli_and_doctor` | 0.67 | yes | **VERIFIED** | `not_needed` | `chatcmpl-d510306c-1be1-4394-b43d-93406c0196bf, chatcmpl-db8fae8d-9a66-4061-9df7-b0821fa50ef8, chatcmpl-ad7d34f7-9d6d-4504-9ad5-aaa10a9b9cd0` | consensus agreed |
| 10 | `issue-1103` | `cli_and_doctor` | 0.59 | yes | **UNVERIFIED** | `deny` | `chatcmpl-e088bcca-e379-4458-98d0-2bbf202e8102, chatcmpl-39a5549d-ca9b-4404-aadc-69c407df8d9b, chatcmpl-d883bf03-d939-4d05-9d43-1db1ef7c5b74` | miner decision split (score=0.59 < threshold=0.67; majority label=config_and_storage; diss |

# Per-Call Miner Disagreement Table

- Total calls: `10` | Split/retried calls: `4` (`40.0%`) | Mean agreement: `0.776` | Fallbacks: `0` | Timeouts: `0`

| Call | Claim | Cluster | Score | Retried | Status | Approval | Request IDs | Notes |
|---:|---|---|---:|---|---|---|---|---|
| 1 | `cluster-providers_and_llm` | `providers_and_llm` | 0.79 | no | **VERIFIED** | `not_needed` | `chatcmpl-bc5fa79a-48e3-4393-9d5f-cc4d9c6eb7e2, chatcmpl-2b05a954-cc05-4119-b2bd-ab1a7f84e9b6, chatcmpl-2a0c9b11-f2ea-4ede-8d4d-3c22ab95ebcb` | consensus agreed |
| 2 | `cluster-cli_and_doctor` | `cli_and_doctor` | 0.65 | yes | **OVERRIDDEN** | `allow_once` | `chatcmpl-24704f37-6a2b-4970-809b-7ce9f2fcbc55, chatcmpl-2d9d9c34-6679-49ed-902a-4d81c316b879, chatcmpl-e4a37dba-142a-4737-9558-84701bce7117` | miner decision split (score=0.65 < threshold=0.67; majority label=cli_and_doctor; dissenti |
| 3 | `cluster-config_and_storage` | `config_and_storage` | 0.96 | no | **VERIFIED** | `not_needed` | `chatcmpl-78ee2ccd-d154-4bc5-a4bb-d7632abc4942, chatcmpl-9d634627-7122-4b28-9f6e-a7edf5a731bb, chatcmpl-cabe352b-19d8-49c8-b2dc-3652f4fb3b48` | consensus agreed |
| 4 | `cluster-tools_and_security` | `tools_and_security` | 0.96 | no | **VERIFIED** | `not_needed` | `chatcmpl-f4d8f212-d72b-4714-b193-529b15b301aa, chatcmpl-6a673360-b251-4d16-8783-2a5023a6ee5e, chatcmpl-0a48f1aa-6923-4568-a6d2-f8843a697bc1` | consensus agreed |
| 5 | `cluster-memory_and_runtime` | `memory_and_runtime` | 0.70 | yes | **VERIFIED** | `not_needed` | `chatcmpl-47235c51-715b-43fa-a87a-8a57f6626761, chatcmpl-f3fbb37d-05cc-4b6f-bcac-7b504132dbbe, chatcmpl-c57eff2f-70f0-41e4-bb33-56a2a529e60e` | consensus agreed |
| 6 | `cluster-docs_and_dx` | `docs_and_dx` | 0.97 | no | **VERIFIED** | `not_needed` | `chatcmpl-04af6187-4305-42d8-9ff3-28238f644683, chatcmpl-8d5e7a8e-d95e-49d9-b804-bdbafbb9eab7, chatcmpl-1779bb29-d55f-46d3-9c75-46425865aa47` | consensus agreed |
| 7 | `issue-1141` | `providers_and_llm` | 0.20 | yes | **OVERRIDDEN** | `allow_once` | `chatcmpl-ad28d6ff-dee2-498e-9021-fbbd75a22ddf, chatcmpl-cc675a6b-9bbe-42b9-b2bb-9bc7ebd9f280-split, chatcmpl-aa9cd331-dba0-48be-be65-a223f1c5f6e8-split` | miner decision split (score=0.20 < threshold=0.67; majority label=tools_and_security; diss |
| 8 | `issue-1133` | `providers_and_llm` | 0.97 | no | **VERIFIED** | `not_needed` | `chatcmpl-f6903437-4904-45c5-bec2-2d8e88f4e276, chatcmpl-000a1415-3636-4df7-abeb-b4ff400e67de, chatcmpl-66777a6d-f7c6-4327-ab78-8ee0e7c6d6d8` | consensus agreed |
| 9 | `issue-1121` | `cli_and_doctor` | 0.99 | no | **VERIFIED** | `not_needed` | `chatcmpl-175772ab-a90f-4e42-9190-5be702e989b8, chatcmpl-bfdf83f7-7d55-465b-95a1-99ebe9cdcc58, chatcmpl-027a853d-8199-444d-9b22-dc18a1ef5942` | consensus agreed |
| 10 | `issue-1103` | `cli_and_doctor` | 0.58 | yes | **OVERRIDDEN** | `allow_once` | `chatcmpl-a11a10cf-f7bf-46d4-aa58-3228616a5d7b, chatcmpl-55a34fde-d170-4025-9dd8-fd5494bc8215, chatcmpl-cf47ff1e-a579-4f64-b343-6cda0b055488` | miner decision split (score=0.58 < threshold=0.67; majority label=config_and_storage; diss |

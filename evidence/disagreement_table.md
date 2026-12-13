# Per-Call Miner Disagreement Table

- Total calls: `10` | Split/retried calls: `4` (`40.0%`) | Mean agreement: `0.782` | Fallbacks: `0` | Timeouts: `0`

| Call | Claim | Cluster | Score | Retried | Status | Approval | Request IDs | Notes |
|---:|---|---|---:|---|---|---|---|---|
| 1 | `cluster-providers_and_llm` | `providers_and_llm` | 0.96 | no | **VERIFIED** | `not_needed` | `chatcmpl-ce36c7b4-ac75-4f2d-a2b4-415cfbf300a5, chatcmpl-ba661649-2851-4a91-aed8-9a4de0715758, chatcmpl-a7072587-c94e-41f0-8802-0aa6af203835` | consensus agreed |
| 2 | `cluster-cli_and_doctor` | `cli_and_doctor` | 0.96 | no | **VERIFIED** | `not_needed` | `chatcmpl-c2af232a-2806-4969-bba8-f189f4eb8ec6, chatcmpl-2e12b478-b09a-4cd4-9ed7-17b4cad5ccd0, chatcmpl-28f291c7-2142-42b5-8fc1-91b35100b63b` | consensus agreed |
| 3 | `cluster-config_and_storage` | `config_and_storage` | 0.65 | yes | **UNVERIFIED** | `deny` | `chatcmpl-10ca6974-4949-4c52-9547-82b92ecf639d, chatcmpl-72ac9bbe-2753-4462-bd80-4be028a0a3c5, chatcmpl-d1171a6f-7eba-4630-9e1b-f757116cfb09` | miner decision split (score=0.65 < threshold=0.67; majority label=config_and_storage; diss |
| 4 | `cluster-tools_and_security` | `tools_and_security` | 0.63 | yes | **UNVERIFIED** | `deny` | `chatcmpl-422dc4db-1b27-439e-9002-3391aa7b18e0, chatcmpl-beb5094a-cf74-4abb-9e40-fd56dfc0092a, chatcmpl-00224c06-8484-4332-92a6-192f6fffcf4e` | miner decision split (score=0.63 < threshold=0.67; majority label=tools_and_security; diss |
| 5 | `cluster-memory_and_runtime` | `memory_and_runtime` | 0.95 | no | **VERIFIED** | `not_needed` | `chatcmpl-c668fc75-8ece-4eb7-bb62-05736b638820, chatcmpl-26bd3702-969f-40ef-a8ff-93079e3e5155, chatcmpl-b7000ff4-6f68-45cc-8750-99707dde87b6` | consensus agreed |
| 6 | `cluster-ci_and_release` | `ci_and_release` | 0.95 | no | **VERIFIED** | `not_needed` | `chatcmpl-34bffefb-50dd-46f2-b40d-3899f23a1235, chatcmpl-ed5643f3-a138-48eb-91d6-9f042d56fe95, chatcmpl-2803b04e-3fef-4fb0-8544-58aeeedc0a9a` | consensus agreed |
| 7 | `cluster-docs_and_dx` | `docs_and_dx` | 0.20 | yes | **UNVERIFIED** | `deny` | `chatcmpl-c1207215-d53c-4e34-b79c-e83805cb61d7, chatcmpl-018ff3ad-b4e6-4479-bdb3-8c8cca435b0f-split, chatcmpl-71d56aac-1413-4e72-845d-771c678274c3-split` | miner decision split (score=0.20 < threshold=0.67; majority label=docs_and_dx; dissenting= |
| 8 | `issue-1087` | `providers_and_llm` | 0.97 | no | **VERIFIED** | `not_needed` | `chatcmpl-9752773e-8bcc-421b-a37f-dbc2d48cb06d, chatcmpl-c02dd47d-874c-4427-a811-42a02df2a611, chatcmpl-5dfb9186-5119-486d-bebd-42df485e1f99` | consensus agreed |
| 9 | `issue-1081` | `providers_and_llm` | 0.97 | no | **VERIFIED** | `not_needed` | `chatcmpl-61ad153f-de0b-427f-a0cb-a8a7964a204b, chatcmpl-ac04e8c6-853c-452f-9510-1638a1e43e93, chatcmpl-d09b40b5-fc4c-4aa7-8cbe-0e89933a0c2d` | consensus agreed |
| 10 | `issue-1074` | `providers_and_llm` | 0.57 | yes | **UNVERIFIED** | `deny` | `chatcmpl-2d696395-24a5-4960-9970-9c1a10ce2655, chatcmpl-e93d3a6b-0086-4fd7-b723-6ae1921d914f, chatcmpl-ceb67e24-bc02-451b-a868-b0725264976a` | miner decision split (score=0.57 < threshold=0.67; majority label=providers_and_llm; disse |

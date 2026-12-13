# Per-Call Miner Disagreement Table

- Total calls: `10` | Split/retried calls: `4` (`40.0%`) | Mean agreement: `0.795` | Fallbacks: `0` | Timeouts: `0`

| Call | Claim | Cluster | Score | Retried | Status | Approval | Request IDs | Notes |
|---:|---|---|---:|---|---|---|---|---|
| 1 | `cluster-providers_and_llm` | `providers_and_llm` | 0.79 | no | **VERIFIED** | `not_needed` | `chatcmpl-dd8064fc-347b-402c-951a-4d3777ebf971, chatcmpl-04e33e06-378c-4a04-8624-251139bf5dd4, chatcmpl-18fd0770-b719-423f-a3cf-15df6115916e` | consensus agreed |
| 2 | `cluster-cli_and_doctor` | `cli_and_doctor` | 0.66 | yes | **UNVERIFIED** | `deny` | `chatcmpl-e0a3bb30-96c9-4bf6-a652-2a263fa39549, chatcmpl-86df5b01-4a90-4ff1-a58b-3b0a84a71a40, chatcmpl-dbf70283-7508-4dc6-95b7-b772d75effa6` | miner decision split (score=0.66 < threshold=0.67; majority label=cli_and_doctor; dissenti |
| 3 | `cluster-config_and_storage` | `config_and_storage` | 0.96 | no | **VERIFIED** | `not_needed` | `chatcmpl-e01a2f16-6603-4fc0-9100-0b14880aac57, chatcmpl-bd82fae3-45f0-4b7e-8560-3eed95f8e491, chatcmpl-2acf98ef-7297-4759-be96-c399b2643157` | consensus agreed |
| 4 | `cluster-tools_and_security` | `tools_and_security` | 0.97 | no | **VERIFIED** | `not_needed` | `chatcmpl-2fb99c3c-fdfe-4036-8c26-7429b7bdd1ef, chatcmpl-8fbbca16-a7f5-4807-863e-16431b72bc84, chatcmpl-f1d729a2-8142-4426-9094-de5f27b934af` | consensus agreed |
| 5 | `cluster-memory_and_runtime` | `memory_and_runtime` | 0.85 | yes | **UNVERIFIED** | `deny` | `chatcmpl-3ded5f8e-e312-42e8-9aec-25fe855e4b71, chatcmpl-a90b6586-dffd-46d7-884c-12638d5a9932, chatcmpl-3cbb7e67-30c8-4abd-a151-06d5de0e0cb3` | issue-ID set mismatch: local-standin-m2 cited [1134, 1138] vs [1134, 1138, 1147]; local-st |
| 6 | `cluster-docs_and_dx` | `docs_and_dx` | 0.97 | no | **VERIFIED** | `not_needed` | `chatcmpl-8c23af86-e973-461e-81b7-2c6af2f9b660, chatcmpl-097f9e44-e964-43d7-891a-deec66bcf9f8, chatcmpl-0d360949-5376-4515-95c6-dd83c67b16b1` | consensus agreed |
| 7 | `issue-1141` | `providers_and_llm` | 0.20 | yes | **UNVERIFIED** | `deny` | `chatcmpl-1e3fd65b-4ce2-4b33-bd0e-e11d22b060b1, chatcmpl-3129172c-eb6e-4132-82db-dac5a6e6b6c1-split, chatcmpl-9f597701-f964-41ee-8ad7-a82cf5e42ebc-split` | miner decision split (score=0.20 < threshold=0.67; majority label=tools_and_security; diss |
| 8 | `issue-1133` | `providers_and_llm` | 0.97 | no | **VERIFIED** | `not_needed` | `chatcmpl-3cbb5d7b-09ad-4485-b3c6-fbe91cd97a66, chatcmpl-1265c6c4-7387-41c1-9588-0fa02928c601, chatcmpl-0bbc6efb-1399-4bd1-bfe8-440ee14fad5a` | consensus agreed |
| 9 | `issue-1121` | `cli_and_doctor` | 0.99 | no | **VERIFIED** | `not_needed` | `chatcmpl-b1295a18-24c0-4e5f-8c36-b25d6517e454, chatcmpl-d392134e-3fca-4adf-909d-66ec073df05d, chatcmpl-997990a3-aa5b-480c-b05d-f19e068daec7` | consensus agreed |
| 10 | `issue-1103` | `cli_and_doctor` | 0.60 | yes | **UNVERIFIED** | `deny` | `chatcmpl-54c0b1fe-dd09-4fe1-a985-d278418d0bd4, chatcmpl-ef442d6c-257a-4789-8a24-1008ae3c0123, chatcmpl-4241f1c1-c1eb-4775-bd21-fd87ed348c7d` | miner decision split (score=0.60 < threshold=0.67; majority label=config_and_storage; diss |

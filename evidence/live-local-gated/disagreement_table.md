# Per-Call Miner Disagreement Table

- Total calls: `6` | Split/retried calls: `2` (`33.3%`) | Mean agreement: `0.856` | Fallbacks: `0` | Timeouts: `0`

| Call | Claim | Cluster | Score | Retried | Status | Approval | Request IDs | Notes |
|---:|---|---|---:|---|---|---|---|---|
| 1 | `cluster-providers_and_llm` | `providers_and_llm` | 0.97 | no | **VERIFIED** | `not_needed` | `chatcmpl-4040a2ff-eb93-4fd4-b6f7-03533d5a63af, chatcmpl-d7842d71-27e5-4f18-bc01-a0909ae81c00, chatcmpl-84cd773f-2651-4944-91e0-fb13f9f95c2b` | consensus agreed |
| 2 | `cluster-cli_and_doctor` | `cli_and_doctor` | 0.96 | no | **VERIFIED** | `not_needed` | `chatcmpl-08d78f64-9187-4c15-a235-49c49ee70df6, chatcmpl-8934dd3c-a370-4b39-9a4c-2750a6823bb3, chatcmpl-99202eab-699f-4897-9068-b667626140bf` | consensus agreed |
| 3 | `cluster-config_and_storage` | `config_and_storage` | 0.97 | no | **VERIFIED** | `not_needed` | `chatcmpl-f98dc50f-19f5-4ed7-93b6-2ded6e2619a1, chatcmpl-81643ccb-bc74-4a81-be03-9340040a4957, chatcmpl-81e7fe16-9a76-460b-b207-d0b48fca9f07` | consensus agreed |
| 4 | `cluster-tools_and_security` | `tools_and_security` | 0.96 | no | **VERIFIED** | `not_needed` | `chatcmpl-9060aaa6-4f1d-4162-9a75-6a1da4814810, chatcmpl-47d1b8fa-db74-44fb-beb0-38aee2e16b30, chatcmpl-d568891e-58cd-41b3-99bb-0ca802b10156` | consensus agreed |
| 5 | `cluster-memory_and_runtime` | `memory_and_runtime` | 0.62 | yes | **UNVERIFIED** | `deny` | `chatcmpl-a97f52b1-f66a-4ffb-906a-840be0630c56, chatcmpl-f2641aa9-5143-422c-9811-21fe1bf1caf5, chatcmpl-b2a5e6fc-2989-4233-aeb4-945028b36136` | miner decision split (score=0.62 < threshold=0.67; majority label=memory_and_runtime; diss |
| 6 | `cluster-docs_and_dx` | `docs_and_dx` | 0.66 | yes | **UNVERIFIED** | `deny` | `chatcmpl-b8d43b79-d39a-4bfe-829b-79030f9a6254, chatcmpl-e59435ad-d74d-4202-bb97-182e12bdb3d6, chatcmpl-1812862d-18dd-47b2-9712-8c366827a0ca` | miner decision split (score=0.66 < threshold=0.67; majority label=docs_and_dx; dissenting= |

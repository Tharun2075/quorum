# Per-Call Miner Disagreement Table

- Total calls: `10` | Split/retried calls: `1` (`10.0%`) | Mean agreement: `0.880` | Fallbacks: `0` | Timeouts: `0`

| Call | Claim | Cluster | Score | Retried | Status | Approval | Request IDs | Notes |
|---:|---|---|---:|---|---|---|---|---|
| 1 | `cluster-providers_and_llm` | `providers_and_llm` | 0.79 | no | **VERIFIED** | `not_needed` | `chatcmpl-cfcef72b-2100-43ae-b440-b602ace56b82, chatcmpl-a00b9e5e-c0fa-4e8d-a82c-3afebee4c8b2, chatcmpl-aadfe372-d60f-4fca-add1-5c5e328ff992` | consensus agreed |
| 2 | `cluster-providers_and_llm-2` | `providers_and_llm` | 1.00 | no | **VERIFIED** | `not_needed` | `chatcmpl-7dbd5df8-d1ca-4c85-ae0c-a2a07a444b99, chatcmpl-5f2f143c-a5c1-4d3f-97e3-23780e7ed40a, chatcmpl-59f68877-78cb-4191-977f-b5a48d424f61` | consensus agreed |
| 3 | `cluster-cli_and_doctor` | `cli_and_doctor` | 0.98 | no | **VERIFIED** | `not_needed` | `chatcmpl-8e9bd3ab-a2a2-4cc4-975d-cfdc699ee091, chatcmpl-3eaf70ca-56bd-4d8d-a2ed-90117e744136, chatcmpl-ae955f02-924b-4551-af3b-a333601afab6` | consensus agreed |
| 4 | `cluster-config_and_storage` | `config_and_storage` | 0.97 | no | **VERIFIED** | `not_needed` | `chatcmpl-b6868f2e-65a7-478b-8b44-89af062ff11a, chatcmpl-7f069bc1-0d6a-4549-831b-2e8e5632ef02, chatcmpl-d2f7e7fb-94f3-4228-b79d-309547457083` | consensus agreed |
| 5 | `cluster-tools_and_security` | `tools_and_security` | 0.96 | no | **VERIFIED** | `not_needed` | `chatcmpl-a285f00f-a1fe-44d3-b58e-52037ab7be54, chatcmpl-0ee6e652-31b9-4d2d-bb2d-1c073cf7e274, chatcmpl-8f449ddc-faf9-42d4-825c-949eed396b92` | consensus agreed |
| 6 | `cluster-memory_and_runtime` | `memory_and_runtime` | 0.96 | no | **VERIFIED** | `not_needed` | `chatcmpl-7508cd5b-91e4-4ba7-8764-3388c03b1229, chatcmpl-56cbf7a4-e05b-43ef-9e51-c492577eeab9, chatcmpl-bad479a7-48f0-4b6b-9aaf-687373b3a223` | consensus agreed |
| 7 | `cluster-memory_and_runtime-2` | `memory_and_runtime` | 0.20 | yes | **UNVERIFIED** | `deny` | `chatcmpl-59f225af-08b7-4cfa-b6cc-580c72fc625a, chatcmpl-b6a7c244-16e5-4e8b-aeb4-04a01ff0be67-split, chatcmpl-73954738-f876-47d4-a3e2-69f26f986389-split` | miner decision split (score=0.20 < threshold=0.67; majority label=memory_and_runtime; diss |
| 8 | `cluster-memory_and_runtime-3` | `memory_and_runtime` | 0.98 | no | **VERIFIED** | `not_needed` | `chatcmpl-486b803a-6947-47d1-bda9-0e19705ac880, chatcmpl-66f2709a-a238-4a37-a8df-3da5c0eef902, chatcmpl-92f9c4de-f250-4cdf-8970-35c1e4ee59b0` | consensus agreed |
| 9 | `cluster-memory_and_runtime-4` | `memory_and_runtime` | 0.99 | no | **VERIFIED** | `not_needed` | `chatcmpl-b116677d-bc1d-42d8-b59e-6dccbc3b7de1, chatcmpl-26b71dc9-877c-496f-8f71-5e427a3cbe5d, chatcmpl-c2ba4dc4-0fed-45b2-bea4-3e2d5e191c01` | consensus agreed |
| 10 | `cluster-docs_and_dx` | `docs_and_dx` | 0.98 | no | **VERIFIED** | `not_needed` | `chatcmpl-2303f02c-28ea-4587-9bea-3591e731cdb4, chatcmpl-a5b89f26-6b10-4eb8-95f8-a3c821a79f3f, chatcmpl-152509ce-1c16-40ab-800f-1e5e87eb8ce4` | consensus agreed |

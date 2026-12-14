# Per-Call Miner Disagreement Table

- Total calls: `10` | Split/retried calls: `1` (`10.0%`) | Mean agreement: `0.876` | Fallbacks: `0` | Timeouts: `0`

| Call | Claim | Cluster | Score | Retried | Status | Approval | Request IDs | Notes |
|---:|---|---|---:|---|---|---|---|---|
| 1 | `cluster-providers_and_llm` | `providers_and_llm` | 0.75 | no | **VERIFIED** | `not_needed` | `chatcmpl-27db07d5-d0ee-4fd7-a7e6-b653b4a1a211, chatcmpl-97fd192d-a3fc-4341-89b7-7df5d5f78528, chatcmpl-d3d6d383-b4ea-479e-8e15-57af1a974eb7` | consensus agreed |
| 2 | `cluster-providers_and_llm-2` | `providers_and_llm` | 1.00 | no | **VERIFIED** | `not_needed` | `chatcmpl-89d3d2a8-721c-4395-98c9-4ce8bfcb2f82, chatcmpl-5fa93d0b-f4ac-4dac-8252-acd2ba0e327e, chatcmpl-86ecf718-5fb8-45c2-b9e9-b149da161251` | consensus agreed |
| 3 | `cluster-cli_and_doctor` | `cli_and_doctor` | 0.98 | no | **VERIFIED** | `not_needed` | `chatcmpl-bcaad5da-425e-40ff-abf0-3e977b95687b, chatcmpl-5f030bdf-fb32-4ad9-beac-62db006f4237, chatcmpl-2d2c3851-37bf-40d2-84cc-9779b4c24f4d` | consensus agreed |
| 4 | `cluster-config_and_storage` | `config_and_storage` | 0.97 | no | **VERIFIED** | `not_needed` | `chatcmpl-a9e11029-65c3-4417-98ce-67fced8c552c, chatcmpl-14ec7934-bde0-4034-9699-21668b156497, chatcmpl-615be0ff-adf2-43a8-b766-2c1f5ecf08a2` | consensus agreed |
| 5 | `cluster-tools_and_security` | `tools_and_security` | 0.96 | no | **VERIFIED** | `not_needed` | `chatcmpl-a075bfa1-3840-4a82-8953-c7de98e1023a, chatcmpl-fd65a26a-3544-4de4-b5b6-60fbb2af7beb, chatcmpl-2fb482cd-e784-40d3-9030-f1c4777b3d53` | consensus agreed |
| 6 | `cluster-memory_and_runtime` | `memory_and_runtime` | 0.96 | no | **VERIFIED** | `not_needed` | `chatcmpl-c1d70b7e-ad98-43fa-8aef-58740a5863bf, chatcmpl-cb025571-b3ed-418b-877e-8f8e7b057bf9, chatcmpl-b1115f39-ff77-49bd-aa7c-8b1561e06d51` | consensus agreed |
| 7 | `cluster-memory_and_runtime-2` | `memory_and_runtime` | 0.20 | yes | **OVERRIDDEN** | `allow_once` | `chatcmpl-8b4cd974-3e20-4ef4-9b47-c972d799b0e9, chatcmpl-9d7caa64-2ae0-43e7-8ca8-3f5c5439e22a-split, chatcmpl-0c4af632-0b32-45d6-943c-ddb16065f5cc-split` | miner decision split (score=0.20 < threshold=0.67; majority label=memory_and_runtime; diss |
| 8 | `cluster-memory_and_runtime-3` | `memory_and_runtime` | 0.98 | no | **VERIFIED** | `not_needed` | `chatcmpl-f050f6e3-dd26-4230-b1df-e9f3cd9c8efb, chatcmpl-1fd2a255-3a05-495d-b771-f5c5c8e4ce22, chatcmpl-a78d90ed-3929-4872-9aa6-21ba94dc9122` | consensus agreed |
| 9 | `cluster-memory_and_runtime-4` | `memory_and_runtime` | 0.99 | no | **VERIFIED** | `not_needed` | `chatcmpl-3db10396-4aef-4ca1-96fe-336e0c0d03d6, chatcmpl-db8fc6c0-bdee-49fe-adb0-9437204c2a58, chatcmpl-35c3935a-bbd4-4669-b7be-d07c76e171d5` | consensus agreed |
| 10 | `cluster-docs_and_dx` | `docs_and_dx` | 0.98 | no | **VERIFIED** | `not_needed` | `chatcmpl-35d56726-a123-44ca-a2fe-61d505cb76c1, chatcmpl-1f7af40e-d03f-4ad6-a038-6382b12f0d7b, chatcmpl-8bc0dfb3-a57f-4825-8516-936ad73f6dbc` | consensus agreed |

# Per-Call Miner Disagreement Table

- Total calls: `10` | Split/retried calls: `2` (`20.0%`) | Mean agreement: `0.865` | Fallbacks: `0` | Timeouts: `0`

| Call | Claim | Cluster | Score | Retried | Status | Approval | Request IDs | Notes |
|---:|---|---|---:|---|---|---|---|---|
| 1 | `cluster-providers_and_llm` | `providers_and_llm` | 0.96 | no | **VERIFIED** | `not_needed` | `chatcmpl-3594dda2-9970-49c0-84ea-3dd394b0188e, chatcmpl-5e7409b0-b979-4c4b-894a-1d3a6a15ac94, chatcmpl-9de3df09-618e-4443-81cf-a0b341f43c4e` | consensus agreed |
| 2 | `cluster-cli_and_doctor` | `cli_and_doctor` | 1.00 | no | **VERIFIED** | `not_needed` | `chatcmpl-4d4acb2a-4a16-4270-a8a2-fbbcbae81603, chatcmpl-a2b20c5e-e466-40ff-a1de-2a113b1e40f9, chatcmpl-be409a05-f30b-4009-99bc-5b8e1dc4b218` | consensus agreed |
| 3 | `cluster-config_and_storage` | `config_and_storage` | 0.98 | no | **VERIFIED** | `not_needed` | `chatcmpl-abd2fc0e-b6a1-433f-bd02-15c4c86d17ed, chatcmpl-6d78bb98-93b0-4d3a-88e5-06209bbcfffb, chatcmpl-119df266-212a-423a-a3e1-b23ffa50bb65` | consensus agreed |
| 4 | `cluster-tools_and_security` | `tools_and_security` | 0.96 | no | **VERIFIED** | `not_needed` | `chatcmpl-3fa9961c-0355-4d9d-82ad-8208f768e173, chatcmpl-8c1aad99-558a-4318-bff3-cf2c4858c193, chatcmpl-f6406edb-6e28-4786-b0b0-544b0e6fa53f` | consensus agreed |
| 5 | `cluster-memory_and_runtime` | `memory_and_runtime` | 1.00 | no | **VERIFIED** | `not_needed` | `chatcmpl-08ed4cbe-2420-4ed2-9f96-7b786596f723, chatcmpl-40502d8a-1b1c-472b-b1ca-85016ed86e85, chatcmpl-972e701b-ee91-48e9-9eed-633a9794c98c` | consensus agreed |
| 6 | `cluster-ci_and_release` | `ci_and_release` | 1.00 | no | **VERIFIED** | `not_needed` | `chatcmpl-abfe0457-e6d6-4309-b5a3-00eea214a9b3, chatcmpl-9db1d722-d6d5-4654-8c1b-60215781311e, chatcmpl-c4ef1cda-6d8d-4862-ab71-bfa09ec9ac49` | consensus agreed |
| 7 | `cluster-docs_and_dx` | `docs_and_dx` | 0.20 | yes | **UNVERIFIED** | `deny` | `chatcmpl-8bcfc183-f588-4f50-9066-3ed57e2fa51c, chatcmpl-3f4e5b9e-0a63-401b-976a-27320a7f2e68-split, chatcmpl-5299c601-622e-4488-8ecb-6a202575de54-split` | miner decision split (score=0.20 < threshold=0.67; majority label=docs_and_dx; dissenting= |
| 8 | `issue-1087` | `providers_and_llm` | 0.97 | no | **VERIFIED** | `not_needed` | `chatcmpl-a36c350f-94d7-42b3-a8b2-2c4e3b08e220, chatcmpl-242bb3fe-cdcd-46cb-bdc9-8ad2683e51bc, chatcmpl-682dbef3-95b3-44b9-ab6f-160d0c8cbaff` | consensus agreed |
| 9 | `issue-1081` | `providers_and_llm` | 0.97 | no | **VERIFIED** | `not_needed` | `chatcmpl-f31179ab-fabb-44dc-b881-5d26aff15535, chatcmpl-b2768c82-c506-4d3c-b081-d3ee59a27c43, chatcmpl-23b16f78-dc26-4f36-8191-9701921e777c` | consensus agreed |
| 10 | `issue-1074` | `providers_and_llm` | 0.60 | yes | **UNVERIFIED** | `deny` | `chatcmpl-2dfea52b-18a5-46f3-ba96-34da17332563, chatcmpl-44e21f47-3cfb-4b69-811a-e0c9e52c048f, chatcmpl-f2f806a5-b176-4064-b7aa-c3b5157f80c1` | miner decision split (score=0.60 < threshold=0.67; majority label=providers_and_llm; disse |

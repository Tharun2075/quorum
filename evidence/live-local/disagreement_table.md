# Per-Call Miner Disagreement Table

- Total calls: `10` | Split/retried calls: `5` (`50.0%`) | Mean agreement: `0.793` | Fallbacks: `0` | Timeouts: `0`

| Call | Claim | Cluster | Score | Retried | Status | Approval | Request IDs | Notes |
|---:|---|---|---:|---|---|---|---|---|
| 1 | `cluster-providers_and_llm` | `providers_and_llm` | 0.96 | no | **VERIFIED** | `not_needed` | `chatcmpl-b38b1e81-42e3-4bff-a734-971bcdc3c092, chatcmpl-060462a9-72fc-4227-8b57-edc33bcb443e, chatcmpl-5e4c5cec-8fdc-4d91-b2a1-e8e79fffea05` | consensus agreed |
| 2 | `cluster-cli_and_doctor` | `cli_and_doctor` | 0.95 | no | **VERIFIED** | `not_needed` | `chatcmpl-715b4fb7-c218-40f5-ab2d-8a4043fff0b9, chatcmpl-2335d862-4a06-49bc-863e-f36e2b4adb99, chatcmpl-5d10c11e-5780-41d1-b614-a6b512553e72` | consensus agreed |
| 3 | `cluster-config_and_storage` | `config_and_storage` | 0.97 | no | **VERIFIED** | `not_needed` | `chatcmpl-dba68a63-5332-4831-8680-3cf6bf995b71, chatcmpl-7daad727-38bf-4b43-ae21-440bded1f528, chatcmpl-205a7395-dc0b-4390-9593-5dc4cb414c9d` | consensus agreed |
| 4 | `cluster-tools_and_security` | `tools_and_security` | 0.96 | no | **VERIFIED** | `not_needed` | `chatcmpl-70e1555a-dca1-4061-8222-4ad47953870f, chatcmpl-4330fcec-5310-42f4-95cb-686cd9e5a85b, chatcmpl-30481355-6cfe-4bdc-bf5a-f1c1dc8bd1e6` | consensus agreed |
| 5 | `cluster-memory_and_runtime` | `memory_and_runtime` | 0.62 | yes | **UNVERIFIED** | `deny` | `chatcmpl-7fc8bafe-4639-4216-9da2-173bf8d246aa, chatcmpl-2cd2ec3c-80af-41e6-92f7-fb069d5c9a4b, chatcmpl-126596ef-e172-4fda-8854-7bb41f49b13a` | miner decision split (score=0.62 < threshold=0.67; majority label=memory_and_runtime; diss |
| 6 | `cluster-docs_and_dx` | `docs_and_dx` | 0.66 | yes | **UNVERIFIED** | `deny` | `chatcmpl-6e098097-30e1-479f-9eb5-99cd0600dfda, chatcmpl-20da196f-d64f-4da5-b7fb-abe465d92217, chatcmpl-4de9205a-09c0-4ee7-8a0f-bfd742528752` | miner decision split (score=0.66 < threshold=0.67; majority label=docs_and_dx; dissenting= |
| 7 | `issue-1141` | `providers_and_llm` | 0.58 | yes | **UNVERIFIED** | `deny` | `chatcmpl-1b2066b5-5bac-45eb-8f35-17de5a8f0f2c, chatcmpl-c18ee29e-8557-4904-9680-b4bdbe4f9f53, chatcmpl-bd41055e-e471-47f9-bcd8-826e60906b6b` | miner decision split (score=0.58 < threshold=0.67; majority label=tools_and_security; diss |
| 8 | `issue-1133` | `providers_and_llm` | 0.97 | no | **VERIFIED** | `not_needed` | `chatcmpl-2b4dcd90-4e7e-43f8-8748-db459e5cf7f3, chatcmpl-d84d3aa2-dfb8-4121-b1b9-1cb55825b457, chatcmpl-d199b455-8f0b-4ea9-8f17-d379e089c70f` | consensus agreed |
| 9 | `issue-1121` | `cli_and_doctor` | 0.67 | yes | **VERIFIED** | `not_needed` | `chatcmpl-02b73aa1-fb4d-4290-b552-7320d3225113, chatcmpl-bf15f773-d4e7-41bb-a566-1144f7057881, chatcmpl-c3caefd2-bcfc-4f8f-9dcf-ae41bdd466a2` | consensus agreed |
| 10 | `issue-1103` | `cli_and_doctor` | 0.59 | yes | **UNVERIFIED** | `deny` | `chatcmpl-2ea1c741-7481-48bc-b467-f02405bcd009, chatcmpl-36fc0e54-b776-4c6e-b75e-e9bca4162d51, chatcmpl-1aa144e4-8643-49af-a1cb-0edc23b7cde8` | miner decision split (score=0.59 < threshold=0.67; majority label=config_and_storage; diss |

# Per-Call Miner Disagreement Table

- Total calls: `10` | Split/retried calls: `4` (`40.0%`) | Mean agreement: `0.672` | Fallbacks: `0` | Timeouts: `0`

| Call | Claim | Cluster | Score | Retried | Status | Approval | Request IDs | Notes |
|---:|---|---|---:|---|---|---|---|---|
| 1 | `cluster-providers_and_llm` | `providers_and_llm` | 0.69 | yes | **VERIFIED** | `not_needed` | `chatcmpl-757032db-5be7-4c75-8156-e795ee83c1cf, chatcmpl-f6b82e8f-92ac-449a-bd3a-f343e50e059d, chatcmpl-ec5dee80-f10f-4197-b88c-7b48dc1b5350` | consensus agreed |
| 2 | `cluster-cli_and_doctor` | `cli_and_doctor` | 0.76 | yes | **VERIFIED** | `not_needed` | `chatcmpl-64df93fc-312d-45c5-9a2b-319d1174e1d6, chatcmpl-bf79eebd-c79b-40cf-a5e8-209aae778d29, chatcmpl-d309b912-fb1c-4904-a878-82cc29b21b1b` | consensus agreed |
| 3 | `cluster-config_and_storage` | `config_and_storage` | 0.67 | no | **VERIFIED** | `not_needed` | `chatcmpl-f5556eea-fc24-46c1-9cc6-603afd9e26bd, chatcmpl-7233a721-eb46-4628-a31e-62162d5e9601, chatcmpl-6d5d41cd-6a03-406d-b704-0282b545cb1e` | consensus agreed |
| 4 | `cluster-tools_and_security` | `tools_and_security` | 0.34 | yes | **UNVERIFIED** | `deny` | `chatcmpl-8223efd1-57b5-4abb-8d70-19ef01696b60, chatcmpl-f391cdd5-2279-4b44-b8cc-49521ea5685d, chatcmpl-a8708381-f83b-428a-8459-acaa5cbc7375` | miner decision split (score=0.34 < threshold=0.67; majority label=tools_and_security; diss |
| 5 | `cluster-memory_and_runtime` | `memory_and_runtime` | 0.97 | no | **VERIFIED** | `not_needed` | `chatcmpl-9257e39e-dfc7-4ba0-8550-0c793d08b2fc, chatcmpl-c5604679-298f-42ec-b316-b2e11e221b01, chatcmpl-d697c754-1676-4a61-bdf1-ccd0d2f876ab` | consensus agreed |
| 6 | `cluster-ci_and_release` | `ci_and_release` | 0.74 | no | **VERIFIED** | `not_needed` | `chatcmpl-191b91ce-5de8-4fe0-8967-3b1914658b8c, chatcmpl-e2f2e3d4-40ad-4a68-88dd-2b715423be87, chatcmpl-590edc8d-dfe3-46ba-9e19-3bf9e7a1b0cc` | consensus agreed |
| 7 | `cluster-docs_and_dx` | `docs_and_dx` | 0.20 | yes | **UNVERIFIED** | `deny` | `chatcmpl-f2fb9485-a50c-4f56-be1e-f1810788d54f, chatcmpl-ccacae29-6d27-48a1-88e1-0c1875ab2042-split, chatcmpl-c2350622-0306-42b3-a522-8467fd4d595d-split` | miner decision split (score=0.20 < threshold=0.67; majority label=docs_and_dx; dissenting= |
| 8 | `issue-1087` | `providers_and_llm` | 0.80 | no | **VERIFIED** | `not_needed` | `chatcmpl-ffbd983a-5761-4267-b19b-a5629a06b3ac, chatcmpl-558cd766-6655-4c39-9716-6efe42e0fb8c, chatcmpl-3580bb62-8813-4dba-894d-731a5c8575c7` | consensus agreed |
| 9 | `issue-1081` | `providers_and_llm` | 0.76 | no | **VERIFIED** | `not_needed` | `chatcmpl-beae2492-b3df-42c6-9b18-fdf837c61fd4, chatcmpl-e01336b8-3f46-4b36-bfca-a27f02d2b26c, chatcmpl-90e13a0b-0038-4565-8acd-05284ce03490` | consensus agreed |
| 10 | `issue-1074` | `providers_and_llm` | 0.80 | no | **VERIFIED** | `not_needed` | `chatcmpl-c680b649-96c0-433f-a11f-623821f3cabf, chatcmpl-fcb38512-9023-41f4-8cd0-000414a1aa26, chatcmpl-bd339861-bf15-4d9c-9350-5ae823d877bd` | consensus agreed |

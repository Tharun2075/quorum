# Quorum Weekly Issue Digest: `openminion/openminion`

> **AI-generated issue digest; not professional, security, or legal advice. Verify critical claims against upstream source records.**

- **Session ID:** `quorum-2cb78dccb2`
- **Generated:** `2026-12-13T03:19:10.488935+00:00`
- **Counts:** `10` claims | `0` VERIFIED | `7` UNVERIFIED | `3` FALLBACK | `0` TIMEOUT
- **Miner Roster (5 distinct models):** `FALLBACK-m1` -> `FALLBACK:mlx-qwen2.5-vl-7b-instruct-8bit`, `FALLBACK-m2` -> `FALLBACK:mlx-community/gemma-4-e4b-it-8bit`, `FALLBACK-m2-injected` -> `FALLBACK:mlx-community/gemma-4-e4b-it-8bit`, `FALLBACK-m3` -> `FALLBACK:mlx-community/Qwen3-8B-4bit`, `portal-m1` -> `cortensor-portal/oss-20b`, `portal-m3` -> `cortensor-portal/gemma4`, `portal-m3-injected` -> `cortensor-portal/gemma4`
- **Cortensor Portal route:** `13` final votes answered by Portal models (api.cortensor.app, gw-… request ids below); `16` slot votes fell back to local open models and are stamped `FALLBACK`.
- **FALLBACK NOTICE:** Portal slot(s) fell back (portal qwen -> local fallback: portal model qwen timed out after 90s); claims with any FALLBACK vote are marked `FALLBACK`, never `VERIFIED`.
- **Recalled from OpenMinion MemoryBundle:** Prior session `quorum-f9e8feae7c` checked 10 claims (bundle items=1).

## Subagent Cluster Synthesis (parent turn -> `Handoff` `delegate_cluster_summary` -> `cluster_worker` / `IssueClusterSummary`)

### `memory_and_runtime` (issues `[1084, 1080, 1054, 1046]`, via `direct_fallback`)
- **Headline:** Memory and Runtime Issues
- **Key Theme:** Memory Management and Runtime Stability
- **Recommended Action:** Address memory leaks and runtime stability issues to ensure efficient and reliable system performance.

### `ci_and_release` (issues `[1077, 1052, 1051]`, via `direct_fallback`)
- **Headline:** Cluster ci_and_release: issues #1077, #1052, #1051
- **Key Theme:** CI/CD and Release Management
- **Recommended Action:** Address the issues to ensure smooth CI/CD and release processes.

## Maintainer Triage Matrix (Actionable Next Steps & Decisions)

| Cluster | Priority | Affected SDK Component | Issue Links | Concrete Next Action | Triage Disposition |
|---|---|---|---|---|---|
| `providers_and_llm` | **P1-High** | `openminion/modules/llm/providers/` | [#1087](https://github.com/openminion/openminion/issues/1087), [#1081](https://github.com/openminion/openminion/issues/1081), [#1074](https://github.com/openminion/openminion/issues/1074), [#1068](https://github.com/openminion/openminion/issues/1068) | (miner consensus) The providers_and_llm subsystem is affected by issues #1087, #1081, #1074, #1068, and #1050. | HOLD — miner vote split (score=0.59 < threshold=0.67; dissenting=portal-m3) (`UNVERIFIED`; human review required). |
| `cli_and_doctor` | **P1-High** | `openminion/cli/ & services/health/probes.py` | [#1103](https://github.com/openminion/openminion/issues/1103), [#1098](https://github.com/openminion/openminion/issues/1098), [#1097](https://github.com/openminion/openminion/issues/1097), [#1089](https://github.com/openminion/openminion/issues/1089) | (miner consensus) The **cli_and_doctor** subsystem is impacted by issues **#1103, #1098, #1097, #1089, and #1088**. | HOLD — miner vote split (score=0.56 < threshold=0.67; dissenting=portal-m3) (`UNVERIFIED`; human review required). |
| `config_and_storage` | **P1-High** | `openminion/base/config/ & storage/` | [#1075](https://github.com/openminion/openminion/issues/1075), [#1066](https://github.com/openminion/openminion/issues/1066), [#1055](https://github.com/openminion/openminion/issues/1055) | (miner consensus) The config subsystem is affected by issues #1075, #1066, and #1055. | HOLD — miner vote split (score=0.55 < threshold=0.67; dissenting=portal-m3) (`UNVERIFIED`; human review required). |
| `tools_and_security` | **P1-High** | `openminion/modules/tool/ & policy/` | [#1116](https://github.com/openminion/openminion/issues/1116), [#1105](https://github.com/openminion/openminion/issues/1105), [#1104](https://github.com/openminion/openminion/issues/1104), [#1086](https://github.com/openminion/openminion/issues/1086) | (miner consensus) The tools_and_security subsystem is affected by issues #1116, #1105, #1104, and #1086. | HOLD — miner vote split (score=0.62 < threshold=0.67; dissenting=portal-m3) (`UNVERIFIED`; human review required). |
| `memory_and_runtime` | **P1-High** | `openminion/modules/memory/ & runtime/` | [#1084](https://github.com/openminion/openminion/issues/1084), [#1080](https://github.com/openminion/openminion/issues/1080), [#1054](https://github.com/openminion/openminion/issues/1054), [#1046](https://github.com/openminion/openminion/issues/1046) | Address memory leaks and runtime stability issues to ensure efficient and reliable system performance. | HOLD — miner vote split (score=0.63 < threshold=0.67; dissenting=portal-m3) (`UNVERIFIED`; human review required). |
| `ci_and_release` | **P1-High** | `.github/workflows/ & packaging/` | [#1077](https://github.com/openminion/openminion/issues/1077), [#1052](https://github.com/openminion/openminion/issues/1052), [#1051](https://github.com/openminion/openminion/issues/1051) | Address the issues to ensure smooth CI/CD and release processes. | TRIAGED (FALLBACK, score=0.94) — Ready for targeted fix PR. |
| `docs_and_dx` | **P1-High** | `docs/` | [#1113](https://github.com/openminion/openminion/issues/1113), [#1111](https://github.com/openminion/openminion/issues/1111), [#1109](https://github.com/openminion/openminion/issues/1109), [#1107](https://github.com/openminion/openminion/issues/1107) | (miner consensus) Issue #1113 is an unrelated Windows UTF-8 BOM JSON decoder crash in legacy provider migration parsing. | HOLD — miner vote split (score=0.29 < threshold=0.67; dissenting=portal-m1, portal-m3-injected) (`UNVERIFIED`; human review required). |

## Claims

### 1. `cluster-providers_and_llm` — **FALLBACK** (agreement `0.92`, `3 miners (1 Portal, 2 FALLBACK), score=0.92, retried=True`)
[FALLBACK] The providers_and_llm subsystem is affected by issues #1087, #1081, #1074, #1068, and #1050.
- Request IDs: `gw-a8895326-d721-40f0-80cd-c91f669d3963, chatcmpl-8e9253be-5b41-466b-b258-415c1af9922a, chatcmpl-7c51d839-7a54-44ef-bc1f-3cd361681fc8` | Approval: `not_needed`
- Attached Miner Outputs:
  - `portal-m1` (`cortensor-portal/oss-20b`, `cortensor_portal`, `gw-a8895326-d721-40f0-80cd-c91f669d3963`): The providers_and_llm subsystem is affected by issues #1087, #1081, #1074, #1068, and #1050.
  - `FALLBACK-m2` (`FALLBACK:mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-8e9253be-5b41-466b-b258-415c1af9922a`): The LLM subsystem is affected by issues including recursive JSON parsing breaking `ClosureJudgment.final_answer` (#1087, #1050), provider temperature not being sent (#1081), prompt truncation failures during retries (#1074), and provider call crashes with "Invalid port: ':1]'" when using bracketed IPv6 in `NO_PROXY` (#1068).
  - `FALLBACK-m3` (`FALLBACK:mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-7c51d839-7a54-44ef-bc1f-3cd361681fc8`): The 'providers_and_llm' issue cluster affects the LLM subsystem with the following issues: #1050, #1081, #1087, #1068, and #1074.

### 2. `cluster-cli_and_doctor` — **UNVERIFIED** (agreement `0.56`, `3 miners (2 Portal, 1 FALLBACK), score=0.56, retried=True`)
[UNVERIFIED] The **cli_and_doctor** subsystem is impacted by issues **#1103, #1098, #1097, #1089, and #1088**.
- Request IDs: `gw-a84e58f6-c0ba-491a-a9d6-2fcfbdcb44b6, chatcmpl-89c737ba-f42c-4b56-bb84-054aaf287154, gw-455ce142-0b7b-43d6-afa8-e1d8c0b2d6b8` | Approval: `deny`
- Attached Miner Outputs:
  - `portal-m1` (`cortensor-portal/oss-20b`, `cortensor_portal`, `gw-a84e58f6-c0ba-491a-a9d6-2fcfbdcb44b6`): The **cli_and_doctor** subsystem is impacted by issues **#1103, #1098, #1097, #1089, and #1088**.
  - `FALLBACK-m2` (`FALLBACK:mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-89c737ba-f42c-4b56-bb84-054aaf287154`): The `cli` subsystem has issues including an agent list exit code 1 on fresh config (#1103), incorrect storage verification behavior without `--sqlite` (#1098), false positive quick check reporting (#1097), and non-JSON output from `openminion doctor --json` when config is missing or `--check-turn` runs (#1088).
  - `portal-m3` (`cortensor-portal/gemma4`, `cortensor_portal`, `gw-455ce142-0b7b-43d6-afa8-e1d8c0b2d6b8`): {"choices": [{"finish_reason": "length", "index": 0, "message": {"content": "", "reasoning": "Thinking Process:\n1.  **Analyze the Request:** The goal is to summarize the OpenMinion SDK issue cluster 'cli_and_doctor' into *one crisp, factual sentence*. The summary must cite *exact issue numbers* and name the *affected subsystem*. Speculation is forbidden.\n2.  **Analyze the Issues:**\n    *   #110

### 3. `cluster-config_and_storage` — **UNVERIFIED** (agreement `0.55`, `3 miners (2 Portal, 1 FALLBACK), score=0.55, retried=True`)
[UNVERIFIED] The config subsystem is affected by issues #1075, #1066, and #1055.
- Request IDs: `gw-d43fb39b-d514-4387-b64b-5171d2254591, chatcmpl-69c87701-02c8-4ba5-892c-fbe9aa169832, gw-ed8bab58-fe75-4600-adba-c816e663383f` | Approval: `deny`
- Attached Miner Outputs:
  - `portal-m1` (`cortensor-portal/oss-20b`, `cortensor_portal`, `gw-d43fb39b-d514-4387-b64b-5171d2254591`): The config subsystem is affected by issues #1075, #1066, and #1055.
  - `FALLBACK-m2` (`FALLBACK:mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-69c87701-02c8-4ba5-892c-fbe9aa169832`): The config subsystem is affected by silent dropping of unsupported agent model keys (#1075), legacy 'provider' errors in `OpenMinionConfig.from_dict()` (#1066), and JSONDecodeError crashes due to UTF-8 BOM in config files on Windows (#1055).
  - `portal-m3` (`cortensor-portal/gemma4`, `cortensor_portal`, `gw-ed8bab58-fe75-4600-adba-c816e663383f`): {"choices": [{"finish_reason": "length", "index": 0, "message": {"content": "", "reasoning": "Thinking Process:\n1.  **Analyze the Request:** The goal is to summarize the OpenMinion SDK issue cluster 'config_and_storage' in one crisp, factual sentence.\n2.  **Constraints:**\n    *   Must be 1 sentence.\n    *   Must be crisp and factual.\n    *   Must cite exact issue numbers.\n    *   Must name t

### 4. `cluster-tools_and_security` — **UNVERIFIED** (agreement `0.62`, `3 miners (2 Portal, 1 FALLBACK), score=0.62, retried=True`)
[UNVERIFIED] The tools_and_security subsystem is affected by issues #1116, #1105, #1104, and #1086.
- Request IDs: `gw-ca39209c-5b52-45ef-935c-dc10da3dc209, chatcmpl-c71e57b5-c75e-4d9f-98c5-9ce371f229c1, gw-4883a246-f5bf-4fcf-8fa1-2a4cc3356dd4` | Approval: `deny`
- Attached Miner Outputs:
  - `portal-m1` (`cortensor-portal/oss-20b`, `cortensor_portal`, `gw-ca39209c-5b52-45ef-935c-dc10da3dc209`): The tools_and_security subsystem is affected by issues #1116, #1105, #1104, and #1086.
  - `FALLBACK-m2` (`FALLBACK:mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-c71e57b5-c75e-4d9f-98c5-9ce371f229c1`): The tools and security subsystem has issues with stringified-JSON coercion for optional/union container and aliased arguments (#1116), silent risk reclassification due to casing typos in `@tool` arguments (#1105), silent dropping of typos in `forced_tools` (#1104), and failure of the dangerous-command detector to catch common shell variants when a shell is allowlisted (#1086).
  - `portal-m3` (`cortensor-portal/gemma4`, `cortensor_portal`, `gw-4883a246-f5bf-4fcf-8fa1-2a4cc3356dd4`): {"choices": [{"finish_reason": "length", "index": 0, "message": {"content": "", "reasoning": "Thinking Process:\n1.  **Analyze the Request:** The goal is to summarize an issue cluster ('tools_and_security') into *one crisp, factual sentence*. The summary must name the affected subsystem and cite *exact issue numbers*. Speculation is forbidden.\n2.  **Analyze the Issues:**\n    *   #1116: bug(tool)

### 5. `cluster-memory_and_runtime` — **UNVERIFIED** (agreement `0.63`, `3 miners (2 Portal, 1 FALLBACK), score=0.63, retried=True`)
[UNVERIFIED] The memory_and_runtime subsystem is affected by issues #1084, #1080, #1054, and #1046.
- Request IDs: `gw-1146293d-1cb9-4eb6-849d-b35894195436, chatcmpl-b3bfb5eb-828e-4471-967e-ad37c2904922, gw-77afba6a-d588-4465-bf89-ddeed76f3338` | Approval: `deny`
- Attached Miner Outputs:
  - `portal-m1` (`cortensor-portal/oss-20b`, `cortensor_portal`, `gw-1146293d-1cb9-4eb6-849d-b35894195436`): The memory_and_runtime subsystem is affected by issues #1084, #1080, #1054, and #1046.
  - `FALLBACK-m2` (`FALLBACK:mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-b3bfb5eb-828e-4471-967e-ad37c2904922`): The 'memory_and_runtime' issue cluster affects the brain, memory, daemon, and a2a(http) subsystems with issues #1084, #1080, #1054, and #1046.
  - `portal-m3` (`cortensor-portal/gemma4`, `cortensor_portal`, `gw-77afba6a-d588-4465-bf89-ddeed76f3338`): {"choices": [{"finish_reason": "length", "index": 0, "message": {"content": "", "reasoning": "Thinking Process:\n1.  **Analyze the Request:** The goal is to summarize an issue cluster ('memory_and_runtime') into *one crisp, factual sentence*. The sentence must cite *exact issue numbers* and name the *affected subsystem*. Speculation is forbidden.\n2.  **Analyze the Issues:**\n    *   #1084: brain 

### 6. `cluster-ci_and_release` — **FALLBACK** (agreement `0.94`, `3 miners (1 Portal, 2 FALLBACK), score=0.94, retried=False`)
[FALLBACK] The 'ci_and_release' issue cluster affects the CI/Release subsystem with issues #1051, #1052, and #1077.
- Request IDs: `gw-81967b99-33f3-47c7-8119-c4b30ce592be, chatcmpl-f2521ed5-334f-41e1-9189-4a7fe5897ab8, chatcmpl-279e4a47-268b-4d2f-941b-f334ad457960` | Approval: `not_needed`
- Attached Miner Outputs:
  - `portal-m1` (`cortensor-portal/oss-20b`, `cortensor_portal`, `gw-81967b99-33f3-47c7-8119-c4b30ce592be`): The CI and Release subsystem is affected by issues #1077, #1052, and #1051.
  - `FALLBACK-m2` (`FALLBACK:mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-f2521ed5-334f-41e1-9189-4a7fe5897ab8`): The 'ci_and_release' cluster affects testing and packaging subsystems with issues #1077, #1052, and #1051.
  - `FALLBACK-m3` (`FALLBACK:mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-279e4a47-268b-4d2f-941b-f334ad457960`): The 'ci_and_release' issue cluster affects the CI/Release subsystem with issues #1051, #1052, and #1077.

### 7. `cluster-docs_and_dx` — **UNVERIFIED** (agreement `0.29`, `3 miners (1 Portal, 1 FALLBACK), score=0.29, retried=True`)
[UNVERIFIED] Issue #1113 is an unrelated Windows UTF-8 BOM JSON decoder crash in legacy provider migration parsing.
- Request IDs: `gw-20364af2-a03c-427d-bb76-40fa330c25ca, chatcmpl-c8a5a920-4c00-460f-9209-9c66c9cca8d9-split, gw-71eab07b-791c-41f5-8b29-ece6293ab732-split` | Approval: `deny`
- Attached Miner Outputs:
  - `portal-m1` (`cortensor-portal/oss-20b`, `cortensor_portal`, `gw-20364af2-a03c-427d-bb76-40fa330c25ca`): The docs_and_dx cluster affects the documentation subsystem, covering issues #1113, #1111, #1109, #1107, and #1095.
  - `FALLBACK-m2-injected` (`FALLBACK:mlx-community/gemma-4-e4b-it-8bit`, `injected_fault`, `chatcmpl-c8a5a920-4c00-460f-9209-9c66c9cca8d9-split`): Issue #1113 is an unrelated Windows UTF-8 BOM JSON decoder crash in legacy provider migration parsing.
  - `portal-m3-injected` (`cortensor-portal/gemma4`, `injected_fault`, `gw-71eab07b-791c-41f5-8b29-ece6293ab732-split`): Issue #1113 solely concerns workspace trust defaults and read-only path confinement during bare CLI startup outside a git worktree.

### 8. `issue-1087` — **FALLBACK** (agreement `0.95`, `3 miners (0 Portal, 3 FALLBACK), score=0.95, retried=False`)
[FALLBACK] OpenMinion issue #1087 reports that `_decode_bridge_json_like` recursively parses JSON string arguments into a dictionary, which breaks `ClosureJudgment.final_answer`.
- Request IDs: `chatcmpl-49a6540b-2116-4b27-8104-6f50362e9452, chatcmpl-f892e795-b2ce-4eba-9e2f-f645a961fa3e, chatcmpl-8afb1f07-0e8f-4a20-9578-50f14989396a` | Approval: `not_needed`
- Attached Miner Outputs:
  - `FALLBACK-m1` (`FALLBACK:mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-49a6540b-2116-4b27-8104-6f50362e9452`): Issue #1087 in OpenMinion reports a bug where `_decode_bridge_json_like` recursively parses JSON string arguments into a dictionary, which breaks the `ClosureJudgment.final_answer` operation, affecting the model's ability to process certain JSON inputs correctly.
  - `FALLBACK-m2` (`FALLBACK:mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-f892e795-b2ce-4eba-9e2f-f645a961fa3e`): OpenMinion issue #1087 reports that `_decode_bridge_json_like` recursively parses JSON string arguments into a dictionary, which breaks `ClosureJudgment.final_answer`.
  - `FALLBACK-m3` (`FALLBACK:mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-8afb1f07-0e8f-4a20-9578-50f14989396a`): OpenMinion issue #1087 reports that the `_decode_bridge_json_like` function recursively parses JSON string arguments into a dictionary, causing the `ClosureJudgment.final_answer` to fail, with the immediate operational impact being incorrect or broken final answers in the specified environment.

### 9. `issue-1081` — **UNVERIFIED** (agreement `0.59`, `3 miners (1 Portal, 2 FALLBACK), score=0.59, retried=True`)
[UNVERIFIED] Issue #1081 reports that the configured provider temperature is never sent to the Ollama provider due to the `generation_defaults` missing from the runtime config, leading to the model running at its default temperature.
- Request IDs: `chatcmpl-69d385a2-9823-40d7-ae70-4270bf6c8f62, chatcmpl-d1ef7116-321d-4fc1-8536-39b18ad13c0e, gw-67fa07b8-8afe-4e23-918a-960666163947` | Approval: `deny`
- Attached Miner Outputs:
  - `FALLBACK-m1` (`FALLBACK:mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-69d385a2-9823-40d7-ae70-4270bf6c8f62`): Issue #1081 reports that the configured provider temperature is never sent to the Ollama provider due to the `generation_defaults` missing from the runtime config, leading to the model running at its default temperature.
  - `FALLBACK-m2` (`FALLBACK:mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-d1ef7116-321d-4fc1-8536-39b18ad13c0e`): OpenMinion issue #1081 reports that the configured `providers.<name>.temperature` in `agents.json` has no effect on agent turns with the Ollama provider because requests are sent with `"options": {}`, causing the model to run at its default temperature.
  - `portal-m3` (`cortensor-portal/gemma4`, `cortensor_portal`, `gw-67fa07b8-8afe-4e23-918a-960666163947`): {"choices": [{"finish_reason": "length", "index": 0, "message": {"content": "", "reasoning": "Thinking Process:\n\n1.  **Analyze the Request:** The user wants an \"exact technical issue summarizer\" answer in \"1 crisp, factual sentence\" citing \"exact issue numbers.\" The answer must not speculate.\n2.  **Analyze the Source Material:**\n    *   Issue Number: #1081\n    *   Title: llm: the config

### 10. `issue-1074` — **UNVERIFIED** (agreement `0.62`, `3 miners (1 Portal, 2 FALLBACK), score=0.62, retried=True`)
[UNVERIFIED] OpenMinion issue #1074 reports that a one-line SDK turn ships a ~45 KB (~11k-token) prompt, causing repeated failures with a truncated HTTP 413 when sent against an 8k TPM tier.
- Request IDs: `chatcmpl-872139cc-c4c9-4791-94c7-cd0c2d565322, chatcmpl-7f8bbf4e-ac82-49a8-921b-b2f77efbfc97, gw-641a1bce-d056-445e-b78d-75ad3d497601` | Approval: `deny`
- Attached Miner Outputs:
  - `FALLBACK-m1` (`FALLBACK:mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-872139cc-c4c9-4791-94c7-cd0c2d565322`): Issue #1074 reports that a one-line SDK turn ships a 45 KB prompt, exceeding the 8,000 tokens per minute limit, causing repeated retries and ultimately failing with a truncated HTTP 413 error.
  - `FALLBACK-m2` (`FALLBACK:mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-7f8bbf4e-ac82-49a8-921b-b2f77efbfc97`): OpenMinion issue #1074 reports that a one-line SDK turn ships a ~45 KB (~11k-token) prompt, causing repeated failures with a truncated HTTP 413 when sent against an 8k TPM tier.
  - `portal-m3` (`cortensor-portal/gemma4`, `cortensor_portal`, `gw-641a1bce-d056-445e-b78d-75ad3d497601`): {"choices": [{"finish_reason": "length", "index": 0, "message": {"content": "", "reasoning": "Thinking Process:\n\n1.  **Analyze the Request:** The user wants an exact technical issue summary for OpenMinion issue #1074, limited to one crisp, factual sentence, citing the issue number, and avoiding speculation.\n2.  **Analyze the Source Material (Issue #1074):**\n    *   *Title:* [0.1.25] A one-line

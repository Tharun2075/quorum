# Quorum Weekly Issue Digest: `openminion/openminion`

> **AI-generated issue digest; not professional, security, or legal advice. Verify critical claims against upstream source records.**

- **Session ID:** `quorum-cce24d766e`
- **Generated:** `2026-12-13T04:15:09.418648+00:00`
- **Counts:** `10` claims | `0` VERIFIED | `2` UNVERIFIED | `8` FALLBACK | `0` TIMEOUT
- **Miner Roster (4 distinct models):** `FALLBACK-m1` -> `FALLBACK:mlx-qwen2.5-vl-7b-instruct-8bit`, `FALLBACK-m2` -> `FALLBACK:mlx-community/gemma-4-e4b-it-8bit`, `FALLBACK-m3` -> `FALLBACK:mlx-community/Qwen3-8B-4bit`, `FALLBACK-m3-injected` -> `FALLBACK:mlx-community/Qwen3-8B-4bit`, `portal-m2` -> `cortensor-portal/gemma4`, `portal-m2-injected` -> `cortensor-portal/gemma4`
- **Cortensor Portal route:** `7` final votes answered by Portal models (api.cortensor.app, gw-… request ids below); `22` slot votes fell back to local open models and are stamped `FALLBACK`.
- **FALLBACK NOTICE:** Portal slot(s) fell back (portal oss-20b -> local fallback: portal model oss-20b timed out after 180s); claims with any FALLBACK vote are marked `FALLBACK`, never `VERIFIED`.
- **Recalled from OpenMinion MemoryBundle:** Prior session `quorum-2cb78dccb2` checked 10 claims (bundle items=2).

## Subagent Cluster Synthesis (parent turn -> `Handoff` `delegate_cluster_summary` -> `cluster_worker` / `IssueClusterSummary`)

### `providers_and_llm` (issues `[1087, 1081, 1074, 1068, 1050]`, via `direct_fallback`)
- **Headline:** Cluster of issues in providers_and_llm
- **Key Theme:** LLM provider integration and configuration
- **Recommended Action:** Investigate and resolve the issues to ensure stable LLM provider integration and configuration.

### `cli_and_doctor` (issues `[1103, 1098, 1097, 1089, 1088, 1082]`, via `direct_fallback`)
- **Headline:** Openminion CLI and Doctor CLI Issues
- **Key Theme:** CLI Functionality and Storage Verification
- **Recommended Action:** Investigate and resolve the issues related to the CLI and storage verification in Openminion to ensure proper functionality and data integrity.

### `config_and_storage` (issues `[1075, 1066, 1055]`, via `direct_fallback`)
- **Headline:** Config and Storage Issues
- **Key Theme:** Configuration and Storage
- **Recommended Action:** Update configuration to use provider_config_overrides.model and address BOM issues in JSON config files.

### `tools_and_security` (issues `[1116, 1105, 1104, 1086]`, via `direct_fallback`)
- **Headline:** Security vulnerabilities in tool and SDK functionalities
- **Key Theme:** Tool and SDK security
- **Recommended Action:** Address the identified issues to enhance security.

### `memory_and_runtime` (issues `[1084, 1080, 1054, 1046]`, via `direct_fallback`)
- **Headline:** Memory and Runtime Issues
- **Key Theme:** Memory Management and Runtime Stability
- **Recommended Action:** Address memory leaks and runtime stability issues to ensure efficient and reliable system performance.

### `ci_and_release` (issues `[1077, 1052, 1051]`, via `direct_fallback`)
- **Headline:** Cluster ci_and_release: issues #1077, #1052, #1051
- **Key Theme:** CI/CD and Release Management
- **Recommended Action:** Address the issues to ensure smooth CI/CD and release processes.

### `docs_and_dx` (issues `[1113, 1111, 1109, 1107, 1095]`, via `direct_fallback`)
- **Headline:** Documentation and Development Issues in openminion
- **Key Theme:** Documentation Accuracy and Completeness
- **Recommended Action:** Update documentation to reflect current tool capabilities and ensure all commands are correctly described and tested.

## Maintainer Triage Matrix (Actionable Next Steps & Decisions)

| Cluster | Priority | Affected SDK Component | Issue Links | Concrete Next Action | Triage Disposition |
|---|---|---|---|---|---|
| `providers_and_llm` | **P1-High** | `openminion/modules/llm/providers/` | [#1087](https://github.com/openminion/openminion/issues/1087), [#1081](https://github.com/openminion/openminion/issues/1081), [#1074](https://github.com/openminion/openminion/issues/1074), [#1068](https://github.com/openminion/openminion/issues/1068) | Investigate and resolve the issues to ensure stable LLM provider integration and configuration. | HOLD — miner decision split (score=0.20 < threshold=0.67; majority label=providers_and_llm; dissenting=portal-m2=tools_and_security, FALLBACK-m3=memory_and_runtime) (`UNVERIFIED`; human review required). |
| `cli_and_doctor` | **P1-High** | `openminion/cli/ & services/health/probes.py` | [#1103](https://github.com/openminion/openminion/issues/1103), [#1098](https://github.com/openminion/openminion/issues/1098), [#1097](https://github.com/openminion/openminion/issues/1097), [#1089](https://github.com/openminion/openminion/issues/1089) | Investigate and resolve the issues related to the CLI and storage verification in Openminion to ensure proper functionality and data integrity. | TRIAGED (FALLBACK, score=1.00) — Ready for targeted fix PR. |
| `config_and_storage` | **P1-High** | `openminion/base/config/ & storage/` | [#1075](https://github.com/openminion/openminion/issues/1075), [#1066](https://github.com/openminion/openminion/issues/1066), [#1055](https://github.com/openminion/openminion/issues/1055) | Update configuration to use provider_config_overrides.model and address BOM issues in JSON config files. | TRIAGED (FALLBACK, score=1.00) — Ready for targeted fix PR. |
| `tools_and_security` | **P1-High** | `openminion/modules/tool/ & policy/` | [#1116](https://github.com/openminion/openminion/issues/1116), [#1105](https://github.com/openminion/openminion/issues/1105), [#1104](https://github.com/openminion/openminion/issues/1104), [#1086](https://github.com/openminion/openminion/issues/1086) | Address the identified issues to enhance security. | TRIAGED (FALLBACK, score=1.00) — Ready for targeted fix PR. |
| `memory_and_runtime` | **P1-High** | `openminion/modules/memory/ & runtime/` | [#1084](https://github.com/openminion/openminion/issues/1084), [#1080](https://github.com/openminion/openminion/issues/1080), [#1054](https://github.com/openminion/openminion/issues/1054), [#1046](https://github.com/openminion/openminion/issues/1046) | Address memory leaks and runtime stability issues to ensure efficient and reliable system performance. | TRIAGED (FALLBACK, score=1.00) — Ready for targeted fix PR. |
| `ci_and_release` | **P1-High** | `.github/workflows/ & packaging/` | [#1077](https://github.com/openminion/openminion/issues/1077), [#1052](https://github.com/openminion/openminion/issues/1052), [#1051](https://github.com/openminion/openminion/issues/1051) | Address the issues to ensure smooth CI/CD and release processes. | TRIAGED (FALLBACK, score=1.00) — Ready for targeted fix PR. |
| `docs_and_dx` | **P1-High** | `docs/` | [#1113](https://github.com/openminion/openminion/issues/1113), [#1111](https://github.com/openminion/openminion/issues/1111), [#1109](https://github.com/openminion/openminion/issues/1109), [#1107](https://github.com/openminion/openminion/issues/1107) | Update documentation to reflect current tool capabilities and ensure all commands are correctly described and tested. | HOLD — miner decision split (score=0.20 < threshold=0.67; majority label=docs_and_dx; dissenting=portal-m2-injected=ci_and_release, FALLBACK-m3-injected=tools_and_security) (`UNVERIFIED`; human review required). |

## Claims

### 1. `cluster-providers_and_llm` — **FALLBACK** (agreement `1.00`, `3 miners (0 Portal, 3 FALLBACK), score=1.00, retried=False`)
[FALLBACK] Issues in the OpenMinion SDK's LLM providers and configuration handling, including JSON parsing bugs, temperature configuration, retry issues, and port validation errors.
- Request IDs: `chatcmpl-f3914251-3b58-4baf-ae91-667ee8d62242, chatcmpl-13d50c1a-2777-4d0c-98bc-e5db7865894c, chatcmpl-400c6393-d50f-41d5-8214-7468a0d7144c` | Approval: `not_needed`
- Attached Miner Outputs:
  - `FALLBACK-m1` (`FALLBACK:mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-f3914251-3b58-4baf-ae91-667ee8d62242`): {"label": "providers_and_llm", "issues": [1087, 1081, 1074, 1068, 1050], "summary": "Issues in the OpenMinion SDK's LLM providers and configuration handling, including JSON parsing bugs, temperature configuration, retry issues, and port validation errors."}
  - `FALLBACK-m2` (`FALLBACK:mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-13d50c1a-2777-4d0c-98bc-e5db7865894c`): {"label": "providers_and_llm", "issues": [1087, 1081, 1074, 1068, 1050], "summary": "The providers and LLM subsystem has issues related to JSON parsing in ClosureJudgment (1087, 1050), temperature configuration not being sent (1081), HTTP 413 errors with large prompts (1074), and crashes with IPv6 in NO_PROXY (1068)."}
  - `FALLBACK-m3` (`FALLBACK:mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-400c6393-d50f-41d5-8214-7468a0d7144c`): {"label": "providers_and_llm", "issues": [1050, 1068, 1074, 1081, 1087], "summary": "The providers_and_llm subsystem has issues with JSON parsing, temperature configuration, prompt size limits, IPv6 proxy handling, and ClosureJudgment final_answer decoding, affecting issue numbers 1050, 1068, 1074, 1081, and 1087."}

### 2. `cluster-cli_and_doctor` — **FALLBACK** (agreement `1.00`, `3 miners (1 Portal, 2 FALLBACK), score=1.00, retried=False`)
[FALLBACK] CLI and Doctor subsystem issues include agent list exits 1, storage verify and migrate using ':memory:', incorrect quick_check report, offline models view addition, and non-JSON output from doctor command.
- Request IDs: `chatcmpl-9a0f0b6e-48c9-4239-a9e1-e13cd8394ba0, gw-22939c58-608d-4132-aa0d-5db97e7cda35, chatcmpl-8cfb6d03-05a4-4e08-9a0e-a42f94adbe27` | Approval: `not_needed`
- Attached Miner Outputs:
  - `FALLBACK-m1` (`FALLBACK:mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-9a0f0b6e-48c9-4239-a9e1-e13cd8394ba0`): {"label": "cli_and_doctor", "issues": [1103, 1098, 1097, 1089, 1088], "summary": "CLI and Doctor subsystem issues include agent list exits 1, storage verify and migrate using ':memory:', incorrect quick_check report, offline models view addition, and non-JSON output from doctor command."}
  - `portal-m2` (`cortensor-portal/gemma4`, `cortensor_portal`, `gw-22939c58-608d-4132-aa0d-5db97e7cda35`): ```json
{
  "label": "cli_and_doctor",
  "issues": [
    1103,
    1098,
    1097,
    1089,
    1088
  ],
  "summary": "The OpenMinion CLI and doctor utility contain bugs and feature gaps related to storage verification, JSON output reliability, and agent listing, as detailed in issues #1103, #1098, #1097, #1089, and #1088."
}
```
  - `FALLBACK-m3` (`FALLBACK:mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-8cfb6d03-05a4-4e08-9a0e-a42f94adbe27`): {"label": "cli_and_doctor", "issues": [1088, 1089, 1097, 1098, 1103], "summary": "The cli_and_doctor subsystem has issues with error handling, JSON output, and storage verification in the OpenMinion SDK, affecting issue numbers 1088, 1089, 1097, 1098, and 1103."}

### 3. `cluster-config_and_storage` — **FALLBACK** (agreement `1.00`, `3 miners (1 Portal, 2 FALLBACK), score=1.00, retried=False`)
[FALLBACK] Issues #1075, #1066, and #1055 in the OpenMinion SDK pertain to configuration and storage, specifically related to unsupported agent model keys, legacy provider error recommendations, and UTF-8 BOM issues in JSON config files.
- Request IDs: `chatcmpl-c6046872-5fba-4c2f-86cb-ddd815eceeb0, gw-ce8c9c19-836d-4a43-8584-abe71250881f, chatcmpl-fba046f8-6c59-4de4-96b7-47d54629ba90` | Approval: `not_needed`
- Attached Miner Outputs:
  - `FALLBACK-m1` (`FALLBACK:mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-c6046872-5fba-4c2f-86cb-ddd815eceeb0`): {"label": "config_and_storage", "issues": [1075, 1066, 1055], "summary": "Issues #1075, #1066, and #1055 in the OpenMinion SDK pertain to configuration and storage, specifically related to unsupported agent model keys, legacy provider error recommendations, and UTF-8 BOM issues in JSON config files."}
  - `portal-m2` (`cortensor-portal/gemma4`, `cortensor_portal`, `gw-ce8c9c19-836d-4a43-8584-abe71250881f`): {"label": "config_and_storage", "issues": [1075, 1066, 1055], "summary": "The OpenMinion SDK's configuration handling has issues related to unsupported model keys, deprecated agent provider keys, and JSON decoding errors caused by UTF-8 BOM in config files (1075, 1066, 1055)."}
  - `FALLBACK-m3` (`FALLBACK:mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-fba046f8-6c59-4de4-96b7-47d54629ba90`): {"label": "config_and_storage", "issues": [1055, 1066, 1075], "summary": "The config_and_storage subsystem has issues with config key handling and UTF-8 BOM decoding, affecting versions 0.1.25, with issue numbers 1055, 1066, and 1075."}

### 4. `cluster-tools_and_security` — **FALLBACK** (agreement `1.00`, `3 miners (0 Portal, 3 FALLBACK), score=1.00, retried=False`)
[FALLBACK] The OpenMinion SDK's tool subsystem exhibits multiple security vulnerabilities, including incorrect type coercion (#1116), ambiguous risk classification (#1105), silent typo handling (#1104), and inadequate command detection (#1086).
- Request IDs: `chatcmpl-62e86bb6-b8c5-4c3d-a8a7-77d9c25865ee, chatcmpl-0e2d9e45-acc0-448f-81e1-8ce05df35903, chatcmpl-607f8efe-fb93-4387-a678-1db3b8918076` | Approval: `not_needed`
- Attached Miner Outputs:
  - `FALLBACK-m1` (`FALLBACK:mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-62e86bb6-b8c5-4c3d-a8a7-77d9c25865ee`): {"label": "tools_and_security", "issues": [1116, 1105, 1104, 1086], "summary": "The OpenMinion SDK's tool subsystem exhibits multiple security vulnerabilities, including incorrect type coercion (#1116), ambiguous risk classification (#1105), silent typo handling (#1104), and inadequate command detection (#1086)."}
  - `FALLBACK-m2` (`FALLBACK:mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-0e2d9e45-acc0-448f-81e1-8ce05df35903`): {"label": "tools_and_security", "issues": [1116, 1105, 1104, 1086], "summary": "The tools and security subsystem exhibits issues with JSON coercion of tool arguments (#1116), silent risk reclassification due to typos in tool definitions (#1105), silent dropping of typos in forced tools (#1104), and failure of the dangerous-command detector against shell allowlisted variants (#1086)."}
  - `FALLBACK-m3` (`FALLBACK:mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-607f8efe-fb93-4387-a678-1db3b8918076`): {"label": "tools_and_security", "issues": [1086, 1104, 1105, 1116], "summary": "The tools_and_security subsystem has issues with tool argument coercion, scope misclassification, forced_tools typo handling, and dangerous-command detection, affecting issue numbers 1086, 1104, 1105, and 1116."}

### 5. `cluster-memory_and_runtime` — **FALLBACK** (agreement `1.00`, `3 miners (1 Portal, 2 FALLBACK), score=1.00, retried=False`)
[FALLBACK] Issues #1084, #1080, #1054, and #1046 in the OpenMinion SDK pertain to memory management and runtime behavior, including thread replay, memory block management, daemon persistence, and HTTP request handling.
- Request IDs: `chatcmpl-aae8f7b2-4d7f-46d9-a0a8-749c05d21edf, gw-3249f27d-fce8-483a-b0fd-1ba445008bba, chatcmpl-799b68e7-77d6-4c98-9a22-96ae3c05e273` | Approval: `not_needed`
- Attached Miner Outputs:
  - `FALLBACK-m1` (`FALLBACK:mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-aae8f7b2-4d7f-46d9-a0a8-749c05d21edf`): {"label": "memory_and_runtime", "issues": [1084, 1080, 1054, 1046], "summary": "Issues #1084, #1080, #1054, and #1046 in the OpenMinion SDK pertain to memory management and runtime behavior, including thread replay, memory block management, daemon persistence, and HTTP request handling."}
  - `portal-m2` (`cortensor-portal/gemma4`, `cortensor_portal`, `gw-3249f27d-fce8-483a-b0fd-1ba445008bba`): {"label": "memory_and_runtime", "issues": [1084, 1080, 1054, 1046], "summary": "The memory and runtime subsystem is affected by issues related to thread replay (1084), memory corruption (1080), daemon lifecycle management (1054), and A2A HTTP request handling (1046)."}
  - `FALLBACK-m3` (`FALLBACK:mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-799b68e7-77d6-4c98-9a22-96ae3c05e273`): {"label": "memory_and_runtime", "issues": [1046, 1054, 1080, 1084], "summary": "The memory_and_runtime cluster includes issues with memory management, thread resumption, daemon lifecycle, and HTTP request handling in the OpenMinion SDK, affecting subsystems like memory, runtime, and network protocols."}

### 6. `cluster-ci_and_release` — **FALLBACK** (agreement `1.00`, `3 miners (1 Portal, 2 FALLBACK), score=1.00, retried=False`)
[FALLBACK] CI and release subsystem issues include #1077 for automatic runtime packaging dispatch, #1052 for test-configs directory not being in the repo, and #1051 for a closed run test failure due to missing context_llm_call_id.
- Request IDs: `chatcmpl-6079731d-f4d2-49d9-9caf-643240573f72, gw-cbbc4160-e13a-4bd1-9a08-55a716db5cb4, chatcmpl-7aa080fe-74fd-46c1-a56d-d71625321b65` | Approval: `not_needed`
- Attached Miner Outputs:
  - `FALLBACK-m1` (`FALLBACK:mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-6079731d-f4d2-49d9-9caf-643240573f72`): {"label": "ci_and_release", "issues": [1077, 1052, 1051], "summary": "CI and release subsystem issues include #1077 for automatic runtime packaging dispatch, #1052 for test-configs directory not being in the repo, and #1051 for a closed run test failure due to missing context_llm_call_id."}
  - `portal-m2` (`cortensor-portal/gemma4`, `cortensor_portal`, `gw-cbbc4160-e13a-4bd1-9a08-55a716db5cb4`): {"label": "ci_and_release", "issues": [1077, 1052, 1051], "summary": "The ci_and_release subsystem is affected by issues related to runtime packaging dispatch after PyPI release (1077), missing test-configs directory on clean clone (1052), and failing opt-in closed run tests on clean checkout (1051)."}
  - `FALLBACK-m3` (`FALLBACK:mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-7aa080fe-74fd-46c1-a56d-d71625321b65`): {"label": "ci_and_release", "issues": [1051, 1052, 1077], "summary": "The ci_and_release subsystem has issues with test configurations and runtime packaging, affecting tests and PyPI release functionality."}

### 7. `cluster-docs_and_dx` — **UNVERIFIED** (agreement `0.20`, `3 miners (0 Portal, 2 FALLBACK), score=0.20, retried=True`)
[UNVERIFIED] Documentation issues in the OpenMinion SDK include incorrect or missing instructions for using the security-reviewer-readonly skill, opsctl command-plan example, openminion debug module, openminion-eval checkout, and SDK documentation of executed-tool metadata.
- Request IDs: `chatcmpl-9c7f7f2b-cfc8-4cb0-8213-e94924034c85, gw-47e4374f-b47b-4cc4-ab23-ab26c32ace30-split, chatcmpl-d8336361-c4b6-433b-a91a-fb65f7be7ee3-split` | Approval: `deny`
- Attached Miner Outputs:
  - `FALLBACK-m1` (`FALLBACK:mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-9c7f7f2b-cfc8-4cb0-8213-e94924034c85`): {"label": "docs_and_dx", "issues": [1113, 1111, 1109, 1107, 1095], "summary": "Documentation issues in the OpenMinion SDK include incorrect or missing instructions for using the security-reviewer-readonly skill, opsctl command-plan example, openminion debug module, openminion-eval checkout, and SDK documentation of executed-tool metadata."}
  - `portal-m2-injected` (`cortensor-portal/gemma4`, `injected_fault`, `gw-47e4374f-b47b-4cc4-ab23-ab26c32ace30-split`): {"label": "ci_and_release", "issues": [1113], "summary": "Issue #1113 is an unrelated Windows UTF-8 BOM JSON decoder crash in legacy provider migration parsing."}
  - `FALLBACK-m3-injected` (`FALLBACK:mlx-community/Qwen3-8B-4bit`, `injected_fault`, `chatcmpl-d8336361-c4b6-433b-a91a-fb65f7be7ee3-split`): {"label": "tools_and_security", "issues": [1113], "summary": "Issue #1113 solely concerns workspace trust defaults and read-only path confinement during bare CLI startup outside a git worktree."}

### 8. `issue-1087` — **FALLBACK** (agreement `1.00`, `3 miners (1 Portal, 2 FALLBACK), score=1.00, retried=False`)
[FALLBACK] Issue #1087 in OpenMinion reports a bug where recursive parsing of JSON string arguments into a dictionary breaks the `ClosureJudgment.final_answer` closure, impacting the model's ability to provide correct responses.
- Request IDs: `chatcmpl-e0a47827-f6a0-4947-b3ab-12433a033e2f, gw-c0638707-4415-4980-9d3f-be6075f894a1, chatcmpl-45c4e2ad-638c-40a9-b3a6-ee5ff19bd052` | Approval: `not_needed`
- Attached Miner Outputs:
  - `FALLBACK-m1` (`FALLBACK:mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-e0a47827-f6a0-4947-b3ab-12433a033e2f`): {"label": "providers_and_llm", "issues": [1087], "summary": "Issue #1087 in OpenMinion reports a bug where recursive parsing of JSON string arguments into a dictionary breaks the `ClosureJudgment.final_answer` closure, impacting the model's ability to provide correct responses."}
  - `portal-m2` (`cortensor-portal/gemma4`, `cortensor_portal`, `gw-c0638707-4415-4980-9d3f-be6075f894a1`): ```json
{
  "label": "providers_and_llm",
  "issues": [
    1087
  ],
  "summary": "Issue #1087 reports that `_decode_bridge_json_like` recursively parses JSON string arguments into a dictionary, which causes a failure in generating `ClosureJudgment.final_answer`."
}
```
  - `FALLBACK-m3` (`FALLBACK:mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-45c4e2ad-638c-40a9-b3a6-ee5ff19bd052`): {"label": "providers_and_llm", "issues": [1087], "summary": "OpenMinion issue #1087 reports that the _decode_bridge_json_like function recursively parses JSON string arguments into a dict, causing ClosureJudgment.final_answer to break in the gemini provider on OpenMinion version 0.1.26."}

### 9. `issue-1081` — **FALLBACK** (agreement `1.00`, `3 miners (1 Portal, 2 FALLBACK), score=1.00, retried=False`)
[FALLBACK] Issue #1081 reports that the configured provider temperature is not sent to the Ollama provider, leading to the model running at its default temperature.
- Request IDs: `chatcmpl-25ed9f1a-f72f-42ac-b45a-907f29783a84, gw-083d5059-d60a-434c-b3d0-807e4d68274b, chatcmpl-1bda1297-a822-4af0-a7f7-af0f9348d0c6` | Approval: `not_needed`
- Attached Miner Outputs:
  - `FALLBACK-m1` (`FALLBACK:mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-25ed9f1a-f72f-42ac-b45a-907f29783a84`): {
  "label": "providers_and_llm",
  "issues": [1081],
  "summary": "Issue #1081 reports that the configured provider temperature is not sent to the Ollama provider, leading to the model running at its default temperature."
}
  - `portal-m2` (`cortensor-portal/gemma4`, `cortensor_portal`, `gw-083d5059-d60a-434c-b3d0-807e4d68274b`): {"label": "providers_and_llm", "issues": [1081], "summary": "OpenMinion issue #1081 reports that the configured provider temperature is not sent to the Ollama provider, causing the model to run at its default temperature instead of the specified value."}
  - `FALLBACK-m3` (`FALLBACK:mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-1bda1297-a822-4af0-a7f7-af0f9348d0c6`): {"label": "providers_and_llm", "issues": [1081], "summary": "OpenMinion issue #1081 reports that the configured provider temperature in `agents.json` is not applied to agent turns using the Ollama provider, resulting in the model running at its default temperature instead of the specified value."}

### 10. `issue-1074` — **UNVERIFIED** (agreement `0.20`, `3 miners (1 Portal, 2 FALLBACK), score=0.20, retried=True`)
[UNVERIFIED] Issue #1074 reports a one-line SDK turn shipping a 45 KB prompt (11k tokens) that exceeds the 8k TPM tier limit, causing repeated retries and ultimately failing with a truncated HTTP 413.
- Request IDs: `chatcmpl-7cfb10af-6b23-4008-8ecf-900bd9d3dc40, gw-41d6743c-d5fa-472d-86ae-b02f2b32fbfc, chatcmpl-ba73e8d7-6ea7-4772-96ec-b26113085155` | Approval: `deny`
- Attached Miner Outputs:
  - `FALLBACK-m1` (`FALLBACK:mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-7cfb10af-6b23-4008-8ecf-900bd9d3dc40`): {"label": "providers_and_llm", "issues": [1074], "summary": "Issue #1074 reports a one-line SDK turn shipping a 45 KB prompt (11k tokens) that exceeds the 8k TPM tier limit, causing repeated retries and ultimately failing with a truncated HTTP 413."}
  - `portal-m2` (`cortensor-portal/gemma4`, `cortensor_portal`, `gw-41d6743c-d5fa-472d-86ae-b02f2b32fbfc`): {"label": "tools_and_security", "issues": [1074], "summary": "Issue #1074 reports that sending an oversized prompt (11k tokens) repeatedly to a hosted tier with an 8,000 token limit causes repeated failure with a truncated HTTP 413."}
  - `FALLBACK-m3` (`FALLBACK:mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-ba73e8d7-6ea7-4772-96ec-b26113085155`): {"label": "memory_and_runtime", "issues": [1074], "summary": "OpenMinion issue #1074 reports that a one-line SDK turn generates a ~45 KB (~11k-token) prompt, exceeding the 8k TPM tier limit, leading to repeated HTTP 413 errors due to truncation."}

# Quorum Weekly Issue Digest: `openminion/openminion`

> **AI-generated issue digest; not professional, security, or legal advice. Verify critical claims against upstream source records.**

- **Session ID:** `quorum-ca67332d86`
- **Generated:** `2026-12-13T14:34:21.909718+00:00`
- **Counts:** `10` claims | `7` VERIFIED | `3` UNVERIFIED | `0` OVERRIDDEN | `0` FALLBACK | `0` TIMEOUT
- **Miner Roster (3 distinct models):** `local-standin-m1` -> `mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local-standin-m2` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-standin-m2-injected` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-standin-m3` -> `mlx-community/Qwen3-8B-4bit`, `local-standin-m3-injected` -> `mlx-community/Qwen3-8B-4bit`

## Subagent Cluster Synthesis (parent turn -> `Handoff` `delegate_cluster_summary` -> `cluster_worker` / `IssueClusterSummary`)

### `cli_and_doctor` (issues `[1103, 1098, 1097, 1089, 1088, 1082]`, via `handoff`)
- **Headline:** Various CLI and doctor commands issues in openminion
- **Key Theme:** Command behavior and error handling
- **Recommended Action:** Investigate and address the reported issues with CLI commands and doctor functionality, focusing on error handling, data migration, and output correctness.

### `config_and_storage` (issues `[1075, 1066, 1055]`, via `handoff`)
- **Headline:** Configuration and storage issues related to config parsing and handling
- **Key Theme:** Configuration parsing and storage handling
- **Recommended Action:** Review and update configuration handling to address deprecated keys, error handling, and UTF-8 BOM issues in JSON files.

### `tools_and_security` (issues `[1116, 1105, 1104, 1086]`, via `handoff`)
- **Headline:** Tool and security issues related to argument coercion, scope validation, typo handling, and dangerous command detection
- **Key Theme:** Tool argument validation, security risk classification, and command detection improvements
- **Recommended Action:** Address the issues by improving argument coercion logic, validating scope parameters, handling typos explicitly, and enhancing the dangerous command detector to account for common variants.

### `memory_and_runtime` (issues `[1084, 1080, 1054, 1046]`, via `handoff`)
- **Headline:** Memory and runtime issues in the system
- **Key Theme:** Memory management and runtime stability
- **Recommended Action:** Investigate and address memory leaks, ensure proper thread management, and verify daemon lifecycle handling to prevent unexpected behavior.

### `ci_and_release` (issues `[1077, 1052, 1051]`, via `handoff`)
- **Headline:** Issues related to CI/CD and release processes
- **Key Theme:** CI/CD pipeline stability and test configuration management
- **Recommended Action:** Investigate and resolve the test configuration directory issue, ensure automatic packaging dispatch is restored post-PyPI release, and address the context missing issue in the self-improvement product loop test.

### `docs_and_dx` (issues `[1113, 1111, 1109, 1107, 1095]`, via `handoff`)
- **Headline:** Documentation and DX issues in openminion and related tools
- **Key Theme:** Documentation inaccuracies and missing information affecting usability and reliability
- **Recommended Action:** Review and update the documentation to correct the mentioned issues, ensuring commands and parameters are accurately described and necessary dependencies are documented.

## Maintainer Triage Matrix (Actionable Next Steps & Decisions)

| Cluster | Priority | Affected SDK Component | Issue Links | Concrete Next Action | Triage Disposition |
|---|---|---|---|---|---|
| `providers_and_llm` | **P1 (evidence score 5: #1068 says 'crash' +3, repro in #1081 +1, 5 reports +1, voted P2 +0; voted P2 2/3)** | `openminion/modules/llm/providers/` | [#1087](https://github.com/openminion/openminion/issues/1087), [#1081](https://github.com/openminion/openminion/issues/1081), [#1074](https://github.com/openminion/openminion/issues/1074), [#1068](https://github.com/openminion/openminion/issues/1068) | (miner vote; names `_decode_bridge_json_like` from the issues) Review and fix the recursive parsing logic in `_decode_bridge_json_like` to ensure it does not interfere with the `ClosureJudgment.final_answer` function. | TRIAGED (VERIFIED, score=0.68) — Ready for targeted fix PR. |
| `cli_and_doctor` | **P2 (evidence score 4: #1103 says 'OperationalError' +2, repro in #1103 +1, 6 reports +1, voted P2 +0; voted P2 3/3)** | `openminion/cli/ & services/health/probes.py` | [#1103](https://github.com/openminion/openminion/issues/1103), [#1098](https://github.com/openminion/openminion/issues/1098), [#1097](https://github.com/openminion/openminion/issues/1097), [#1089](https://github.com/openminion/openminion/issues/1089) | (miner vote; names `load_cli_manager` from the issues) fix load_cli_manager in src/openminion/base/config/manager.py | HOLD — issue-ID set mismatch: local-standin-m1 cited [1088, 1089, 1097, 1098, 1103] vs [1088, 1097, 1098, 1103] (`UNVERIFIED`; human review required). |
| `config_and_storage` | **P1 (evidence score 6: #1055 says 'crash' +3, #1075 also says 'dropped' +1, repro in #1066 +1, voted P1 +1; voted P1 2/3)** | `openminion/base/config/ & storage/` | [#1075](https://github.com/openminion/openminion/issues/1075), [#1066](https://github.com/openminion/openminion/issues/1066), [#1055](https://github.com/openminion/openminion/issues/1055) | (miner vote; names `openminion/base/config/parser/payload.py` from the issues) Update the JSON parser in openminion/base/config/parser/payload.py to handle UTF-8 BOM and validate config keys properly. | TRIAGED (VERIFIED, score=0.67) — Ready for targeted fix PR. |
| `tools_and_security` | **P1 (evidence score 5: #1105 says 'security-relevant' +3, #1104 also says 'silently' +1, repro in #1105 +1, voted P2 +0; voted P2 2/3)** | `openminion/modules/tool/ & policy/` | [#1116](https://github.com/openminion/openminion/issues/1116), [#1105](https://github.com/openminion/openminion/issues/1105), [#1104](https://github.com/openminion/openminion/issues/1104), [#1086](https://github.com/openminion/openminion/issues/1086) | (miner vote; names `_model_type_coercions` from the issues) Review and update `_model_type_coercions()` in `argument_repair.py` to correctly handle Pydantic v2 optional container types. | HOLD — miner decision split (score=0.64 < threshold=0.67; majority label=tools_and_security; dissenting=local-standin-m3 same label, priority P1 vs P2) (`UNVERIFIED`; human review required). |
| `memory_and_runtime` | **P2 (evidence score 2: #1046 says 'drops' +1, repro in #1084 +1, voted P2 +0; voted P2 3/3)** | `openminion/modules/memory/ & runtime/` | [#1084](https://github.com/openminion/openminion/issues/1084), [#1080](https://github.com/openminion/openminion/issues/1080), [#1054](https://github.com/openminion/openminion/issues/1054), [#1046](https://github.com/openminion/openminion/issues/1046) | (miner vote; names `src/openminion/modules/a2a/transport/http_server.py` from the issues) Review and fix the HTTP boundary bugs in `src/openminion/modules/a2a/transport/http_server.py`. | TRIAGED (VERIFIED, score=0.97) — Ready for targeted fix PR. |
| `ci_and_release` | **P2 (evidence score 3: #1051 says 'AttributeError' +2, repro in #1051 +1, voted P2 +0; voted P2 3/3)** | `.github/workflows/ & packaging/` | [#1077](https://github.com/openminion/openminion/issues/1077), [#1052](https://github.com/openminion/openminion/issues/1052), [#1051](https://github.com/openminion/openminion/issues/1051) | (cluster_worker; names `pypi` from the issues) Investigate and resolve the test configuration directory issue, ensure automatic packaging dispatch is restored post-PyPI release, and address the context missing issue in the self-improvement product loop test. | TRIAGED (VERIFIED, score=1.00) — Ready for targeted fix PR. |
| `docs_and_dx` | **P3 (evidence score -2: 5 reports +1, docs cluster -2, voted P3 -1; voted P3 1/3)** | `docs/` | [#1113](https://github.com/openminion/openminion/issues/1113), [#1111](https://github.com/openminion/openminion/issues/1111), [#1109](https://github.com/openminion/openminion/issues/1109), [#1107](https://github.com/openminion/openminion/issues/1107) | (miner vote; names `examples/skills/security-reviewer-readonly/skill.md` from the issues) Update `examples/skills/security-reviewer-readonly/SKILL.md` to correct the command example and ensure it matches the actual `openminion` subcommand. | HOLD — miner decision split (score=0.20 < threshold=0.67; majority label=docs_and_dx; dissenting=local-standin-m2-injected=ci_and_release, local-standin-m3-injected=tools_and_security) (`UNVERIFIED`; human review required). |

## Claims

### 1. `cluster-providers_and_llm` — **VERIFIED** (agreement `0.68`, `3 miners, score=0.68, retried=True`)
The providers and LLM subsystem exhibits issues including recursive JSON parsing breaking judgment, temperature settings not being sent, oversized prompts causing HTTP 413 errors, crashes with IPv6 in NO_PROXY, and JSON string final answers failing closure judgment.
- Request IDs: `chatcmpl-4fc4ae69-39d6-4793-8a93-a112035e215b, chatcmpl-8c8ee71d-3f48-4e3a-95ec-d8213f9e84fb, chatcmpl-50edfa03-3760-438f-97a4-ef93819048b8` | Approval: `not_needed`

### 2. `cluster-cli_and_doctor` — **UNVERIFIED** (agreement `0.93`, `3 miners, score=0.93, retried=True`)
[UNVERIFIED] The CLI and doctor subsystem exhibits issues including database errors on fresh configs (1103), incorrect in-memory database handling (1098), false positive verification reports (1097), and non-JSON output from doctor commands (1088).
- Request IDs: `chatcmpl-75f3e38a-981d-4757-adc4-02b21e5584c9, chatcmpl-b874cdd0-eb31-4920-a553-441e52ac99e7, chatcmpl-8abe5b6f-f183-446e-9d27-9994004278f2` | Approval: `deny`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-75f3e38a-981d-4757-adc4-02b21e5584c9`): {
  "label": "cli_and_doctor",
  "issues": [1103, 1098, 1097, 1089, 1088],
  "summary": "CLI commands for storage verification and model listing are flawed, while `openminion doctor --json` emits non-JSON output and `openminion agent list` fails on fresh config.",
  "priority": "P2",
  "next_action": "Fix `openminion agent list` by ensuring it correctly handles fresh config and updates the `openminion/base/config/manager.py` file to handle missing `agents.json` gracefully."
}
  - `local-standin-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_standin`, `chatcmpl-b874cdd0-eb31-4920-a553-441e52ac99e7`): {"label": "cli_and_doctor", "issues": [1103, 1098, 1097, 1088], "summary": "The CLI and doctor subsystem exhibits issues including database errors on fresh configs (1103), incorrect in-memory database handling (1098), false positive verification reports (1097), and non-JSON output from doctor commands (1088).", "priority": "P2", "next_action": "fix load_cli_manager in src/openminion/base/config/manager.py"}
  - `local-standin-m3` (`mlx-community/Qwen3-8B-4bit`, `local_standin`, `chatcmpl-8abe5b6f-f183-446e-9d27-9994004278f2`): {"label": "cli_and_doctor", "issues": [1088, 1097, 1098, 1103], "summary": "The cli_and_doctor subsystem has issues with database initialization, storage verification, and JSON output reliability, affecting versions 0.1.24 to 0.1.26.", "priority": "P2", "next_action": "Fix the `sqlite_path` resolution in `cli/commands/storage.py` to use the home-root directory instead of `:memory:` when `--sqlite` is not used."}

### 3. `cluster-config_and_storage` — **VERIFIED** (agreement `0.67`, `3 miners, score=0.67, retried=False`)
The config_and_storage subsystem has issues with UTF-8 BOM causing crashes, legacy provider parsing errors, and unsupported agent model key handling.
- Request IDs: `chatcmpl-54152825-f19b-4ac0-bf2c-707f602c44a7, chatcmpl-67bee22e-cc43-4717-ac81-6a929e85c179, chatcmpl-f0cd59d2-e8dd-4acd-96e5-2c74c31253af` | Approval: `not_needed`

### 4. `cluster-tools_and_security` — **UNVERIFIED** (agreement `0.64`, `3 miners, score=0.64, retried=True`)
[UNVERIFIED] Security vulnerabilities and bugs in OpenMinion SDK's tool and argument handling, including JSON coercion issues, risk classification errors, and typo-silent drops in forced tools, alongside a dangerous command detection flaw.
- Request IDs: `chatcmpl-eb2b8198-18f0-4302-bb0c-fe1e22e307a3, chatcmpl-c2faef80-484f-45dd-9512-37a96b2530b4, chatcmpl-167ced51-3a81-4235-8293-3b81d163c04b` | Approval: `deny`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-eb2b8198-18f0-4302-bb0c-fe1e22e307a3`): {
  "label": "tools_and_security",
  "issues": [1116, 1105, 1104, 1086],
  "summary": "Security vulnerabilities and bugs in OpenMinion SDK's tool and argument handling, including JSON coercion issues, risk classification errors, and typo-silent drops in forced tools, alongside a dangerous command detection flaw.",
  "priority": "P2",
  "next_action": "Review and update `_model_type_coercions()` in `argument_repair.py` to correctly handle Pydantic v2 optional container types."
}
  - `local-standin-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_standin`, `chatcmpl-c2faef80-484f-45dd-9512-37a96b2530b4`): {"label": "tools_and_security", "issues": [1116, 1105, 1104, 1086], "summary": "The tools and security subsystem has issues related to JSON coercion failures in tool arguments (1116), silent risk downgrades from tool scope typos (1105), unvalidated tool names in forced lists (1104), and missed dangerous command variants when shells are allowlisted (1086).", "priority": "P2", "next_action": "validate forced_tools names in Agent"}
  - `local-standin-m3` (`mlx-community/Qwen3-8B-4bit`, `local_standin`, `chatcmpl-167ced51-3a81-4235-8293-3b81d163c04b`): {"label": "tools_and_security", "issues": [1116, 1105, 1104, 1086], "summary": "The tools_and_security subsystem has issues with incorrect validation of tool arguments, risk classification, forced tool name typos, and dangerous command detection, affecting versions 0.1.25 and 0.1.26.", "priority": "P1", "next_action": "Update the `detect_dangerous_command` regex in `openminion/modules/tool/runtime/dangerous.py` to include common variants of dangerous commands."}

### 5. `cluster-memory_and_runtime` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
Issues in OpenMinion SDK related to memory management and runtime stability, including thread replay, memory block reordering, daemon persistence, and HTTP request handler bugs.
- Request IDs: `chatcmpl-55f44c72-f633-4f6d-a845-429a20d3786f, chatcmpl-2befd8f1-f90e-4005-8580-9f1a0d78a07d, chatcmpl-65673dcf-5987-48a1-a77b-64e9b4e25286` | Approval: `not_needed`

### 6. `cluster-ci_and_release` — **VERIFIED** (agreement `1.00`, `3 miners, score=1.00, retried=False`)
CI and release issues include automatic runtime packaging dispatch failure (#1077), missing test-configs directory (#1052), and opt-in closed run test failure (#1051).
- Request IDs: `chatcmpl-b5ac89ca-1378-4173-92ce-74934dbc991b, chatcmpl-fe01037b-0b20-494d-8cc1-9353978773a6, chatcmpl-f4ea69b1-3e6c-4a43-9e2d-e18008599618` | Approval: `not_needed`

### 7. `cluster-docs_and_dx` — **UNVERIFIED** (agreement `0.20`, `3 miners, score=0.20, retried=True`)
[UNVERIFIED] Documentation and DX issues in OpenMinion SDK, including incorrect command examples and missing documentation for required arguments and dependencies.
- Request IDs: `chatcmpl-ab901f65-96f7-4354-a8ea-87b0b119a8a7, chatcmpl-19107fca-73c0-4b0c-a496-2cab7ce14079-split, chatcmpl-f2fd8410-e56f-4014-9488-bc8cb569890c-split` | Approval: `deny`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-ab901f65-96f7-4354-a8ea-87b0b119a8a7`): {
  "label": "docs_and_dx",
  "issues": [1113, 1111, 1109, 1107, 1095],
  "summary": "Documentation and DX issues in OpenMinion SDK, including incorrect command examples and missing documentation for required arguments and dependencies.",
  "priority": "P3",
  "next_action": "Update `examples/skills/security-reviewer-readonly/SKILL.md` to correct the command example and ensure it matches the actual `openminion` subcommand."
}
  - `local-standin-m2-injected` (`mlx-community/gemma-4-e4b-it-8bit`, `injected_fault`, `chatcmpl-19107fca-73c0-4b0c-a496-2cab7ce14079-split`): {"label": "ci_and_release", "issues": [1113], "summary": "Issue #1113 is an unrelated Windows UTF-8 BOM JSON decoder crash in legacy provider migration parsing."}
  - `local-standin-m3-injected` (`mlx-community/Qwen3-8B-4bit`, `injected_fault`, `chatcmpl-f2fd8410-e56f-4014-9488-bc8cb569890c-split`): {"label": "tools_and_security", "issues": [1113], "summary": "Issue #1113 solely concerns workspace trust defaults and read-only path confinement during bare CLI startup outside a git worktree."}

### 8. `issue-1087` — **VERIFIED** (agreement `1.00`, `3 miners, score=1.00, retried=False`)
Issue #1087 in OpenMinion reports a bug where recursive parsing of JSON string arguments into a dictionary breaks the `ClosureJudgment.final_answer` function, impacting the model's ability to provide correct judgments.
- Request IDs: `chatcmpl-e36f80d5-46a1-4896-8b5e-f9cd13b62f91, chatcmpl-fe5db981-a85a-4556-90b3-a7dd0425d70b, chatcmpl-1b67da4d-8a9b-4311-839e-1c9c6943567c` | Approval: `not_needed`

### 9. `issue-1081` — **VERIFIED** (agreement `0.98`, `3 miners, score=0.98, retried=False`)
Issue #1081 reports that the configured provider temperature is not sent to the Ollama provider, leading to the model running at its default temperature.
- Request IDs: `chatcmpl-a6408e2a-f582-4157-ab74-414007c65dbd, chatcmpl-55ea31ea-2d94-47ab-8cc4-a8d5053edf72, chatcmpl-4225623f-dd57-44f8-af51-3068bf7a123e` | Approval: `not_needed`

### 10. `issue-1074` — **VERIFIED** (agreement `1.00`, `3 miners, score=1.00, retried=False`)
Issue #1074 reports a one-line SDK turn shipping a 45 KB prompt, exceeding the 8k TPM tier limit, causing repeated retries and HTTP 413 errors.
- Request IDs: `chatcmpl-027180e8-e6b0-474b-833e-9dae23372890, chatcmpl-19cf1b59-5a30-4571-8840-b5aacba9e2b6, chatcmpl-f89452c0-80ce-4697-aae2-204ab47d6da2` | Approval: `not_needed`

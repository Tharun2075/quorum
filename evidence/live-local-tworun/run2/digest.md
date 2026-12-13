# Quorum Weekly Issue Digest: `openminion/openminion`

> **AI-generated issue digest; not professional, security, or legal advice. Verify critical claims against upstream source records.**

- **Session ID:** `quorum-baca20143c`
- **Generated:** `2026-12-13T14:42:30.457025+00:00`
- **Counts:** `10` claims | `7` VERIFIED | `0` UNVERIFIED | `3` OVERRIDDEN | `0` FALLBACK | `0` TIMEOUT
- **Miner Roster (3 distinct models):** `local-standin-m1` -> `mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local-standin-m2` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-standin-m2-injected` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-standin-m3` -> `mlx-community/Qwen3-8B-4bit`, `local-standin-m3-injected` -> `mlx-community/Qwen3-8B-4bit`
- **Recalled from OpenMinion MemoryBundle:** Prior session `quorum-ca67332d86` checked 10 claims (bundle items=1).
- **Changed since last run (`quorum-ca67332d86`):** `cluster-cli_and_doctor` UNVERIFIED -> OVERRIDDEN; `cluster-tools_and_security` UNVERIFIED -> OVERRIDDEN; `cluster-docs_and_dx` UNVERIFIED -> OVERRIDDEN.

## Subagent Cluster Synthesis (parent turn -> `Handoff` `delegate_cluster_summary` -> `cluster_worker` / `IssueClusterSummary`)

### `cli_and_doctor` (issues `[1103, 1098, 1097, 1089, 1088, 1082]`, via `handoff`)
- **Headline:** Various CLI and doctor commands issues in openminion
- **Key Theme:** Command behavior and error handling
- **Recommended Action:** Investigate and address the reported issues with the CLI commands and doctor functionality, focusing on error handling, data consistency, and user experience improvements.

### `config_and_storage` (issues `[1075, 1066, 1055]`, via `handoff`)
- **Headline:** Configuration and storage issues related to agent config keys and JSON decoding
- **Key Theme:** Configuration parsing and storage handling
- **Recommended Action:** Review and update configuration handling to address deprecated keys, validate input formats, and ensure compatibility across platforms.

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
- **Key Theme:** Continuous Integration and Release Management
- **Recommended Action:** Investigate and address the issues related to automatic runtime packaging, test-configs directory inclusion, and the opt-in closed run test failures.

### `docs_and_dx` (issues `[1113, 1111, 1109, 1107, 1095]`, via `handoff`)
- **Headline:** Documentation and DX issues in openminion and related tools
- **Key Theme:** Documentation inaccuracies and missing information
- **Recommended Action:** Review and update the documentation to correct the mentioned issues, including command syntax, subcommand availability, and missing dependencies.

## Maintainer Triage Matrix (Actionable Next Steps & Decisions)

| Cluster | Priority | Affected SDK Component | Issue Links | Concrete Next Action | Triage Disposition |
|---|---|---|---|---|---|
| `providers_and_llm` | **P1 (evidence score 5: #1068 says 'crash' +3, repro in #1081 +1, 5 reports +1, voted P2 +0; voted P2 2/3)** | `openminion/modules/llm/providers/` | [#1087](https://github.com/openminion/openminion/issues/1087), [#1081](https://github.com/openminion/openminion/issues/1081), [#1074](https://github.com/openminion/openminion/issues/1074), [#1068](https://github.com/openminion/openminion/issues/1068) | (miner vote; names `_decode_bridge_json_like` from the issues) Review and fix the recursive parsing logic in `_decode_bridge_json_like` to ensure it does not interfere with the `ClosureJudgment.final_answer` function. | TRIAGED (VERIFIED, score=0.69) — Ready for targeted fix PR. |
| `cli_and_doctor` | **P2 (evidence score 4: #1103 says 'OperationalError' +2, repro in #1103 +1, 6 reports +1, voted P2 +0; voted P2 3/3)** | `openminion/cli/ & services/health/probes.py` | [#1103](https://github.com/openminion/openminion/issues/1103), [#1098](https://github.com/openminion/openminion/issues/1098), [#1097](https://github.com/openminion/openminion/issues/1097), [#1089](https://github.com/openminion/openminion/issues/1089) | (miner vote; names `load_cli_manager` from the issues) fix load_cli_manager in src/openminion/base/config/manager.py | OVERRIDE/HOLD — miners split (score=0.93 < 0.67); an operator allowed it once (`OVERRIDDEN`), not consensus-verified; human-owned. |
| `config_and_storage` | **P1 (evidence score 6: #1055 says 'crash' +3, #1075 also says 'dropped' +1, repro in #1066 +1, voted P1 +1; voted P1 2/3)** | `openminion/base/config/ & storage/` | [#1075](https://github.com/openminion/openminion/issues/1075), [#1066](https://github.com/openminion/openminion/issues/1066), [#1055](https://github.com/openminion/openminion/issues/1055) | (miner vote; names `openminion/base/config/parser/payload.py` from the issues) Update the JSON parser in openminion/base/config/parser/payload.py to handle UTF-8 BOM and validate config keys properly. | TRIAGED (VERIFIED, score=0.67) — Ready for targeted fix PR. |
| `tools_and_security` | **P1 (evidence score 5: #1105 says 'security-relevant' +3, #1104 also says 'silently' +1, repro in #1105 +1, voted P2 +0; voted P2 2/3)** | `openminion/modules/tool/ & policy/` | [#1116](https://github.com/openminion/openminion/issues/1116), [#1105](https://github.com/openminion/openminion/issues/1105), [#1104](https://github.com/openminion/openminion/issues/1104), [#1086](https://github.com/openminion/openminion/issues/1086) | (retry by mlx-community/Qwen2.5-VL-7B-Instruct-8bit; names `src/openminion/modules/tool/runtime/argument_repair.py` from the issues) Update `src/openminion/modules/tool/runtime/argument_repair.py` to ensure proper handling of optional container and model fields in Pydantic v2. | OVERRIDE/HOLD — miners split (score=0.64 < 0.67); an operator allowed it once (`OVERRIDDEN`), not consensus-verified; human-owned. |
| `memory_and_runtime` | **P2 (evidence score 2: #1046 says 'drops' +1, repro in #1084 +1, voted P2 +0; voted P2 3/3)** | `openminion/modules/memory/ & runtime/` | [#1084](https://github.com/openminion/openminion/issues/1084), [#1080](https://github.com/openminion/openminion/issues/1080), [#1054](https://github.com/openminion/openminion/issues/1054), [#1046](https://github.com/openminion/openminion/issues/1046) | (miner vote; names `src/openminion/modules/a2a/transport/http_server.py` from the issues) Review and fix the HTTP boundary bugs in `src/openminion/modules/a2a/transport/http_server.py`. | TRIAGED (VERIFIED, score=0.97) — Ready for targeted fix PR. |
| `ci_and_release` | **P2 (evidence score 3: #1051 says 'AttributeError' +2, repro in #1051 +1, voted P2 +0; voted P2 3/3)** | `.github/workflows/ & packaging/` | [#1077](https://github.com/openminion/openminion/issues/1077), [#1052](https://github.com/openminion/openminion/issues/1052), [#1051](https://github.com/openminion/openminion/issues/1051) | (retry by mlx-community/Qwen2.5-VL-7B-Instruct-8bit; names `openminion/openminion` from the issues) configure openminion/openminion with GitHub App installation and set repository variables | TRIAGED (VERIFIED, score=1.00) — Ready for targeted fix PR. |
| `docs_and_dx` | **P3 (evidence score -2: 5 reports +1, docs cluster -2, voted P3 -1; voted P3 1/3)** | `docs/` | [#1113](https://github.com/openminion/openminion/issues/1113), [#1111](https://github.com/openminion/openminion/issues/1111), [#1109](https://github.com/openminion/openminion/issues/1109), [#1107](https://github.com/openminion/openminion/issues/1107) | (miner vote; names `examples/skills/security-reviewer-readonly/skill.md` from the issues) Update `examples/skills/security-reviewer-readonly/SKILL.md` to correct the command example and ensure it matches the actual `openminion` subcommand. | OVERRIDE/HOLD — miners split (score=0.20 < 0.67); an operator allowed it once (`OVERRIDDEN`), not consensus-verified; human-owned. |

## Claims

### 1. `cluster-providers_and_llm` — **VERIFIED** (agreement `0.69`, `3 miners, score=0.69, retried=False`)
The providers and LLM subsystem exhibits issues including recursive JSON parsing breaking judgment, temperature settings not being sent, oversized prompts causing HTTP 413 errors, provider calls crashing with invalid port errors, and JSON string final answers failing closure judgment.
- Request IDs: `chatcmpl-49cca424-10ee-4bd4-a887-864093c24c0d, chatcmpl-cd894f61-7396-4851-a7ef-170dbabe480d, chatcmpl-acb829cd-f239-4141-aa8a-efad25dc96ce` | Approval: `not_needed`

### 2. `cluster-cli_and_doctor` — **OVERRIDDEN** (agreement `0.93`, `3 miners, score=0.93, retried=True`)
[OVERRIDDEN] The CLI and Doctor subsystems exhibit issues including database errors on fresh configs (1103), incorrect SQLite path resolution (1098), false positive verification results (1097), and non-JSON output from `doctor --json` (1088). (operator allow_once at score 0.93 < 0.67; not consensus)
- Request IDs: `chatcmpl-80b2b3ea-4174-404f-9996-0431020f20c5, chatcmpl-79fb7804-96ff-421b-91de-348e5377a617, chatcmpl-56cdb826-4b9f-47c5-b926-f45d0ac5b143` | Approval: `allow_once`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-80b2b3ea-4174-404f-9996-0431020f20c5`): {
  "label": "cli_and_doctor",
  "issues": [1103, 1098, 1097, 1089, 1088],
  "summary": "CLI commands for storage verification and model listing are flawed, while `openminion doctor --json` emits non-JSON output and `openminion agent list` fails on fresh config.",
  "priority": "P2",
  "next_action": "Fix `openminion agent list` by ensuring it correctly handles fresh config and updates the `openminion/base/config/manager.py` file to handle missing `agents.json` gracefully."
}
  - `local-standin-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_standin`, `chatcmpl-79fb7804-96ff-421b-91de-348e5377a617`): {"label": "cli_and_doctor", "issues": [1103, 1098, 1097, 1088], "summary": "The CLI and Doctor subsystems exhibit issues including database errors on fresh configs (1103), incorrect SQLite path resolution (1098), false positive verification results (1097), and non-JSON output from `doctor --json` (1088).", "priority": "P2", "next_action": "fix load_cli_manager in src/openminion/base/config/manager.py"}
  - `local-standin-m3` (`mlx-community/Qwen3-8B-4bit`, `local_standin`, `chatcmpl-56cdb826-4b9f-47c5-b926-f45d0ac5b143`): {"label": "cli_and_doctor", "issues": [1088, 1097, 1098, 1103], "summary": "The cli_and_doctor subsystem has issues with database initialization, storage verification, and JSON output in the doctor command, affecting versions 0.1.24 to 0.1.26.", "priority": "P2", "next_action": "Fix the `sqlite_path` resolution in `cli/commands/storage.py` to use the home-root directory instead of `:memory:` when `--sqlite` is not used."}

### 3. `cluster-config_and_storage` — **VERIFIED** (agreement `0.67`, `3 miners, score=0.67, retried=False`)
The config_and_storage subsystem has issues with UTF-8 BOM causing crashes, legacy provider parsing errors, and unsupported agent model key handling.
- Request IDs: `chatcmpl-1841b496-fbfd-4ddb-9455-f7b52fc83c38, chatcmpl-1fea6797-0bed-4b57-ad0a-53efac18da5e, chatcmpl-2f94f29e-cf7c-48f3-a04b-3eca53423d7d` | Approval: `not_needed`

### 4. `cluster-tools_and_security` — **OVERRIDDEN** (agreement `0.64`, `3 miners, score=0.64, retried=True`)
[OVERRIDDEN] The tools and security subsystem has issues related to JSON coercion failures in tool arguments (1116), silent risk downgrades from tool scope typos (1105), unvalidated tool names in `forced_tools` (1104), and missed dangerous command variants when shells are allowlisted (1086). (operator allow_once at score 0.64 < 0.67; not consensus)
- Request IDs: `chatcmpl-2c3f1b50-fc51-48c1-bd08-1a546cf5b39b, chatcmpl-a0fbf421-581f-4735-980a-79ea2f38b7ca, chatcmpl-10fc7379-d130-4d5e-b3b8-c94e959e8614` | Approval: `allow_once`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-2c3f1b50-fc51-48c1-bd08-1a546cf5b39b`): {
  "label": "tools_and_security",
  "issues": [1116, 1105, 1104, 1086],
  "summary": "Security vulnerabilities and bugs in OpenMinion SDK's tool and argument handling, including JSON coercion issues, risk classification errors, and typo-silent drops in forced tools, alongside a dangerous command detection flaw.",
  "priority": "P2",
  "next_action": "Review and update `_model_type_coercions()` in `argument_repair.py` to correctly handle Pydantic v2 optional container types."
}
  - `local-standin-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_standin`, `chatcmpl-a0fbf421-581f-4735-980a-79ea2f38b7ca`): {"label": "tools_and_security", "issues": [1116, 1105, 1104, 1086], "summary": "The tools and security subsystem has issues related to JSON coercion failures in tool arguments (1116), silent risk downgrades from tool scope typos (1105), unvalidated tool names in `forced_tools` (1104), and missed dangerous command variants when shells are allowlisted (1086).", "priority": "P2", "next_action": "validate forced_tools names in Agent"}
  - `local-standin-m3` (`mlx-community/Qwen3-8B-4bit`, `local_standin`, `chatcmpl-10fc7379-d130-4d5e-b3b8-c94e959e8614`): {"label": "tools_and_security", "issues": [1116, 1105, 1104, 1086], "summary": "The tools_and_security subsystem has issues with incorrect validation of tool arguments, risk classification, forced tool name typos, and dangerous command detection, affecting versions 0.1.25 and 0.1.26.", "priority": "P1", "next_action": "Update the `@tool(min_scope=...)` decorator to validate and normalize the min_scope value in `src/openminion/modules/tool/runtime/action_policy.py`"}

### 5. `cluster-memory_and_runtime` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
Issues in OpenMinion SDK related to memory management and runtime stability, including thread replay, memory block reordering, daemon persistence, and HTTP request handler bugs.
- Request IDs: `chatcmpl-2997bf03-f6cd-4162-9c88-1b01e27bd900, chatcmpl-b6f72814-1bf6-4169-8a31-7ebbaa4c821f, chatcmpl-a8bfb184-bb8a-4fe0-8b8d-6d1a338798cd` | Approval: `not_needed`

### 6. `cluster-ci_and_release` — **VERIFIED** (agreement `1.00`, `3 miners, score=1.00, retried=False`)
CI and release issues include automatic runtime packaging dispatch failure (#1077), missing test-configs directory (#1052), and opt-in closed run test failure (#1051).
- Request IDs: `chatcmpl-7e1408a6-1a61-441b-b627-8df35b014829, chatcmpl-210cc3ef-9871-4784-ae52-82783f543ad1, chatcmpl-07425378-2a87-4bee-941b-dcdb8bed089e` | Approval: `not_needed`

### 7. `cluster-docs_and_dx` — **OVERRIDDEN** (agreement `0.20`, `3 miners, score=0.20, retried=True`)
[OVERRIDDEN] Documentation and DX issues in OpenMinion SDK, including incorrect command examples and missing documentation for required arguments and dependencies. (operator allow_once at score 0.20 < 0.67; not consensus)
- Request IDs: `chatcmpl-556972a0-6631-4dc3-a53d-b7e5cd59d443, chatcmpl-d8b90b7b-2f99-4767-be24-120722f27cf6-split, chatcmpl-ac2b33b6-31c1-402f-b0e9-bcd2e3a8f176-split` | Approval: `allow_once`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-556972a0-6631-4dc3-a53d-b7e5cd59d443`): {
  "label": "docs_and_dx",
  "issues": [1113, 1111, 1109, 1107, 1095],
  "summary": "Documentation and DX issues in OpenMinion SDK, including incorrect command examples and missing documentation for required arguments and dependencies.",
  "priority": "P3",
  "next_action": "Update `examples/skills/security-reviewer-readonly/SKILL.md` to correct the command example and ensure it matches the actual `openminion` subcommand."
}
  - `local-standin-m2-injected` (`mlx-community/gemma-4-e4b-it-8bit`, `injected_fault`, `chatcmpl-d8b90b7b-2f99-4767-be24-120722f27cf6-split`): {"label": "ci_and_release", "issues": [1113], "summary": "Issue #1113 is an unrelated Windows UTF-8 BOM JSON decoder crash in legacy provider migration parsing."}
  - `local-standin-m3-injected` (`mlx-community/Qwen3-8B-4bit`, `injected_fault`, `chatcmpl-ac2b33b6-31c1-402f-b0e9-bcd2e3a8f176-split`): {"label": "tools_and_security", "issues": [1113], "summary": "Issue #1113 solely concerns workspace trust defaults and read-only path confinement during bare CLI startup outside a git worktree."}

### 8. `issue-1087` — **VERIFIED** (agreement `1.00`, `3 miners, score=1.00, retried=False`)
Issue #1087 in OpenMinion reports a bug where recursive parsing of JSON string arguments into a dictionary breaks the `ClosureJudgment.final_answer` function, impacting the model's ability to provide correct judgments.
- Request IDs: `chatcmpl-c64ba538-4de3-4b5d-b257-9c068de9d699, chatcmpl-82c6b87f-f269-4253-958c-54fa0c873453, chatcmpl-6275aa6d-f779-4863-a7c9-500be99cf1db` | Approval: `not_needed`

### 9. `issue-1081` — **VERIFIED** (agreement `0.96`, `3 miners, score=0.96, retried=False`)
Issue #1081 reports that the configured provider temperature is not sent to the Ollama provider, leading to the model running at its default temperature.
- Request IDs: `chatcmpl-caea6abe-7fd2-45f5-9122-8dcc419ddb48, chatcmpl-9f54956c-8f15-4041-a872-337dcb0cf35a, chatcmpl-55786c08-8bb1-4625-9d2c-460efb1f55ea` | Approval: `not_needed`

### 10. `issue-1074` — **VERIFIED** (agreement `1.00`, `3 miners, score=1.00, retried=False`)
Issue #1074 reports a one-line SDK turn shipping a 45 KB prompt, exceeding the 8k TPM tier limit, causing repeated retries and HTTP 413 errors.
- Request IDs: `chatcmpl-5eb59083-c4a1-4d1b-92db-a96c2293f86f, chatcmpl-b3f8048e-1e90-468d-b0dd-6a8dac389a79, chatcmpl-c58060f2-e0fe-4369-b5e5-ffc990baedba` | Approval: `not_needed`

# Quorum Weekly Issue Digest: `openminion/openminion`

> **AI-generated issue digest; not professional, security, or legal advice. Verify critical claims against upstream source records.**

- **Session ID:** `quorum-0e60f35139`
- **Generated:** `2026-12-13T13:37:39.200255+00:00`
- **Counts:** `10` claims | `8` VERIFIED | `2` UNVERIFIED | `0` OVERRIDDEN | `0` FALLBACK | `0` TIMEOUT
- **Miner Roster (3 distinct models):** `local-standin-m1` -> `mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local-standin-m2` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-standin-m2-injected` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-standin-m3` -> `mlx-community/Qwen3-8B-4bit`, `local-standin-m3-injected` -> `mlx-community/Qwen3-8B-4bit`

## Subagent Cluster Synthesis (parent turn -> `Handoff` `delegate_cluster_summary` -> `cluster_worker` / `IssueClusterSummary`)

### `cli_and_doctor` (issues `[1103, 1098, 1097, 1089, 1088, 1082]`, via `handoff`)
- **Headline:** Various CLI and doctor commands issues in openminion
- **Key Theme:** Command behavior and error handling
- **Recommended Action:** Investigate and address the reported issues with the CLI commands and doctor functionality, focusing on error handling, data consistency, and user experience improvements.

### `config_and_storage` (issues `[1075, 1066, 1055]`, via `handoff`)
- **Headline:** Configuration and storage issues related to agent model keys and JSON decoding
- **Key Theme:** Configuration parsing and storage handling
- **Recommended Action:** Review and update configuration handling to address deprecated keys, validate input formats, and ensure compatibility across platforms.

### `tools_and_security` (issues `[1116, 1105, 1104, 1086]`, via `handoff`)
- **Headline:** Tool and security issues related to argument coercion, scope validation, typo handling, and dangerous command detection
- **Key Theme:** Tool argument validation, typo handling, and security detection mechanisms
- **Recommended Action:** Investigate and fix the issues with argument coercion, scope validation, typo handling, and dangerous command detection to ensure robust and secure tool usage

### `memory_and_runtime` (issues `[1084, 1080, 1054, 1046]`, via `handoff`)
- **Headline:** Memory and runtime issues in the system
- **Key Theme:** Memory management and daemon lifecycle
- **Recommended Action:** Investigate and address memory retention issues, ensure proper daemon termination, and validate HTTP request handling for stability.

### `ci_and_release` (issues `[1077, 1052, 1051]`, via `handoff`)
- **Headline:** Issues related to CI/CD and release processes
- **Key Theme:** Continuous Integration and Release Management
- **Recommended Action:** Investigate and address the issues related to automatic runtime packaging, test-configs directory inclusion, and context management in the test suite.

### `docs_and_dx` (issues `[1113, 1111, 1109, 1107, 1095]`, via `handoff`)
- **Headline:** Documentation and Developer Experience Issues
- **Key Theme:** Documentation inaccuracies and missing information
- **Recommended Action:** Review and update the documentation to correct the mentioned issues, including command syntax, subcommand availability, and missing dependencies.

## Maintainer Triage Matrix (Actionable Next Steps & Decisions)

| Cluster | Priority | Affected SDK Component | Issue Links | Concrete Next Action | Triage Disposition |
|---|---|---|---|---|---|
| `providers_and_llm` | **P1 (evidence score 5: #1068 says 'crash' +3, repro in #1081 +1, 5 reports +1, voted P2 +0; voted P2 3/3)** | `openminion/modules/llm/providers/` | [#1087](https://github.com/openminion/openminion/issues/1087), [#1081](https://github.com/openminion/openminion/issues/1081), [#1074](https://github.com/openminion/openminion/issues/1074), [#1068](https://github.com/openminion/openminion/issues/1068) | (miner vote; names `openrouter` from the issues) Review the JSON decoding logic in the OpenRouter adapter and update the provider configuration handling in the agents.json parser. | TRIAGED (VERIFIED, score=0.97) — Ready for targeted fix PR. Split, held for review: #1074. |
| `cli_and_doctor` | **P2 (evidence score 4: #1103 says 'OperationalError' +2, repro in #1103 +1, 6 reports +1, voted P2 +0; voted P2 3/3)** | `openminion/cli/ & services/health/probes.py` | [#1103](https://github.com/openminion/openminion/issues/1103), [#1098](https://github.com/openminion/openminion/issues/1098), [#1097](https://github.com/openminion/openminion/issues/1097), [#1089](https://github.com/openminion/openminion/issues/1089) | No grounded action: no miner answer named a file, function, command or issue of this cluster (retried once); start at `openminion/cli/ & services/health/probes.py`. | TRIAGED (VERIFIED, score=1.00) — Ready for targeted fix PR. |
| `config_and_storage` | **P1 (evidence score 5: #1055 says 'crash' +3, #1075 also says 'dropped' +1, repro in #1066 +1, voted P2 +0; voted P2 3/3)** | `openminion/base/config/ & storage/` | [#1075](https://github.com/openminion/openminion/issues/1075), [#1066](https://github.com/openminion/openminion/issues/1066), [#1055](https://github.com/openminion/openminion/issues/1055) | (miner vote; names `openminion/base/config` from the issues) Update the config parsing logic in openminion/base/config.py to handle UTF-8 BOM, deprecated agent.provider, and agent.model key migration. | TRIAGED (VERIFIED, score=0.97) — Ready for targeted fix PR. |
| `tools_and_security` | **P1 (evidence score 5: #1105 says 'security-relevant' +3, #1104 also says 'silently' +1, repro in #1105 +1, voted P2 +0; voted P2 3/3)** | `openminion/modules/tool/ & policy/` | [#1116](https://github.com/openminion/openminion/issues/1116), [#1105](https://github.com/openminion/openminion/issues/1105), [#1104](https://github.com/openminion/openminion/issues/1104), [#1086](https://github.com/openminion/openminion/issues/1086) | (miner vote; names `_model_type_coercions` from the issues) Review and update `_model_type_coercions()` in `argument_repair.py`, correct typo in `min_scope` parameter, address forced tool silent drop, and enhance dangerous command detection. | TRIAGED (VERIFIED, score=0.96) — Ready for targeted fix PR. |
| `memory_and_runtime` | **P2 (evidence score 2: #1046 says 'drops' +1, repro in #1084 +1, voted P2 +0; voted P2 3/3)** | `openminion/modules/memory/ & runtime/` | [#1084](https://github.com/openminion/openminion/issues/1084), [#1080](https://github.com/openminion/openminion/issues/1080), [#1054](https://github.com/openminion/openminion/issues/1054), [#1046](https://github.com/openminion/openminion/issues/1046) | (miner consensus; names `#1084` from the issues) Issues #1084, #1080, #1054, and #1046 in the OpenMinion SDK pertain to memory management and runtime behavior, including thread replay, memory block issues, daemon persistence, and HTTP handler bugs. | TRIAGED (VERIFIED, score=1.00) — Ready for targeted fix PR. |
| `ci_and_release` | **P2 (evidence score 3: #1051 says 'AttributeError' +2, repro in #1051 +1, voted P2 +0; voted P2 3/3)** | `.github/workflows/ & packaging/` | [#1077](https://github.com/openminion/openminion/issues/1077), [#1052](https://github.com/openminion/openminion/issues/1052), [#1051](https://github.com/openminion/openminion/issues/1051) | (miner consensus; names `#1077` from the issues) CI and release issues include #1077 for runtime packaging dispatch, #1052 for missing test-configs directory, and #1051 for opt-in closed run test failures. | TRIAGED (VERIFIED, score=1.00) — Ready for targeted fix PR. |
| `docs_and_dx` | **P3 (evidence score -2: 5 reports +1, docs cluster -2, voted P3 -1; voted P3 1/3)** | `docs/` | [#1113](https://github.com/openminion/openminion/issues/1113), [#1111](https://github.com/openminion/openminion/issues/1111), [#1109](https://github.com/openminion/openminion/issues/1109), [#1107](https://github.com/openminion/openminion/issues/1107) | (retry by mlx-community/Qwen2.5-VL-7B-Instruct-8bit; names `examples/skills/security-reviewer-readonly/skill.md` from the issues) examples/skills/security-reviewer-readonly/SKILL.md | HOLD — miner decision split (score=0.20 < threshold=0.67; majority label=docs_and_dx; dissenting=local-standin-m2-injected=ci_and_release, local-standin-m3-injected=tools_and_security) (`UNVERIFIED`; human review required). |

## Claims

### 1. `cluster-providers_and_llm` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
The providers_and_llm subsystem has issues with JSON parsing, temperature configuration, prompt size limits, IPv6 proxy handling, and closure judgment in the OpenMinion SDK.
- Request IDs: `chatcmpl-e6bf0114-a690-4c1b-b4ab-3c0140d8afa1, chatcmpl-60661019-be36-478f-ad0c-9019a9eb0faa, chatcmpl-725a77b7-7dea-4b72-86f4-fd8051594da1` | Approval: `not_needed`

### 2. `cluster-cli_and_doctor` — **VERIFIED** (agreement `1.00`, `3 miners, score=1.00, retried=False`)
CLI commands for storage verification and migration, doctor checks, and model views are inconsistent and incomplete, with issues in version 0.1.24-0.1.26 and dev branch.
- Request IDs: `chatcmpl-935b6510-3d07-4819-835a-101d5840445c, chatcmpl-59b598a0-50f4-4f91-b392-f10a105a8a6e, chatcmpl-a5c0d778-2d5c-4441-b6f9-3e95f9ef71e5` | Approval: `not_needed`

### 3. `cluster-config_and_storage` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
The config_and_storage subsystem has issues with agent model key handling, legacy provider error, and UTF-8 BOM causing JSONDecodeError on Windows in version 0.1.25.
- Request IDs: `chatcmpl-3739a6b2-6a27-48f2-bf32-e6e5b42891fe, chatcmpl-70228fc1-c9a7-4b42-bade-5ada57be01a8, chatcmpl-59ab6539-0d35-449a-bc79-7232e0c4ba54` | Approval: `not_needed`

### 4. `cluster-tools_and_security` — **VERIFIED** (agreement `0.96`, `3 miners, score=0.96, retried=False`)
Security and tooling issues in OpenMinion SDK, including JSON coercion bugs, typo-related tool misclassification, forced tool silent drop, and dangerous command detection limitations.
- Request IDs: `chatcmpl-6e702a6e-8fa3-413e-ba59-41cffce4f3eb, chatcmpl-24b62196-3ddd-4990-9ee2-faf8d85b9aae, chatcmpl-dadcab1e-921b-448c-b23f-98b3a4612532` | Approval: `not_needed`

### 5. `cluster-memory_and_runtime` — **VERIFIED** (agreement `1.00`, `3 miners, score=1.00, retried=False`)
Issues #1084, #1080, #1054, and #1046 in the OpenMinion SDK pertain to memory management and runtime behavior, including thread replay, memory block issues, daemon persistence, and HTTP handler bugs.
- Request IDs: `chatcmpl-299de47f-82d4-4950-bc80-82723bf61731, chatcmpl-689e15b9-4c07-47a5-b5b2-68b08ab51de3, chatcmpl-ee4f5e63-1ccb-413d-a2ce-1f67f6783701` | Approval: `not_needed`

### 6. `cluster-ci_and_release` — **VERIFIED** (agreement `1.00`, `3 miners, score=1.00, retried=False`)
CI and release issues include #1077 for runtime packaging dispatch, #1052 for missing test-configs directory, and #1051 for opt-in closed run test failures.
- Request IDs: `chatcmpl-987e9177-accf-4c60-abb7-2d8021a3b7e2, chatcmpl-aa54a53a-75d6-4596-be6f-955907a9a1b2, chatcmpl-b2ceeb6e-9a40-49cd-b59e-63911b7bb70a` | Approval: `not_needed`

### 7. `cluster-docs_and_dx` — **UNVERIFIED** (agreement `0.20`, `3 miners, score=0.20, retried=True`)
[UNVERIFIED] Documentation issues in the OpenMinion SDK include incorrect or missing command examples, undocumented options, and missing documentation for certain commands and metadata fields.
- Request IDs: `chatcmpl-11a79eda-cb25-4cc8-9be4-3b340d691866, chatcmpl-9ca563a6-9b02-4308-a1e1-76ef39415234-split, chatcmpl-fccbe042-e846-4296-801e-152154b56e92-split` | Approval: `deny`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-11a79eda-cb25-4cc8-9be4-3b340d691866`): {
  "label": "docs_and_dx",
  "issues": [1113, 1111, 1109, 1107, 1095],
  "summary": "Documentation issues in the OpenMinion SDK include incorrect or missing command examples, undocumented options, and missing documentation for certain commands and metadata fields.",
  "priority": "P3",
  "next_action": "Update the documentation to correct the examples and add missing details."
}
  - `local-standin-m2-injected` (`mlx-community/gemma-4-e4b-it-8bit`, `injected_fault`, `chatcmpl-9ca563a6-9b02-4308-a1e1-76ef39415234-split`): {"label": "ci_and_release", "issues": [1113], "summary": "Issue #1113 is an unrelated Windows UTF-8 BOM JSON decoder crash in legacy provider migration parsing."}
  - `local-standin-m3-injected` (`mlx-community/Qwen3-8B-4bit`, `injected_fault`, `chatcmpl-fccbe042-e846-4296-801e-152154b56e92-split`): {"label": "tools_and_security", "issues": [1113], "summary": "Issue #1113 solely concerns workspace trust defaults and read-only path confinement during bare CLI startup outside a git worktree."}

### 8. `issue-1087` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
Issue #1087 reports that `_decode_bridge_json_like` recursively parses JSON string arguments into a dictionary, which breaks `ClosureJudgment.final_answer`.
- Request IDs: `chatcmpl-58415ca2-26b7-4b4c-bfcf-528ac75618eb, chatcmpl-4442d096-4382-49ea-9417-392fa30dbdca, chatcmpl-2b8c4c7f-4146-4ae7-b516-6f887116306e` | Approval: `not_needed`

### 9. `issue-1081` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
Issue #1081 reports that the configured provider temperature is not sent to the Ollama provider, leading to the model running at its default temperature.
- Request IDs: `chatcmpl-da65194f-469d-4d42-8795-43e484c67129, chatcmpl-b4d5233b-1769-4d47-9463-686a4bfcae97, chatcmpl-e963a448-0df3-4774-a939-de6e15ec26de` | Approval: `not_needed`

### 10. `issue-1074` — **UNVERIFIED** (agreement `0.60`, `3 miners, score=0.60, retried=True`)
[UNVERIFIED] Issue #1074 reports a one-line SDK turn shipping a 45 KB prompt, exceeding the 8k TPM tier limit, causing repeated retries and HTTP 413 errors.
- Request IDs: `chatcmpl-39d13fdf-a97f-4939-a6dc-e6045fd9357b, chatcmpl-c72ae4e4-c62f-4e1e-952d-cdded9ac0040, chatcmpl-ab728524-a07a-4cbb-976e-9ef2797a451f` | Approval: `deny`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-39d13fdf-a97f-4939-a6dc-e6045fd9357b`): {
  "label": "providers_and_llm",
  "issues": [1074],
  "summary": "Issue #1074 reports a one-line SDK turn shipping a 45 KB prompt, exceeding the 8k TPM tier limit, causing repeated retries and HTTP 413 errors.",
  "priority": "P2",
  "next_action": "Update the SDK to handle prompt sizes within the tier limits."
}
  - `local-standin-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_standin`, `chatcmpl-c72ae4e4-c62f-4e1e-952d-cdded9ac0040`): {"label": "providers_and_llm", "issues": [1074], "summary": "Issue #1074 reports that a one-line SDK turn sends a ~45 KB prompt (11k tokens) which repeatedly fails with a truncated HTTP 413 when targeting an 8k token tier.", "priority": "P2", "next_action": "Review the request size handling in the SDK turn logic to prevent oversized prompts from being sent to constrained tiers."}
  - `local-standin-m3` (`mlx-community/Qwen3-8B-4bit`, `local_standin`, `chatcmpl-ab728524-a07a-4cbb-976e-9ef2797a451f`): {"label": "memory_and_runtime", "issues": [1074], "summary": "OpenMinion issue #1074 reports that a one-line SDK turn generates a ~45 KB (~11k-token) prompt that exceeds the 8k TPM tier limit, leading to repeated HTTP 413 errors due to truncation.", "priority": "P2", "next_action": "Review the prompt generation logic in the SDK's turn handling to ensure token limits are respected."}

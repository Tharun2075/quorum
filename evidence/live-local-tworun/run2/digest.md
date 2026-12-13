# Quorum Weekly Issue Digest: `openminion/openminion`

> **AI-generated issue digest; not professional, security, or legal advice. Verify critical claims against upstream source records.**

- **Session ID:** `quorum-0a1d4aef22`
- **Generated:** `2026-12-13T13:45:18.680793+00:00`
- **Counts:** `10` claims | `8` VERIFIED | `0` UNVERIFIED | `2` OVERRIDDEN | `0` FALLBACK | `0` TIMEOUT
- **Miner Roster (3 distinct models):** `local-standin-m1` -> `mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local-standin-m2` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-standin-m2-injected` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-standin-m3` -> `mlx-community/Qwen3-8B-4bit`, `local-standin-m3-injected` -> `mlx-community/Qwen3-8B-4bit`
- **Recalled from OpenMinion MemoryBundle:** Prior session `quorum-0e60f35139` checked 10 claims (bundle items=1).
- **Changed since last run (`quorum-0e60f35139`):** `cluster-docs_and_dx` UNVERIFIED -> OVERRIDDEN; `issue-1074` UNVERIFIED -> OVERRIDDEN.

## Subagent Cluster Synthesis (parent turn -> `Handoff` `delegate_cluster_summary` -> `cluster_worker` / `IssueClusterSummary`)

### `cli_and_doctor` (issues `[1103, 1098, 1097, 1089, 1088, 1082]`, via `handoff`)
- **Headline:** Various CLI and doctor commands issues in openminion
- **Key Theme:** Command behavior and error handling
- **Recommended Action:** Investigate and address the reported issues with CLI commands and doctor functionality, focusing on error handling, data consistency, and user experience improvements.

### `config_and_storage` (issues `[1075, 1066, 1055]`, via `handoff`)
- **Headline:** Configuration and storage issues related to agent model keys and JSON decoding
- **Key Theme:** Configuration parsing and storage handling
- **Recommended Action:** Review and update configuration handling to address deprecated keys, validate input formats, and ensure compatibility across platforms.

### `tools_and_security` (issues `[1116, 1105, 1104, 1086]`, via `handoff`)
- **Headline:** Tool and security issues related to argument coercion, scope validation, typo handling, and dangerous command detection
- **Key Theme:** Tool argument validation, typo handling, and security detection mechanisms
- **Recommended Action:** Investigate and fix the issues with argument coercion, scope validation, typo handling, and dangerous command detection to ensure secure and reliable tool usage

### `memory_and_runtime` (issues `[1084, 1080, 1054, 1046]`, via `handoff`)
- **Headline:** Memory and runtime issues in the system
- **Key Theme:** Memory management and runtime stability
- **Recommended Action:** Investigate and address memory leaks, ensure proper thread management, and verify daemon lifecycle handling to prevent unexpected behavior.

### `ci_and_release` (issues `[1077, 1052, 1051]`, via `handoff`)
- **Headline:** Issues related to CI/CD and release processes
- **Key Theme:** Continuous Integration and Release Management
- **Recommended Action:** Investigate and address the issues related to automatic runtime packaging, test-configs directory inclusion, and context management in the test suite.

### `docs_and_dx` (issues `[1113, 1111, 1109, 1107, 1095]`, via `handoff`)
- **Headline:** Documentation and DX issues across multiple tickets
- **Key Theme:** Documentation inaccuracies and missing information
- **Recommended Action:** Review and update the documentation to correct the mentioned issues, including command syntax, required parameters, and missing dependencies.

## Maintainer Triage Matrix (Actionable Next Steps & Decisions)

| Cluster | Priority | Affected SDK Component | Issue Links | Concrete Next Action | Triage Disposition |
|---|---|---|---|---|---|
| `providers_and_llm` | **P1 (evidence score 5: #1068 says 'crash' +3, repro in #1081 +1, 5 reports +1, voted P2 +0; voted P2 3/3)** | `openminion/modules/llm/providers/` | [#1087](https://github.com/openminion/openminion/issues/1087), [#1081](https://github.com/openminion/openminion/issues/1081), [#1074](https://github.com/openminion/openminion/issues/1074), [#1068](https://github.com/openminion/openminion/issues/1068) | (miner vote; names `openrouter` from the issues) Review and update the JSON parsing logic in the OpenRouter adapter to handle JSON strings correctly, and ensure proper configuration handling for LLM providers. | TRIAGED (VERIFIED, score=0.97) — Ready for targeted fix PR. Split, held for review: #1074. |
| `cli_and_doctor` | **P2 (evidence score 4: #1103 says 'OperationalError' +2, repro in #1103 +1, 6 reports +1, voted P2 +0; voted P2 3/3)** | `openminion/cli/ & services/health/probes.py` | [#1103](https://github.com/openminion/openminion/issues/1103), [#1098](https://github.com/openminion/openminion/issues/1098), [#1097](https://github.com/openminion/openminion/issues/1097), [#1089](https://github.com/openminion/openminion/issues/1089) | No grounded action: no miner answer named a file, function, command or issue of this cluster (retried once); start at `openminion/cli/ & services/health/probes.py`. | TRIAGED (VERIFIED, score=1.00) — Ready for targeted fix PR. |
| `config_and_storage` | **P1 (evidence score 5: #1055 says 'crash' +3, #1075 also says 'dropped' +1, repro in #1066 +1, voted P2 +0; voted P2 3/3)** | `openminion/base/config/ & storage/` | [#1075](https://github.com/openminion/openminion/issues/1075), [#1066](https://github.com/openminion/openminion/issues/1066), [#1055](https://github.com/openminion/openminion/issues/1055) | (miner vote; names `openminion/base/config` from the issues) Update the JSON parsing logic in openminion/base/config.py to handle UTF-8 BOM characters. | TRIAGED (VERIFIED, score=0.98) — Ready for targeted fix PR. |
| `tools_and_security` | **P1 (evidence score 5: #1105 says 'security-relevant' +3, #1104 also says 'silently' +1, repro in #1105 +1, voted P2 +0; voted P2 3/3)** | `openminion/modules/tool/ & policy/` | [#1116](https://github.com/openminion/openminion/issues/1116), [#1105](https://github.com/openminion/openminion/issues/1105), [#1104](https://github.com/openminion/openminion/issues/1104), [#1086](https://github.com/openminion/openminion/issues/1086) | (miner vote; names `_model_type_coercions` from the issues) Review and update `_model_type_coercions()` in `argument_repair.py`, correct typo in `min_scope` parameter, address forced tool silent drop, and enhance dangerous command detection. | TRIAGED (VERIFIED, score=0.96) — Ready for targeted fix PR. |
| `memory_and_runtime` | **P2 (evidence score 2: #1046 says 'drops' +1, repro in #1084 +1, voted P2 +0; voted P2 3/3)** | `openminion/modules/memory/ & runtime/` | [#1084](https://github.com/openminion/openminion/issues/1084), [#1080](https://github.com/openminion/openminion/issues/1080), [#1054](https://github.com/openminion/openminion/issues/1054), [#1046](https://github.com/openminion/openminion/issues/1046) | (miner consensus; names `#1084` from the issues) Issues #1084, #1080, #1054, and #1046 in the OpenMinion SDK pertain to memory management and runtime behavior, including thread replay, memory block issues, daemon persistence, and HTTP handler bugs. | TRIAGED (VERIFIED, score=1.00) — Ready for targeted fix PR. |
| `ci_and_release` | **P2 (evidence score 3: #1051 says 'AttributeError' +2, repro in #1051 +1, voted P2 +0; voted P2 3/3)** | `.github/workflows/ & packaging/` | [#1077](https://github.com/openminion/openminion/issues/1077), [#1052](https://github.com/openminion/openminion/issues/1052), [#1051](https://github.com/openminion/openminion/issues/1051) | (miner consensus; names `#1077` from the issues) CI and release issues include #1077 for runtime packaging dispatch, #1052 for missing test-configs directory, and #1051 for opt-in closed run test failures. | TRIAGED (VERIFIED, score=1.00) — Ready for targeted fix PR. |
| `docs_and_dx` | **P3 (evidence score -2: 5 reports +1, docs cluster -2, voted P3 -1; voted P3 1/3)** | `docs/` | [#1113](https://github.com/openminion/openminion/issues/1113), [#1111](https://github.com/openminion/openminion/issues/1111), [#1109](https://github.com/openminion/openminion/issues/1109), [#1107](https://github.com/openminion/openminion/issues/1107) | (retry by mlx-community/Qwen2.5-VL-7B-Instruct-8bit; names `examples/skills/security-reviewer-readonly/skill.md` from the issues) examples/skills/security-reviewer-readonly/SKILL.md | OVERRIDE/HOLD — miners split (score=0.20 < 0.67); an operator allowed it once (`OVERRIDDEN`), not consensus-verified; human-owned. |

## Claims

### 1. `cluster-providers_and_llm` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
Issues in the OpenMinion SDK related to LLM providers and their integration, including JSON parsing bugs, configuration miscommunication, prompt size limitations, and network connection issues.
- Request IDs: `chatcmpl-0e995041-b3a7-4c31-b05d-6a72d11cba2c, chatcmpl-92075638-87de-47dc-ac7c-6be111f54e78, chatcmpl-c1407e8e-89b2-4c8a-a3ce-42d0b53a78fa` | Approval: `not_needed`

### 2. `cluster-cli_and_doctor` — **VERIFIED** (agreement `1.00`, `3 miners, score=1.00, retried=False`)
CLI commands for storage verification and migration, doctor checks, and model views are inconsistent and incomplete, with issues in version 0.1.24-0.1.26 and dev branch.
- Request IDs: `chatcmpl-cbb35fdb-c294-4a44-9ad6-c2bf82635d0e, chatcmpl-8e816d55-9ae6-47ff-bb66-95623dabda41, chatcmpl-9ed09436-6633-4043-bab8-0884e5cb0719` | Approval: `not_needed`

### 3. `cluster-config_and_storage` — **VERIFIED** (agreement `0.98`, `3 miners, score=0.98, retried=False`)
The configuration subsystem has issues with silently dropping unsupported agent model keys (#1075), legacy provider configuration parsing (#1066), and crashing on Windows due to UTF-8 BOM in JSON files (#1055).
- Request IDs: `chatcmpl-7b09231e-de78-4b53-9423-2624188bf954, chatcmpl-cb2d9f53-df24-4ef0-8b12-f09f873ad523, chatcmpl-f9bf4ea0-aeed-48d4-980f-3452b3739a1f` | Approval: `not_needed`

### 4. `cluster-tools_and_security` — **VERIFIED** (agreement `0.96`, `3 miners, score=0.96, retried=False`)
Security and tooling issues in OpenMinion SDK, including JSON coercion bugs, typo-related tool misclassification, forced tool silent drop, and dangerous command detection limitations.
- Request IDs: `chatcmpl-1c745134-148e-4e57-8b7b-34f91a6c45ae, chatcmpl-4ed60e67-0ada-4651-8e90-9f5a5b929794, chatcmpl-98f4867d-16ce-4c78-a727-afba26e6e2e0` | Approval: `not_needed`

### 5. `cluster-memory_and_runtime` — **VERIFIED** (agreement `1.00`, `3 miners, score=1.00, retried=False`)
Issues #1084, #1080, #1054, and #1046 in the OpenMinion SDK pertain to memory management and runtime behavior, including thread replay, memory block issues, daemon persistence, and HTTP handler bugs.
- Request IDs: `chatcmpl-9ef76131-9f3d-477e-a9a1-c5bcbe3f54ad, chatcmpl-1d4a2665-dfbe-48d2-b284-e945298a2e28, chatcmpl-6d28bcbf-3dc4-4356-b77f-1db3bd60ac95` | Approval: `not_needed`

### 6. `cluster-ci_and_release` — **VERIFIED** (agreement `1.00`, `3 miners, score=1.00, retried=False`)
CI and release issues include #1077 for runtime packaging dispatch, #1052 for missing test-configs directory, and #1051 for opt-in closed run test failures.
- Request IDs: `chatcmpl-24c0f922-b9c3-4eab-8813-fe45c0963f6b, chatcmpl-a6e0ad3a-46c8-46f5-abfa-4f59e83d639d, chatcmpl-1bc78b99-ea07-46d1-8e06-89876f9a55de` | Approval: `not_needed`

### 7. `cluster-docs_and_dx` — **OVERRIDDEN** (agreement `0.20`, `3 miners, score=0.20, retried=True`)
[OVERRIDDEN] Documentation issues in the OpenMinion SDK include incorrect or missing command examples, undocumented options, and missing documentation for certain commands and metadata fields. (operator allow_once at score 0.20 < 0.67; not consensus)
- Request IDs: `chatcmpl-a22125fc-64fe-4d15-9bec-0ad2622ca613, chatcmpl-35425235-45d7-4fe0-b56e-7b35d3a84b0b-split, chatcmpl-2b13cbb8-f6e7-4602-b022-425943c5b26e-split` | Approval: `allow_once`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-a22125fc-64fe-4d15-9bec-0ad2622ca613`): {
  "label": "docs_and_dx",
  "issues": [1113, 1111, 1109, 1107, 1095],
  "summary": "Documentation issues in the OpenMinion SDK include incorrect or missing command examples, undocumented options, and missing documentation for certain commands and metadata fields.",
  "priority": "P3",
  "next_action": "Update the documentation to correct the examples and add missing details."
}
  - `local-standin-m2-injected` (`mlx-community/gemma-4-e4b-it-8bit`, `injected_fault`, `chatcmpl-35425235-45d7-4fe0-b56e-7b35d3a84b0b-split`): {"label": "ci_and_release", "issues": [1113], "summary": "Issue #1113 is an unrelated Windows UTF-8 BOM JSON decoder crash in legacy provider migration parsing."}
  - `local-standin-m3-injected` (`mlx-community/Qwen3-8B-4bit`, `injected_fault`, `chatcmpl-2b13cbb8-f6e7-4602-b022-425943c5b26e-split`): {"label": "tools_and_security", "issues": [1113], "summary": "Issue #1113 solely concerns workspace trust defaults and read-only path confinement during bare CLI startup outside a git worktree."}

### 8. `issue-1087` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
Issue #1087 reports that `_decode_bridge_json_like` recursively parses JSON string arguments into a dictionary, which breaks `ClosureJudgment.final_answer`.
- Request IDs: `chatcmpl-d7fb4e7b-df36-48ec-b88a-9f66ee4037d4, chatcmpl-09f99b03-73d8-47bb-a3a0-5ceb5e79c880, chatcmpl-63f9599a-7ace-4869-8d81-fbc6a7ede4b9` | Approval: `not_needed`

### 9. `issue-1081` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
Issue #1081 reports that the configured provider temperature is not sent to the Ollama provider, leading to the model running at its default temperature.
- Request IDs: `chatcmpl-d8887e9d-a9ee-448d-843d-86b64e751f0b, chatcmpl-27d523bc-98af-4ee4-aaa1-6a7dc40042f1, chatcmpl-a5e6b6d2-5c10-4f6f-92d7-04fd2434e71e` | Approval: `not_needed`

### 10. `issue-1074` — **OVERRIDDEN** (agreement `0.60`, `3 miners, score=0.60, retried=True`)
[OVERRIDDEN] Issue #1074 reports a one-line SDK turn shipping a 45 KB prompt, exceeding the 8k TPM tier limit, causing repeated retries and HTTP 413 errors. (operator allow_once at score 0.60 < 0.67; not consensus)
- Request IDs: `chatcmpl-a9087e84-dc09-4c02-93fe-d055f29ea6c9, chatcmpl-fb40cc33-095e-4429-91ff-950b3c5081ab, chatcmpl-ab337bd6-2773-4489-90f5-c41f6a808d7a` | Approval: `allow_once`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-a9087e84-dc09-4c02-93fe-d055f29ea6c9`): {
  "label": "providers_and_llm",
  "issues": [1074],
  "summary": "Issue #1074 reports a one-line SDK turn shipping a 45 KB prompt, exceeding the 8k TPM tier limit, causing repeated retries and HTTP 413 errors.",
  "priority": "P2",
  "next_action": "Update the SDK to handle prompt sizes within the tier limits."
}
  - `local-standin-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_standin`, `chatcmpl-fb40cc33-095e-4429-91ff-950b3c5081ab`): {"label": "providers_and_llm", "issues": [1074], "summary": "Issue #1074 reports that a one-line SDK turn sends a ~45 KB prompt (11k tokens) which repeatedly fails with a truncated HTTP 413 error against an 8k token tier.", "priority": "P2", "next_action": "Review the request size handling in the SDK turn logic to prevent oversized prompts from being sent to the provider."}
  - `local-standin-m3` (`mlx-community/Qwen3-8B-4bit`, `local_standin`, `chatcmpl-ab337bd6-2773-4489-90f5-c41f6a808d7a`): {"label": "memory_and_runtime", "issues": [1074], "summary": "OpenMinion issue #1074 reports that a one-line SDK turn generates a ~45 KB (~11k-token) prompt that exceeds the 8k TPM tier limit, leading to repeated HTTP 413 errors due to truncation.", "priority": "P2", "next_action": "Review the prompt generation logic in the SDK's turn handling to ensure token limits are respected."}

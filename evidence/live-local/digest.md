# Quorum Weekly Issue Digest: `openminion/openminion`

> **AI-generated issue digest; not professional, security, or legal advice. Verify critical claims against upstream source records.**

- **Session ID:** `quorum-77cfceb6a3`
- **Generated:** `2026-12-13T13:29:07.469751+00:00`
- **Counts:** `10` claims | `8` VERIFIED | `2` UNVERIFIED | `0` OVERRIDDEN | `0` FALLBACK | `0` TIMEOUT
- **Miner Roster (3 distinct models):** `local-standin-m1` -> `mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local-standin-m2` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-standin-m2-injected` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-standin-m3` -> `mlx-community/Qwen3-8B-4bit`, `local-standin-m3-injected` -> `mlx-community/Qwen3-8B-4bit`

## Subagent Cluster Synthesis (parent turn -> `Handoff` `delegate_cluster_summary` -> `cluster_worker` / `IssueClusterSummary`)

### `cli_and_doctor` (issues `[1103, 1098, 1097, 1089, 1088, 1082]`, via `handoff`)
- **Headline:** Various CLI and doctor commands have issues related to storage, configuration, and output formatting
- **Key Theme:** CLI functionality and database consistency issues
- **Recommended Action:** Investigate and resolve database schema mismatches, ensure storage commands handle in-memory databases correctly, and verify CLI output formatting for JSON commands.

### `config_and_storage` (issues `[1075, 1066, 1055]`, via `handoff`)
- **Headline:** Configuration and storage issues related to config parsing and handling
- **Key Theme:** Configuration parsing and storage handling
- **Recommended Action:** Review and update configuration handling to address deprecated keys, error handling, and UTF-8 BOM issues in JSON files.

### `tools_and_security` (issues `[1116, 1105, 1104, 1086]`, via `handoff`)
- **Headline:** Tool and security issues related to argument coercion, scope validation, typo handling, and dangerous command detection
- **Key Theme:** Tool argument validation, typo handling, and security detection mechanisms
- **Recommended Action:** Investigate and fix the issues with argument coercion, scope validation, typo handling, and dangerous command detection to ensure robust and secure tool usage

### `memory_and_runtime` (issues `[1084, 1080, 1054, 1046]`, via `handoff`)
- **Headline:** Memory and runtime issues in the system
- **Key Theme:** Memory management and daemon behavior
- **Recommended Action:** Investigate and address memory leaks, ensure proper daemon lifecycle management, and validate HTTP request handling for stability.

### `ci_and_release` (issues `[1077, 1052, 1051]`, via `handoff`)
- **Headline:** Issues related to CI/CD and release processes
- **Key Theme:** Continuous Integration and Release Management
- **Recommended Action:** Investigate and address the issues related to automatic runtime packaging, test-configs directory inclusion, and the opt-in closed run test failures.

### `docs_and_dx` (issues `[1113, 1111, 1109, 1107, 1095]`, via `handoff`)
- **Headline:** Documentation and DX issues in openminion and related tools
- **Key Theme:** Documentation inaccuracies and missing information
- **Recommended Action:** Update documentation to reflect correct commands, parameters, and dependencies, and ensure all relevant metadata is properly documented.

## Maintainer Triage Matrix (Actionable Next Steps & Decisions)

| Cluster | Priority | Affected SDK Component | Issue Links | Concrete Next Action | Triage Disposition |
|---|---|---|---|---|---|
| `providers_and_llm` | **P1 (evidence score 5: #1068 says 'crash' +3, repro in #1081 +1, 5 reports +1, voted P2 +0; voted P2 3/3)** | `openminion/modules/llm/providers/` | [#1087](https://github.com/openminion/openminion/issues/1087), [#1081](https://github.com/openminion/openminion/issues/1081), [#1074](https://github.com/openminion/openminion/issues/1074), [#1068](https://github.com/openminion/openminion/issues/1068) | (miner vote; names `openrouter` from the issues) Review the JSON decoding logic in the OpenRouter adapter and the ClosureJudgment class to ensure compatibility with JSON strings. | TRIAGED (VERIFIED, score=0.96) — Ready for targeted fix PR. Split, held for review: #1074. |
| `cli_and_doctor` | **P2 (evidence score 4: #1103 says 'OperationalError' +2, repro in #1103 +1, 6 reports +1, voted P2 +0; voted P2 3/3)** | `openminion/cli/ & services/health/probes.py` | [#1103](https://github.com/openminion/openminion/issues/1103), [#1098](https://github.com/openminion/openminion/issues/1098), [#1097](https://github.com/openminion/openminion/issues/1097), [#1089](https://github.com/openminion/openminion/issues/1089) | No grounded action: no miner answer named a file, function, command or issue of this cluster (retried once); start at `openminion/cli/ & services/health/probes.py`. | TRIAGED (VERIFIED, score=1.00) — Ready for targeted fix PR. |
| `config_and_storage` | **P1 (evidence score 5: #1055 says 'crash' +3, #1075 also says 'dropped' +1, repro in #1066 +1, voted P2 +0; voted P2 3/3)** | `openminion/base/config/ & storage/` | [#1075](https://github.com/openminion/openminion/issues/1075), [#1066](https://github.com/openminion/openminion/issues/1066), [#1055](https://github.com/openminion/openminion/issues/1055) | (miner vote; names `openminion/base/config` from the issues) Update the config parsing logic in openminion/base/config.py to handle UTF-8 BOM, deprecated agent.provider, and agent.model key migration. | TRIAGED (VERIFIED, score=0.98) — Ready for targeted fix PR. |
| `tools_and_security` | **P1 (evidence score 5: #1105 says 'security-relevant' +3, #1104 also says 'silently' +1, repro in #1105 +1, voted P2 +0; voted P2 3/3)** | `openminion/modules/tool/ & policy/` | [#1116](https://github.com/openminion/openminion/issues/1116), [#1105](https://github.com/openminion/openminion/issues/1105), [#1104](https://github.com/openminion/openminion/issues/1104), [#1086](https://github.com/openminion/openminion/issues/1086) | (miner vote; names `_model_type_coercions` from the issues) Review and update `_model_type_coercions()` in `argument_repair.py`, correct typo in `min_scope` parameter, address forced tool silent drop, and enhance dangerous command detection. | TRIAGED (VERIFIED, score=0.96) — Ready for targeted fix PR. |
| `memory_and_runtime` | **P2 (evidence score 2: #1046 says 'drops' +1, repro in #1084 +1, voted P2 +0; voted P2 3/3)** | `openminion/modules/memory/ & runtime/` | [#1084](https://github.com/openminion/openminion/issues/1084), [#1080](https://github.com/openminion/openminion/issues/1080), [#1054](https://github.com/openminion/openminion/issues/1054), [#1046](https://github.com/openminion/openminion/issues/1046) | (miner consensus; names `#1084` from the issues) Issues #1084, #1080, #1054, and #1046 in the OpenMinion SDK pertain to memory management and runtime behavior, including thread replay, memory block issues, daemon persistence, and HTTP handler bugs. | TRIAGED (VERIFIED, score=1.00) — Ready for targeted fix PR. |
| `ci_and_release` | **P2 (evidence score 3: #1051 says 'AttributeError' +2, repro in #1051 +1, voted P2 +0; voted P2 3/3)** | `.github/workflows/ & packaging/` | [#1077](https://github.com/openminion/openminion/issues/1077), [#1052](https://github.com/openminion/openminion/issues/1052), [#1051](https://github.com/openminion/openminion/issues/1051) | (miner consensus; names `#1077` from the issues) CI and release issues include #1077 for runtime packaging dispatch, #1052 for missing test-configs directory, and #1051 for opt-in closed run test failures. | TRIAGED (VERIFIED, score=1.00) — Ready for targeted fix PR. |
| `docs_and_dx` | **P3 (evidence score -2: 5 reports +1, docs cluster -2, voted P3 -1; voted P3 1/3)** | `docs/` | [#1113](https://github.com/openminion/openminion/issues/1113), [#1111](https://github.com/openminion/openminion/issues/1111), [#1109](https://github.com/openminion/openminion/issues/1109), [#1107](https://github.com/openminion/openminion/issues/1107) | (retry by mlx-community/Qwen2.5-VL-7B-Instruct-8bit; names `examples/skills/security-reviewer-readonly/skill.md` from the issues) examples/skills/security-reviewer-readonly/SKILL.md | HOLD — miner decision split (score=0.20 < threshold=0.67; majority label=docs_and_dx; dissenting=local-standin-m2-injected=ci_and_release, local-standin-m3-injected=tools_and_security) (`UNVERIFIED`; human review required). |

## Claims

### 1. `cluster-providers_and_llm` — **VERIFIED** (agreement `0.96`, `3 miners, score=0.96, retried=False`)
The providers_and_llm subsystem has issues with JSON parsing, temperature configuration, prompt size limits, IPv6 proxy handling, and closure judgment failures, affecting issue numbers 1050, 1068, 1074, 1081, and 1087.
- Request IDs: `chatcmpl-3594dda2-9970-49c0-84ea-3dd394b0188e, chatcmpl-5e7409b0-b979-4c4b-894a-1d3a6a15ac94, chatcmpl-9de3df09-618e-4443-81cf-a0b341f43c4e` | Approval: `not_needed`

### 2. `cluster-cli_and_doctor` — **VERIFIED** (agreement `1.00`, `3 miners, score=1.00, retried=False`)
CLI commands for storage verification and migration, doctor checks, and model views are inconsistent and incomplete, with issues in version 0.1.24-0.1.26 and dev branch.
- Request IDs: `chatcmpl-4d4acb2a-4a16-4270-a8a2-fbbcbae81603, chatcmpl-a2b20c5e-e466-40ff-a1de-2a113b1e40f9, chatcmpl-be409a05-f30b-4009-99bc-5b8e1dc4b218` | Approval: `not_needed`

### 3. `cluster-config_and_storage` — **VERIFIED** (agreement `0.98`, `3 miners, score=0.98, retried=False`)
The config_and_storage subsystem has issues with agent model key handling, legacy provider error, and UTF-8 BOM causing JSONDecodeError on Windows in version 0.1.25.
- Request IDs: `chatcmpl-abd2fc0e-b6a1-433f-bd02-15c4c86d17ed, chatcmpl-6d78bb98-93b0-4d3a-88e5-06209bbcfffb, chatcmpl-119df266-212a-423a-a3e1-b23ffa50bb65` | Approval: `not_needed`

### 4. `cluster-tools_and_security` — **VERIFIED** (agreement `0.96`, `3 miners, score=0.96, retried=False`)
Security and tooling issues in OpenMinion SDK, including JSON coercion bugs, typo-related tool misclassification, forced tool silent drop, and dangerous command detection limitations.
- Request IDs: `chatcmpl-3fa9961c-0355-4d9d-82ad-8208f768e173, chatcmpl-8c1aad99-558a-4318-bff3-cf2c4858c193, chatcmpl-f6406edb-6e28-4786-b0b0-544b0e6fa53f` | Approval: `not_needed`

### 5. `cluster-memory_and_runtime` — **VERIFIED** (agreement `1.00`, `3 miners, score=1.00, retried=False`)
Issues #1084, #1080, #1054, and #1046 in the OpenMinion SDK pertain to memory management and runtime behavior, including thread replay, memory block issues, daemon persistence, and HTTP handler bugs.
- Request IDs: `chatcmpl-08ed4cbe-2420-4ed2-9f96-7b786596f723, chatcmpl-40502d8a-1b1c-472b-b1ca-85016ed86e85, chatcmpl-972e701b-ee91-48e9-9eed-633a9794c98c` | Approval: `not_needed`

### 6. `cluster-ci_and_release` — **VERIFIED** (agreement `1.00`, `3 miners, score=1.00, retried=False`)
CI and release issues include #1077 for runtime packaging dispatch, #1052 for missing test-configs directory, and #1051 for opt-in closed run test failures.
- Request IDs: `chatcmpl-abfe0457-e6d6-4309-b5a3-00eea214a9b3, chatcmpl-9db1d722-d6d5-4654-8c1b-60215781311e, chatcmpl-c4ef1cda-6d8d-4862-ab71-bfa09ec9ac49` | Approval: `not_needed`

### 7. `cluster-docs_and_dx` — **UNVERIFIED** (agreement `0.20`, `3 miners, score=0.20, retried=True`)
[UNVERIFIED] Documentation issues in the OpenMinion SDK include incorrect or missing command examples, undocumented options, and missing documentation for certain commands and metadata fields.
- Request IDs: `chatcmpl-8bcfc183-f588-4f50-9066-3ed57e2fa51c, chatcmpl-3f4e5b9e-0a63-401b-976a-27320a7f2e68-split, chatcmpl-5299c601-622e-4488-8ecb-6a202575de54-split` | Approval: `deny`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-8bcfc183-f588-4f50-9066-3ed57e2fa51c`): {
  "label": "docs_and_dx",
  "issues": [1113, 1111, 1109, 1107, 1095],
  "summary": "Documentation issues in the OpenMinion SDK include incorrect or missing command examples, undocumented options, and missing documentation for certain commands and metadata fields.",
  "priority": "P3",
  "next_action": "Update the documentation to correct the examples and add missing details."
}
  - `local-standin-m2-injected` (`mlx-community/gemma-4-e4b-it-8bit`, `injected_fault`, `chatcmpl-3f4e5b9e-0a63-401b-976a-27320a7f2e68-split`): {"label": "ci_and_release", "issues": [1113], "summary": "Issue #1113 is an unrelated Windows UTF-8 BOM JSON decoder crash in legacy provider migration parsing."}
  - `local-standin-m3-injected` (`mlx-community/Qwen3-8B-4bit`, `injected_fault`, `chatcmpl-5299c601-622e-4488-8ecb-6a202575de54-split`): {"label": "tools_and_security", "issues": [1113], "summary": "Issue #1113 solely concerns workspace trust defaults and read-only path confinement during bare CLI startup outside a git worktree."}

### 8. `issue-1087` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
Issue #1087 reports that `_decode_bridge_json_like` recursively parses JSON string arguments into a dictionary, which breaks `ClosureJudgment.final_answer`.
- Request IDs: `chatcmpl-a36c350f-94d7-42b3-a8b2-2c4e3b08e220, chatcmpl-242bb3fe-cdcd-46cb-bdc9-8ad2683e51bc, chatcmpl-682dbef3-95b3-44b9-ab6f-160d0c8cbaff` | Approval: `not_needed`

### 9. `issue-1081` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
OpenMinion issue #1081 reports that the configured provider temperature in `agents.json` is not applied when using the Ollama provider, leading to the model running at its default temperature instead of the specified value.
- Request IDs: `chatcmpl-f31179ab-fabb-44dc-b881-5d26aff15535, chatcmpl-b2768c82-c506-4d3c-b081-d3ee59a27c43, chatcmpl-23b16f78-dc26-4f36-8191-9701921e777c` | Approval: `not_needed`

### 10. `issue-1074` — **UNVERIFIED** (agreement `0.60`, `3 miners, score=0.60, retried=True`)
[UNVERIFIED] Issue #1074 reports a one-line SDK turn shipping a 45 KB prompt, exceeding the 8k TPM tier limit, causing repeated retries and HTTP 413 errors.
- Request IDs: `chatcmpl-2dfea52b-18a5-46f3-ba96-34da17332563, chatcmpl-44e21f47-3cfb-4b69-811a-e0c9e52c048f, chatcmpl-f2f806a5-b176-4064-b7aa-c3b5157f80c1` | Approval: `deny`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-2dfea52b-18a5-46f3-ba96-34da17332563`): {
  "label": "providers_and_llm",
  "issues": [1074],
  "summary": "Issue #1074 reports a one-line SDK turn shipping a 45 KB prompt, exceeding the 8k TPM tier limit, causing repeated retries and HTTP 413 errors.",
  "priority": "P2",
  "next_action": "Update the SDK to handle prompt sizes within the tier limits."
}
  - `local-standin-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_standin`, `chatcmpl-44e21f47-3cfb-4b69-811a-e0c9e52c048f`): {"label": "providers_and_llm", "issues": [1074], "summary": "Issue #1074 reports that a one-line SDK turn sends a ~45 KB prompt (11k tokens) which repeatedly fails with a truncated HTTP 413 when hitting an 8k token tier.", "priority": "P2", "next_action": "Review the request size handling in the SDK turn logic to prevent oversized prompts from being sent to the provider."}
  - `local-standin-m3` (`mlx-community/Qwen3-8B-4bit`, `local_standin`, `chatcmpl-f2f806a5-b176-4064-b7aa-c3b5157f80c1`): {"label": "memory_and_runtime", "issues": [1074], "summary": "OpenMinion issue #1074 reports that a one-line SDK turn generates a ~45 KB (~11k-token) prompt that exceeds the 8k TPM tier limit, leading to repeated HTTP 413 errors due to truncation.", "priority": "P2", "next_action": "Review the prompt generation logic in the SDK's turn handling to ensure token limits are respected."}

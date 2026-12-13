# Quorum Weekly Issue Digest: `openminion/openminion`

> **AI-generated issue digest; not professional, security, or legal advice. Verify critical claims against upstream source records.**

- **Session ID:** `quorum-5d609e7797`
- **Generated:** `2026-12-13T10:18:42.289865+00:00`
- **Counts:** `10` claims | `6` VERIFIED | `4` UNVERIFIED | `0` FALLBACK | `0` TIMEOUT
- **Miner Roster (3 distinct models):** `local-fallback-m1` -> `mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local-fallback-m2` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-fallback-m2-injected` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-fallback-m3` -> `mlx-community/Qwen3-8B-4bit`, `local-fallback-m3-injected` -> `mlx-community/Qwen3-8B-4bit`

## Subagent Cluster Synthesis (parent turn -> `Handoff` `delegate_cluster_summary` -> `cluster_worker` / `IssueClusterSummary`)

### `cli_and_doctor` (issues `[1103, 1098, 1097, 1089, 1088, 1082]`, via `handoff`)
- **Headline:** Various CLI and doctor commands have issues related to storage, configuration, and output formatting
- **Key Theme:** CLI functionality and error handling
- **Recommended Action:** Investigate and resolve the reported issues with the CLI commands, particularly focusing on storage verification, error handling, and output formatting.

### `config_and_storage` (issues `[1075, 1066, 1055]`, via `handoff`)
- **Headline:** Configuration and storage issues related to agent model keys and JSON decoding
- **Key Theme:** Configuration parsing and storage handling
- **Recommended Action:** Review and update configuration handling to address deprecated keys, validate input formats, and ensure compatibility across platforms.

### `tools_and_security` (issues `[1116, 1105, 1104, 1086]`, via `handoff`)
- **Headline:** Tool and security issues related to argument coercion, scope validation, typo handling, and dangerous command detection
- **Key Theme:** Tool argument validation, scope constraints, typo resilience, and command safety
- **Recommended Action:** Investigate and address each issue individually: validate argument coercion, enforce scope constraints, improve typo detection, and enhance dangerous command detection mechanisms.

### `memory_and_runtime` (issues `[1084, 1080, 1054, 1046]`, via `handoff`)
- **Headline:** Memory and runtime issues in the system
- **Key Theme:** Memory management and runtime stability
- **Recommended Action:** Investigate and address memory leaks, ensure proper thread management, and stabilize the daemon serve process to prevent unexpected behavior.

### `ci_and_release` (issues `[1077, 1052, 1051]`, via `handoff`)
- **Headline:** CI/Release pipeline issues affecting test execution and packaging
- **Key Theme:** Continuous Integration and Release Pipeline Stability
- **Recommended Action:** Investigate and resolve the issues with test-configs directory inclusion, restore automatic packaging dispatch, and address the missing context_llm_call_id in the test_self_improvement_product_loop.

## Maintainer Triage Matrix (Actionable Next Steps & Decisions)

| Cluster | Priority | Affected SDK Component | Issue Links | Concrete Next Action | Triage Disposition |
|---|---|---|---|---|---|
| `providers_and_llm` | **P2 (voted 3/3)** | `openminion/modules/llm/providers/` | [#1087](https://github.com/openminion/openminion/issues/1087), [#1081](https://github.com/openminion/openminion/issues/1081), [#1074](https://github.com/openminion/openminion/issues/1074), [#1068](https://github.com/openminion/openminion/issues/1068) | (miner vote) Review and update the JSON parsing logic in the LLM provider to avoid recursive parsing and ensure proper handling of JSON strings as strings. | TRIAGED (VERIFIED, score=0.96) — Ready for targeted fix PR. Split, held for review: #1074. |
| `cli_and_doctor` | **P2 (voted 3/3)** | `openminion/cli/ & services/health/probes.py` | [#1103](https://github.com/openminion/openminion/issues/1103), [#1098](https://github.com/openminion/openminion/issues/1098), [#1097](https://github.com/openminion/openminion/issues/1097), [#1089](https://github.com/openminion/openminion/issues/1089) | (miner vote) Review and fix the storage verification logic in the cli module to handle SQLite file paths and error checks correctly. | TRIAGED (VERIFIED, score=0.96) — Ready for targeted fix PR. |
| `config_and_storage` | **P2 (voted 2/3)** | `openminion/base/config/ & storage/` | [#1075](https://github.com/openminion/openminion/issues/1075), [#1066](https://github.com/openminion/openminion/issues/1066), [#1055](https://github.com/openminion/openminion/issues/1055) | (miner vote) Update the configuration handling to properly validate and handle agent keys and provider overrides, and address the JSONDecodeError crash due to UTF-8 BOM in Windows. | HOLD — miner decision split (score=0.65 < threshold=0.67; majority label=config_and_storage; dissenting=local-fallback-m3 same label, priority P1 vs P2) (`UNVERIFIED`; human review required). |
| `tools_and_security` | **P2 (voted 2/3)** | `openminion/modules/tool/ & policy/` | [#1116](https://github.com/openminion/openminion/issues/1116), [#1105](https://github.com/openminion/openminion/issues/1105), [#1104](https://github.com/openminion/openminion/issues/1104), [#1086](https://github.com/openminion/openminion/issues/1086) | (miner vote) Update documentation and fix JSON coercion in the SDK's tool arguments handling. | HOLD — miner decision split (score=0.63 < threshold=0.67; majority label=tools_and_security; dissenting=local-fallback-m3 same label, cited [1084, 1086, 1104, 1105, 1116] vs [1086, 1104, 1105, 1116]; priority P1 vs P2) (`UNVERIFIED`; human review required). |
| `memory_and_runtime` | **P2 (voted 3/3)** | `openminion/modules/memory/ & runtime/` | [#1084](https://github.com/openminion/openminion/issues/1084), [#1080](https://github.com/openminion/openminion/issues/1080), [#1054](https://github.com/openminion/openminion/issues/1054), [#1046](https://github.com/openminion/openminion/issues/1046) | (miner vote) Review and update the thread management logic in the brain subsystem (#1084), optimize memory handling (#1080), ensure daemon persistence is properly managed (#1054), and refine the A2AHTTPRequestHandler (#1046). | TRIAGED (VERIFIED, score=0.95) — Ready for targeted fix PR. |
| `ci_and_release` | **P2 (voted 3/3)** | `.github/workflows/ & packaging/` | [#1077](https://github.com/openminion/openminion/issues/1077), [#1052](https://github.com/openminion/openminion/issues/1052), [#1051](https://github.com/openminion/openminion/issues/1051) | (miner vote) Update CI scripts to handle missing test-configs directory and ensure all tests pass on clean checkout. | TRIAGED (VERIFIED, score=0.95) — Ready for targeted fix PR. |
| `docs_and_dx` | **P3 (voted 1/3)** | `docs/` | [#1113](https://github.com/openminion/openminion/issues/1113), [#1111](https://github.com/openminion/openminion/issues/1111), [#1109](https://github.com/openminion/openminion/issues/1109), [#1107](https://github.com/openminion/openminion/issues/1107) | (miner vote) Update the SDK documentation to correct the command examples and add documentation for the metadata fields. | HOLD — miner decision split (score=0.20 < threshold=0.67; majority label=docs_and_dx; dissenting=local-fallback-m2-injected=ci_and_release, local-fallback-m3-injected=tools_and_security) (`UNVERIFIED`; human review required). |

## Claims

### 1. `cluster-providers_and_llm` — **VERIFIED** (agreement `0.96`, `3 miners, score=0.96, retried=False`)
Issues in the OpenMinion SDK's LLM providers and JSON handling, including recursive parsing, missing configuration parameters, prompt truncation, and invalid port handling.
- Request IDs: `chatcmpl-ce36c7b4-ac75-4f2d-a2b4-415cfbf300a5, chatcmpl-ba661649-2851-4a91-aed8-9a4de0715758, chatcmpl-a7072587-c94e-41f0-8802-0aa6af203835` | Approval: `not_needed`

### 2. `cluster-cli_and_doctor` — **VERIFIED** (agreement `0.96`, `3 miners, score=0.96, retried=False`)
The cli_and_doctor subsystem has multiple issues related to command-line interface functionality and diagnostics, including errors in storage verification, incorrect exit codes, and JSON output problems.
- Request IDs: `chatcmpl-c2af232a-2806-4969-bba8-f189f4eb8ec6, chatcmpl-2e12b478-b09a-4cd4-9ed7-17b4cad5ccd0, chatcmpl-28f291c7-2142-42b5-8fc1-91b35100b63b` | Approval: `not_needed`

### 3. `cluster-config_and_storage` — **UNVERIFIED** (agreement `0.65`, `3 miners, score=0.65, retried=True`)
[UNVERIFIED] Issues #1075, #1066, and #1055 in the OpenMinion SDK relate to configuration and storage, specifically handling unsupported agent keys, legacy provider errors, and UTF-8 BOM in JSON config files.
- Request IDs: `chatcmpl-10ca6974-4949-4c52-9547-82b92ecf639d, chatcmpl-72ac9bbe-2753-4462-bd80-4be028a0a3c5, chatcmpl-d1171a6f-7eba-4630-9e1b-f757116cfb09` | Approval: `deny`
- Attached Miner Outputs:
  - `local-fallback-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_fallback`, `chatcmpl-10ca6974-4949-4c52-9547-82b92ecf639d`): {
  "label": "config_and_storage",
  "issues": [1075, 1066, 1055],
  "summary": "Issues #1075, #1066, and #1055 in the OpenMinion SDK relate to configuration and storage, specifically handling unsupported agent keys, legacy provider errors, and UTF-8 BOM in JSON config files.",
  "priority": "P2",
  "next_action": "Update the configuration handling to properly validate and handle agent keys and provider overrides, and address the JSONDecodeError crash due to UTF-8 BOM in Windows."
}
  - `local-fallback-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-72ac9bbe-2753-4462-bd80-4be028a0a3c5`): {"label": "config_and_storage", "issues": [1075, 1066, 1055], "summary": "The config subsystem has issues with silently dropping unsupported agent model keys (#1075), legacy provider configuration handling (#1066), and JSON decoding crashes due to UTF-8 BOM in config files (#1055).", "priority": "P2", "next_action": "Update OpenMinionConfig.from_dict() to explicitly handle or reject the legacy 'provider' key as per issue #1066."}
  - `local-fallback-m3` (`mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-d1171a6f-7eba-4630-9e1b-f757116cfb09`): {"label": "config_and_storage", "issues": [1055, 1066, 1075], "summary": "The config_and_storage subsystem has issues with config key handling and UTF-8 BOM decoding causing crashes on Windows (issues #1055, #1066, #1075).", "priority": "P1", "next_action": "Fix JSONDecodeError handling in config parsing and update legacy provider error messages in OpenMinionConfig.from_dict()"}

### 4. `cluster-tools_and_security` — **UNVERIFIED** (agreement `0.63`, `3 miners, score=0.63, retried=True`)
[UNVERIFIED] The OpenMinion SDK exhibits multiple security and tooling issues, including JSON coercion failures, typo-induced misclassification, and inadequate command detection.
- Request IDs: `chatcmpl-422dc4db-1b27-439e-9002-3391aa7b18e0, chatcmpl-beb5094a-cf74-4abb-9e40-fd56dfc0092a, chatcmpl-00224c06-8484-4332-92a6-192f6fffcf4e` | Approval: `deny`
- Attached Miner Outputs:
  - `local-fallback-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_fallback`, `chatcmpl-422dc4db-1b27-439e-9002-3391aa7b18e0`): {
  "label": "tools_and_security",
  "issues": [1116, 1105, 1104, 1086],
  "summary": "The OpenMinion SDK exhibits multiple security and tooling issues, including JSON coercion failures, typo-induced misclassification, and inadequate command detection.",
  "priority": "P2",
  "next_action": "Update documentation and fix JSON coercion in the SDK's tool arguments handling."
}
  - `local-fallback-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-beb5094a-cf74-4abb-9e40-fd56dfc0092a`): {"label": "tools_and_security", "issues": [1116, 1105, 1104, 1086], "summary": "The tools and security subsystem exhibits issues with JSON coercion of tool arguments (#1116), silent risk misclassification due to typos in tool definitions (#1105), silent dropping of misspelled forced tools (#1104), and failure of the dangerous-command detector against shell allowlisted variants (#1086).", "priority": "P2", "next_action": "Review the argument parsing logic in the tool definition module to ensure strict validation for tool arguments."}
  - `local-fallback-m3` (`mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-00224c06-8484-4332-92a6-192f6fffcf4e`): {"label": "tools_and_security", "issues": [1086, 1084, 1104, 1105, 1116], "summary": "The tools_and_security subsystem has multiple issues including coercion failures, risk misclassification, typo-related silent errors, and dangerous command detection flaws.", "priority": "P1", "next_action": "Fix the dangerous-command detector to account for shell allowlists and common variants in the security module."}

### 5. `cluster-memory_and_runtime` — **VERIFIED** (agreement `0.95`, `3 miners, score=0.95, retried=False`)
Memory and runtime issues in OpenMinion SDK include thread replaying, memory management, daemon persistence, and HTTP handler errors (issues #1084, #1080, #1054, #1046).
- Request IDs: `chatcmpl-c668fc75-8ece-4eb7-bb62-05736b638820, chatcmpl-26bd3702-969f-40ef-a8ff-93079e3e5155, chatcmpl-b7000ff4-6f68-45cc-8750-99707dde87b6` | Approval: `not_needed`

### 6. `cluster-ci_and_release` — **VERIFIED** (agreement `0.95`, `3 miners, score=0.95, retried=False`)
CI and release subsystem issues include automatic runtime packaging dispatch (#1077), test-configs directory not in repo (#1052), and opt-in closed run test failure (#1051).
- Request IDs: `chatcmpl-34bffefb-50dd-46f2-b40d-3899f23a1235, chatcmpl-ed5643f3-a138-48eb-91d6-9f042d56fe95, chatcmpl-2803b04e-3fef-4fb0-8544-58aeeedc0a9a` | Approval: `not_needed`

### 7. `cluster-docs_and_dx` — **UNVERIFIED** (agreement `0.20`, `3 miners, score=0.20, retried=True`)
[UNVERIFIED] Documentation and development experience issues in the OpenMinion SDK, including missing or incorrect command examples and undocumented metadata fields.
- Request IDs: `chatcmpl-c1207215-d53c-4e34-b79c-e83805cb61d7, chatcmpl-018ff3ad-b4e6-4479-bdb3-8c8cca435b0f-split, chatcmpl-71d56aac-1413-4e72-845d-771c678274c3-split` | Approval: `deny`
- Attached Miner Outputs:
  - `local-fallback-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_fallback`, `chatcmpl-c1207215-d53c-4e34-b79c-e83805cb61d7`): {
  "label": "docs_and_dx",
  "issues": [1113, 1111, 1109, 1107, 1095],
  "summary": "Documentation and development experience issues in the OpenMinion SDK, including missing or incorrect command examples and undocumented metadata fields.",
  "priority": "P3",
  "next_action": "Update the SDK documentation to correct the command examples and add documentation for the metadata fields."
}
  - `local-fallback-m2-injected` (`mlx-community/gemma-4-e4b-it-8bit`, `injected_fault`, `chatcmpl-018ff3ad-b4e6-4479-bdb3-8c8cca435b0f-split`): {"label": "ci_and_release", "issues": [1113], "summary": "Issue #1113 is an unrelated Windows UTF-8 BOM JSON decoder crash in legacy provider migration parsing."}
  - `local-fallback-m3-injected` (`mlx-community/Qwen3-8B-4bit`, `injected_fault`, `chatcmpl-71d56aac-1413-4e72-845d-771c678274c3-split`): {"label": "tools_and_security", "issues": [1113], "summary": "Issue #1113 solely concerns workspace trust defaults and read-only path confinement during bare CLI startup outside a git worktree."}

### 8. `issue-1087` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
Issue #1087 reports that `_decode_bridge_json_like` recursively parses JSON string arguments into a dictionary, which breaks `ClosureJudgment.final_answer`.
- Request IDs: `chatcmpl-9752773e-8bcc-421b-a37f-dbc2d48cb06d, chatcmpl-c02dd47d-874c-4427-a811-42a02df2a611, chatcmpl-5dfb9186-5119-486d-bebd-42df485e1f99` | Approval: `not_needed`

### 9. `issue-1081` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
Issue #1081 reports that the configured provider temperature is not sent to the Ollama provider, leading to the model running at its default temperature.
- Request IDs: `chatcmpl-61ad153f-de0b-427f-a0cb-a8a7964a204b, chatcmpl-ac04e8c6-853c-452f-9510-1638a1e43e93, chatcmpl-d09b40b5-fc4c-4aa7-8cbe-0e89933a0c2d` | Approval: `not_needed`

### 10. `issue-1074` — **UNVERIFIED** (agreement `0.57`, `3 miners, score=0.57, retried=True`)
[UNVERIFIED] Issue #1074 reports a one-line SDK turn shipping a 45 KB prompt, exceeding the 8k TPM tier limit, causing repeated retries and HTTP 413 errors.
- Request IDs: `chatcmpl-2d696395-24a5-4960-9970-9c1a10ce2655, chatcmpl-e93d3a6b-0086-4fd7-b723-6ae1921d914f, chatcmpl-ceb67e24-bc02-451b-a868-b0725264976a` | Approval: `deny`
- Attached Miner Outputs:
  - `local-fallback-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_fallback`, `chatcmpl-2d696395-24a5-4960-9970-9c1a10ce2655`): {
  "label": "providers_and_llm",
  "issues": [1074],
  "summary": "Issue #1074 reports a one-line SDK turn shipping a 45 KB prompt, exceeding the 8k TPM tier limit, causing repeated retries and HTTP 413 errors.",
  "priority": "P2",
  "next_action": "Update the SDK to handle prompt sizes within the tier limits."
}
  - `local-fallback-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-e93d3a6b-0086-4fd7-b723-6ae1921d914f`): {"label": "providers_and_llm", "issues": [1074], "summary": "Issue #1074 reports that a one-line SDK turn sends a ~45 KB prompt (11k tokens) which repeatedly fails with a truncated HTTP 413 when targeting an 8k token tier.", "priority": "P2", "next_action": "Review the request size handling in the SDK turn logic to prevent oversized prompts from being sent to constrained tiers."}
  - `local-fallback-m3` (`mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-ceb67e24-bc02-451b-a868-b0725264976a`): {"label": "memory_and_runtime", "issues": [1074], "summary": "OpenMinion issue #1074 reports that a one-line SDK turn generates a ~45 KB (~11k-token) prompt that exceeds the 8k TPM tier limit, leading to repeated HTTP 413 errors due to truncation.", "priority": "P2", "next_action": "Review the prompt generation logic in the SDK's turn handling to ensure token limits are respected."}

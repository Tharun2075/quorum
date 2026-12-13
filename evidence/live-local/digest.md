# Quorum Weekly Issue Digest: `openminion/openminion`

> **AI-generated issue digest; not professional, security, or legal advice. Verify critical claims against upstream source records.**

- **Session ID:** `quorum-1429f841b2`
- **Generated:** `2026-12-13T09:29:59.116799+00:00`
- **Counts:** `10` claims | `6` VERIFIED | `4` UNVERIFIED | `0` FALLBACK | `0` TIMEOUT
- **Miner Roster (3 distinct models):** `local-fallback-m1` -> `mlx-qwen2.5-vl-7b-instruct-8bit`, `local-fallback-m2` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-fallback-m3` -> `mlx-community/Qwen3-8B-4bit`

## Subagent Cluster Synthesis (parent turn -> `Handoff` `delegate_cluster_summary` -> `cluster_worker` / `IssueClusterSummary`)

### `providers_and_llm` (issues `[1141, 1133]`, via `direct_fallback`)
- **Headline:** Issues in providers_and_llm: Gemma 4 text tool calls and unconfigured config for Cortensor provider
- **Key Theme:** Tool Call Issues and Configuration
- **Recommended Action:** Investigate Gemma 4 text tool calls and ensure the Cortensor provider is properly configured with session_id=1.

### `cli_and_doctor` (issues `[1121, 1103, 1098, 1097, 1089, 1088]`, via `direct_fallback`)
- **Headline:** CLI and Doctor CLI Issues
- **Key Theme:** CLI Functionality and Database Operations
- **Recommended Action:** Investigate and resolve the issues related to CLI commands and database operations in the openminion toolset.

### `config_and_storage` (issues `[1125]`, via `direct_fallback`)
- **Headline:** Storage issue with snapshots in config_and_storage
- **Key Theme:** Storage management
- **Recommended Action:** Implement a retention policy for snapshots to manage .bak/ directory growth.

### `tools_and_security` (issues `[1137, 1131, 1124, 1116, 1105, 1104]`, via `direct_fallback`)
- **Headline:** Issues in tools_and_security affecting tool execution and method binding
- **Key Theme:** Tool execution and method binding issues
- **Recommended Action:** Address the identified issues to improve tool execution reliability and method binding consistency.

### `memory_and_runtime` (issues `[1145, 1143, 1138, 1134, 1132, 1130, 1129, 1126, 1119]`, via `direct_fallback`)
- **Headline:** Issues in memory and runtime functionalities
- **Key Theme:** Memory and Runtime
- **Recommended Action:** Address the issues to improve memory and runtime functionalities

### `docs_and_dx` (issues `[1123, 1113, 1111, 1109, 1107, 1095]`, via `direct_fallback`)
- **Headline:** Issues in the docs_and_dx cluster
- **Key Theme:** Documentation and API issues
- **Recommended Action:** Review and update the documentation and SDK API to address the identified issues.

## Maintainer Triage Matrix (Actionable Next Steps & Decisions)

| Cluster | Priority | Affected SDK Component | Issue Links | Concrete Next Action | Triage Disposition |
|---|---|---|---|---|---|
| `providers_and_llm` | **P2 (voted 3/3)** | `openminion/modules/llm/providers/` | [#1141](https://github.com/openminion/openminion/issues/1141), [#1133](https://github.com/openminion/openminion/issues/1133) | (miner vote) Review and adjust the handling of tool calls in the LLM response parsing logic in the providers_and_llm subsystem. | HOLD — miner decision split (score=0.58 < threshold=0.67; majority label=tools_and_security; dissenting=local-fallback-m2=providers_and_llm) (`UNVERIFIED`; human review required). |
| `cli_and_doctor` | **P2 (voted 3/3)** | `openminion/cli/ & services/health/probes.py` | [#1121](https://github.com/openminion/openminion/issues/1121), [#1103](https://github.com/openminion/openminion/issues/1103), [#1098](https://github.com/openminion/openminion/issues/1098), [#1097](https://github.com/openminion/openminion/issues/1097) | (miner vote) Review the error handling in the `openminion agent list` function to correctly handle missing database tables (1103). | HOLD — miner decision split (score=0.59 < threshold=0.67; majority label=config_and_storage; dissenting=local-fallback-m1=memory_and_runtime) (`UNVERIFIED`; human review required). |
| `config_and_storage` | **P2 (voted 3/3)** | `openminion/base/config/ & storage/` | [#1125](https://github.com/openminion/openminion/issues/1125) | (miner vote) Review the snapshot logic in the storage module to prevent unnecessary backups when the schema is at its head. | TRIAGED (VERIFIED, score=0.97) — Ready for targeted fix PR. |
| `tools_and_security` | **P2 (voted 3/3)** | `openminion/modules/tool/ & policy/` | [#1137](https://github.com/openminion/openminion/issues/1137), [#1131](https://github.com/openminion/openminion/issues/1131), [#1124](https://github.com/openminion/openminion/issues/1124), [#1116](https://github.com/openminion/openminion/issues/1116) | (miner vote) Fix the validation logic in the @tool decorator to ensure min_scope values are properly validated and casing is enforced. | TRIAGED (VERIFIED, score=0.96) — Ready for targeted fix PR. |
| `memory_and_runtime` | **P2 (voted 2/3)** | `openminion/modules/memory/ & runtime/` | [#1145](https://github.com/openminion/openminion/issues/1145), [#1143](https://github.com/openminion/openminion/issues/1143), [#1138](https://github.com/openminion/openminion/issues/1138), [#1134](https://github.com/openminion/openminion/issues/1134) | (miner vote) Review and fix the memory import_bundle() logic in the SDK's memory subsystem. | HOLD — miner decision split (score=0.62 < threshold=0.67; majority label=memory_and_runtime; dissenting=local-fallback-m1=memory_and_runtime) (`UNVERIFIED`; human review required). |
| `docs_and_dx` | **P3 (voted 2/3)** | `docs/` | [#1123](https://github.com/openminion/openminion/issues/1123), [#1113](https://github.com/openminion/openminion/issues/1113), [#1111](https://github.com/openminion/openminion/issues/1111), [#1109](https://github.com/openminion/openminion/issues/1109) | (miner vote) Update system-operations.md to correct the syntax for the opsctl command-plan example (1111). | HOLD — miner decision split (score=0.66 < threshold=0.67; majority label=docs_and_dx; dissenting=local-fallback-m3=docs_and_dx) (`UNVERIFIED`; human review required). |

## Claims

### 1. `cluster-providers_and_llm` — **VERIFIED** (agreement `0.96`, `3 miners, score=0.96, retried=False`)
The providers_and_llm subsystem has issues with Gemma 4 text tool calls being returned as replies in subagent runs (issue #1141) and the Cortensor provider's default session_id=1 causing the doctor session probe to pass on an unconfigured config (issue #1133).
- Request IDs: `chatcmpl-b38b1e81-42e3-4bff-a734-971bcdc3c092, chatcmpl-060462a9-72fc-4227-8b57-edc33bcb443e, chatcmpl-5e4c5cec-8fdc-4d91-b2a1-e8e79fffea05` | Approval: `not_needed`

### 2. `cluster-cli_and_doctor` — **VERIFIED** (agreement `0.95`, `3 miners, score=0.95, retried=False`)
The CLI and Doctor subsystem has issues related to agent listing failures, storage verification logic, and missing offline model views (1103, 1097, 1098, 1089).
- Request IDs: `chatcmpl-715b4fb7-c218-40f5-ab2d-8a4043fff0b9, chatcmpl-2335d862-4a06-49bc-863e-f36e2b4adb99, chatcmpl-5d10c11e-5780-41d1-b614-a6b512553e72` | Approval: `not_needed`

### 3. `cluster-config_and_storage` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
The storage subsystem continuously snapshots policy.db and authored_tools/store.sqlite even at schema head, causing .bak/ to grow without bound (1125).
- Request IDs: `chatcmpl-dba68a63-5332-4831-8680-3cf6bf995b71, chatcmpl-7daad727-38bf-4b43-ae21-440bded1f528, chatcmpl-205a7395-dc0b-4390-9593-5dc4cb414c9d` | Approval: `not_needed`

### 4. `cluster-tools_and_security` — **VERIFIED** (agreement `0.96`, `3 miners, score=0.96, retried=False`)
The tools_and_security subsystem has multiple issues related to tool execution, scoping, and validation, including issues #1105, #1116, #1124, #1131, and #1137.
- Request IDs: `chatcmpl-70e1555a-dca1-4061-8222-4ad47953870f, chatcmpl-4330fcec-5310-42f4-95cb-686cd9e5a85b, chatcmpl-30481355-6cfe-4bdc-bf5a-f1c1dc8bd1e6` | Approval: `not_needed`

### 5. `cluster-memory_and_runtime` — **UNVERIFIED** (agreement `0.62`, `3 miners, score=0.62, retried=True`)
[UNVERIFIED] The memory_and_runtime subsystem has issues with bundle import/export, APIRuntime close() support, model metadata reporting, and Discord Gateway adapter integration.
- Request IDs: `chatcmpl-7fc8bafe-4639-4216-9da2-173bf8d246aa, chatcmpl-2cd2ec3c-80af-41e6-92f7-fb069d5c9a4b, chatcmpl-126596ef-e172-4fda-8854-7bb41f49b13a` | Approval: `deny`
- Attached Miner Outputs:
  - `local-fallback-m1` (`mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-7fc8bafe-4639-4216-9da2-173bf8d246aa`): {
  "label": "memory_and_runtime",
  "issues": [1145, 1143, 1138, 1134, 1132],
  "summary": "Issues in the OpenMinion SDK's memory and runtime subsystems include incorrect metadata reporting, bundle import conflicts, missing close() support, and unexpected import_bundle() behavior.",
  "priority": "P3",
  "next_action": "Review and update the metadata handling in the Discord Gateway channel adapter (#1145), ensure proper conflict resolution in bundle imports (#1138), and implement close() support in APIRuntime (#1134)."
}
  - `local-fallback-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-2cd2ec3c-80af-41e6-92f7-fb069d5c9a4b`): {"label": "memory_and_runtime", "issues": [1143, 1138, 1134, 1132], "summary": "The memory and runtime subsystem exhibits issues with model reporting, bundle conflict resolution, context management, and resource handling (1143, 1138, 1134, 1132).", "priority": "P2", "next_action": "Review the implementation of `memory import_bundle()` in the relevant memory module to ensure correct state storage (1132)."}
  - `local-fallback-m3` (`mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-126596ef-e172-4fda-8854-7bb41f49b13a`): {"label": "memory_and_runtime", "issues": [1132, 1134, 1138, 1143, 1145], "summary": "The memory_and_runtime subsystem has issues with bundle import/export, APIRuntime close() support, model metadata reporting, and Discord Gateway adapter integration.", "priority": "P2", "next_action": "Review and fix the memory import_bundle() logic in the SDK's memory subsystem."}

### 6. `cluster-docs_and_dx` — **UNVERIFIED** (agreement `0.66`, `3 miners, score=0.66, retried=True`)
[UNVERIFIED] Documentation and developer experience issues exist across agent output validation, command references, configuration examples, and build process documentation (1123, 1113, 1111, 1109, 1107).
- Request IDs: `chatcmpl-6e098097-30e1-479f-9eb5-99cd0600dfda, chatcmpl-20da196f-d64f-4da5-b7fb-abe465d92217, chatcmpl-4de9205a-09c0-4ee7-8a0f-bfd742528752` | Approval: `deny`
- Attached Miner Outputs:
  - `local-fallback-m1` (`mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-6e098097-30e1-479f-9eb5-99cd0600dfda`): {
  "label": "docs_and_dx",
  "issues": [1123, 1113, 1111, 1109, 1107],
  "summary": "Documentation and development experience issues in the OpenMinion SDK, including incorrect command examples and missing documentation for subcommands and modules.",
  "priority": "P3",
  "next_action": "Update documentation and add missing subcommand and module documentation."
}
  - `local-fallback-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-20da196f-d64f-4da5-b7fb-abe465d92217`): {"label": "docs_and_dx", "issues": [1123, 1113, 1111, 1109, 1107], "summary": "Documentation and developer experience issues exist across agent output validation, command references, configuration examples, and build process documentation (1123, 1113, 1111, 1109, 1107).", "priority": "P3", "next_action": "Update system-operations.md to correct the syntax for the opsctl command-plan example (1111)."}
  - `local-fallback-m3` (`mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-4de9205a-09c0-4ee7-8a0f-bfd742528752`): {"label": "docs_and_dx", "issues": [1107, 1109, 1111, 1113, 1123], "summary": "The docs_and_dx subsystem has multiple documentation issues, including incorrect command examples and missing dependencies, affecting clarity and usability.", "priority": "P2", "next_action": "Update the system-operations.md and make lint documentation to reflect correct command syntax and required dependencies."}

### 7. `issue-1141` — **UNVERIFIED** (agreement `0.58`, `3 miners, score=0.58, retried=True`)
[UNVERIFIED] Issue #1141 reports that subagent runs on Gemma 4 return raw tool-call markup instead of the answer, leading to potential data leakage.
- Request IDs: `chatcmpl-1b2066b5-5bac-45eb-8f35-17de5a8f0f2c, chatcmpl-c18ee29e-8557-4904-9680-b4bdbe4f9f53, chatcmpl-bd41055e-e471-47f9-bcd8-826e60906b6b` | Approval: `deny`
- Attached Miner Outputs:
  - `local-fallback-m1` (`mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-1b2066b5-5bac-45eb-8f35-17de5a8f0f2c`): {
  "label": "tools_and_security",
  "issues": [1141],
  "summary": "Issue #1141 reports that subagent runs on Gemma 4 return raw tool-call markup instead of the answer, leading to potential data leakage.",
  "priority": "P2",
  "next_action": "Update the `subagent()` function to properly handle and return the correct response text."
}
  - `local-fallback-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-c18ee29e-8557-4904-9680-b4bdbe4f9f53`): {"label": "providers_and_llm", "issues": [1141], "summary": "Issue #1141 reports that when a subagent runs on Gemma 4 via OpenRouter, the reply text is the raw tool-call markup instead of the intended answer.", "priority": "P2", "next_action": "Review the response parsing logic in the subagent execution flow to correctly extract the final answer from Gemma 4's output."}
  - `local-fallback-m3` (`mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-bd41055e-e471-47f9-bcd8-826e60906b6b`): {
  "label": "tools_and_security",
  "issues": [1141],
  "summary": "OpenMinion issue #1141 reports that the Gemma 4 model returns raw tool-call markup as the reply in subagent runs, causing 3 out of 3 subagent runs to leak the tool-call content instead of providing the actual answer.",
  "priority": "P2",
  "next_action": "Modify the subagent response parsing logic in the OpenMinion codebase to correctly extract and return the answer from the tool-call markup."
}

### 8. `issue-1133` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
Issue #1133 reports that the Cortensor provider uses a default session_id=1, causing the doctor session probe to pass even when the config is unconfigured.
- Request IDs: `chatcmpl-2b4dcd90-4e7e-43f8-8748-db459e5cf7f3, chatcmpl-d84d3aa2-dfb8-4121-b1b9-1cb55825b457, chatcmpl-d199b455-8f0b-4ea9-8f17-d379e089c70f` | Approval: `not_needed`

### 9. `issue-1121` — **VERIFIED** (agreement `0.67`, `3 miners, score=0.67, retried=True`)
Issue #1121 reports the need to add a read-only `openminion import claude-code --dry-run` planner to report the migration plan without making changes.
- Request IDs: `chatcmpl-02b73aa1-fb4d-4290-b552-7320d3225113, chatcmpl-bf15f773-d4e7-41bb-a566-1144f7057881, chatcmpl-c3caefd2-bcfc-4f8f-9dcf-ae41bdd466a2` | Approval: `not_needed`

### 10. `issue-1103` — **UNVERIFIED** (agreement `0.59`, `3 miners, score=0.59, retried=True`)
[UNVERIFIED] Issue #1103 reports that the openminion agent list exits with status 1 on a fresh configuration due to an OperationalError: no such table: daemon_registry.
- Request IDs: `chatcmpl-2ea1c741-7481-48bc-b467-f02405bcd009, chatcmpl-36fc0e54-b776-4c6e-b75e-e9bca4162d51, chatcmpl-1aa144e4-8643-49af-a1cb-0edc23b7cde8` | Approval: `deny`
- Attached Miner Outputs:
  - `local-fallback-m1` (`mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-2ea1c741-7481-48bc-b467-f02405bcd009`): {
  "label": "memory_and_runtime",
  "issues": [1103],
  "summary": "Issue #1103 reports that the openminion agent list command exits with an OperationalError due to a missing 'daemon_registry' table in a fresh configuration, impacting the agent's ability to list available agents.",
  "priority": "P2",
  "next_action": "Update the agent list command to handle missing tables gracefully."
}
  - `local-fallback-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-36fc0e54-b776-4c6e-b75e-e9bca4162d51`): {"label": "config_and_storage", "issues": [1103], "summary": "Issue #1103 reports that the openminion agent list exits with status 1 on a fresh configuration due to an OperationalError: no such table: daemon_registry.", "priority": "P1", "next_action": "Review the database initialization logic in the relevant storage module to ensure the daemon_registry table is created on first run."}
  - `local-fallback-m3` (`mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-1aa144e4-8643-49af-a1cb-0edc23b7cde8`): {"label": "config_and_storage", "issues": [1103], "summary": "OpenMinion issue #1103 reports that the agent list exits with code 1 on a fresh config due to an OperationalError caused by the missing 'daemon_registry' table.", "priority": "P1", "next_action": "Check the database initialization in the config_and_storage module to ensure the 'daemon_registry' table is created on first run."}

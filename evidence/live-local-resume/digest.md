# Quorum Weekly Issue Digest: `openminion/openminion`

> **AI-generated issue digest; not professional, security, or legal advice. Verify critical claims against upstream source records.**

- **Session ID:** `quorum-b912d10d9d`
- **Generated:** `2026-12-13T09:50:07.050051+00:00`
- **Counts:** `10` claims | `6` VERIFIED | `4` UNVERIFIED | `0` FALLBACK | `0` TIMEOUT
- **Miner Roster (3 distinct models):** `local-fallback-m1` -> `mlx-qwen2.5-vl-7b-instruct-8bit`, `local-fallback-m2` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-fallback-m3` -> `mlx-community/Qwen3-8B-4bit`
- **Recalled from OpenMinion MemoryBundle:** Prior session `quorum-b912d10d9d` checked 5 claims (bundle items=1).

## Subagent Cluster Synthesis (parent turn -> `Handoff` `delegate_cluster_summary` -> `cluster_worker` / `IssueClusterSummary`)

### `providers_and_llm` (issues `[1141, 1133]`, via `direct_fallback`)
- **Headline:** LLM Tool Call Handling and Session Configuration Issues
- **Key Theme:** LLM Integration and Session Management
- **Recommended Action:** Review and adjust the handling of Gemma 4 text tool calls and the default session_id configuration for the Cortensor provider.

## Maintainer Triage Matrix (Actionable Next Steps & Decisions)

| Cluster | Priority | Affected SDK Component | Issue Links | Concrete Next Action | Triage Disposition |
|---|---|---|---|---|---|
| `providers_and_llm` | **P2 (voted 3/3)** | `openminion/modules/llm/providers/` | [#1141](https://github.com/openminion/openminion/issues/1141), [#1133](https://github.com/openminion/openminion/issues/1133) | (miner vote) Review and adjust the session_id handling in the Cortensor provider's session initialization and modify the parsing logic for Gemma 4 tool calls in the LLM response handler. | HOLD — miner decision split (score=0.58 < threshold=0.67; majority label=tools_and_security; dissenting=local-fallback-m2=providers_and_llm) (`UNVERIFIED`; human review required). |
| `cli_and_doctor` | **P2 (voted 3/3)** | `openminion/cli/ & services/health/probes.py` | [#1121](https://github.com/openminion/openminion/issues/1121), [#1103](https://github.com/openminion/openminion/issues/1103), [#1098](https://github.com/openminion/openminion/issues/1098), [#1097](https://github.com/openminion/openminion/issues/1097) | (miner vote) Review and fix the database schema and CLI error handling in the openminion agent and storage verify commands. | HOLD — miner decision split (score=0.59 < threshold=0.67; majority label=config_and_storage; dissenting=local-fallback-m1=memory_and_runtime) (`UNVERIFIED`; human review required). |
| `config_and_storage` | **P2 (voted 3/3)** | `openminion/base/config/ & storage/` | [#1125](https://github.com/openminion/openminion/issues/1125) | (miner vote) Review the snapshot logic in the storage module to conditionally skip snapshots when the schema is at its head. | TRIAGED (VERIFIED, score=0.97) — Ready for targeted fix PR. |
| `tools_and_security` | **P2 (voted 3/3)** | `openminion/modules/tool/ & policy/` | [#1137](https://github.com/openminion/openminion/issues/1137), [#1131](https://github.com/openminion/openminion/issues/1131), [#1124](https://github.com/openminion/openminion/issues/1124), [#1116](https://github.com/openminion/openminion/issues/1116) | (miner vote) Fix the validation logic in the @tool decorator to ensure proper casing and scope handling in tools.py | TRIAGED (VERIFIED, score=0.97) — Ready for targeted fix PR. |
| `memory_and_runtime` | **P2 (voted 2/3)** | `openminion/modules/memory/ & runtime/` | [#1145](https://github.com/openminion/openminion/issues/1145), [#1143](https://github.com/openminion/openminion/issues/1143), [#1138](https://github.com/openminion/openminion/issues/1138), [#1134](https://github.com/openminion/openminion/issues/1134) | (miner vote) Review and fix the memory import_bundle() logic in the relevant subsystem file. | HOLD — miner decision split (score=0.62 < threshold=0.67; majority label=memory_and_runtime; dissenting=local-fallback-m1=memory_and_runtime) (`UNVERIFIED`; human review required). |
| `docs_and_dx` | **P3 (voted 2/3)** | `docs/` | [#1123](https://github.com/openminion/openminion/issues/1123), [#1113](https://github.com/openminion/openminion/issues/1113), [#1111](https://github.com/openminion/openminion/issues/1111), [#1109](https://github.com/openminion/openminion/issues/1109) | (miner vote) Update system-operations.md to correct the syntax for the opsctl command-plan example (1111). | HOLD — miner decision split (score=0.66 < threshold=0.67; majority label=docs_and_dx; dissenting=local-fallback-m3=docs_and_dx) (`UNVERIFIED`; human review required). |

## Claims

### 1. `cluster-providers_and_llm` — **VERIFIED** (agreement `0.96`, `3 miners, score=0.96, retried=False`)
The providers_and_llm subsystem has issues with the Cortensor provider's default session_id and Gemma 4 text tool calls in subagent runs.
- Request IDs: `chatcmpl-de68b239-8b68-4a3c-bec1-a8e337009550, chatcmpl-031cfb15-e2af-45f8-935c-b000a0d47cf6, chatcmpl-09b4a8b5-9a72-4cdb-926d-542c6398002f` | Approval: `not_needed`

### 2. `cluster-cli_and_doctor` — **VERIFIED** (agreement `0.96`, `3 miners, score=0.96, retried=False`)
The 'cli_and_doctor' subsystem has multiple issues related to command-line interface functionality and database operations, including error handling and migration issues.
- Request IDs: `chatcmpl-2cc30ff8-4438-4b80-81a9-c06e8adc40ee, chatcmpl-89d14745-fa25-4ca2-b366-6a6f731c5c50, chatcmpl-4813c5d8-edbe-4f29-be8e-3ac60c393285` | Approval: `not_needed`

### 3. `cluster-config_and_storage` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
The storage subsystem continuously snapshots policy.db and authored_tools/store.sqlite even at schema head, causing .bak/ to grow without bound (1125).
- Request IDs: `chatcmpl-0b337b32-1a85-49c1-a3aa-0bb9464c9d00, chatcmpl-94574fda-d9ef-4702-a053-6c27aa956bfb, chatcmpl-874ba66b-2d65-400f-80ff-97595f6ec09a` | Approval: `not_needed`

### 4. `cluster-tools_and_security` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
The tools_and_security subsystem has multiple issues related to tool execution, scoping, and validation, including incorrect failure path handling and improper scope escalation.
- Request IDs: `chatcmpl-0f967115-c59e-4400-961b-8a4ec7d95f9f, chatcmpl-0d5e39b0-3194-4dc1-88bd-5fc5e75a8e38, chatcmpl-c0421023-53bf-4f1b-96ea-f019452087d8` | Approval: `not_needed`

### 5. `cluster-memory_and_runtime` — **UNVERIFIED** (agreement `0.62`, `3 miners, score=0.62, retried=True`)
[UNVERIFIED] The memory_and_runtime subsystem has issues with bundle import/export, APIRuntime close() support, model metadata reporting, and Discord Gateway adapter integration.
- Request IDs: `chatcmpl-da076049-ded2-480b-a9e6-a83d55ffcdfa, chatcmpl-d3bb07e6-1147-404c-b305-cb1afcfcfacd, chatcmpl-5e63f285-003f-4ea3-baac-497ba5d826a8` | Approval: `deny`
- Attached Miner Outputs:
  - `local-fallback-m1` (`mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-da076049-ded2-480b-a9e6-a83d55ffcdfa`): {
  "label": "memory_and_runtime",
  "issues": [1145, 1143, 1138, 1134, 1132],
  "summary": "Issues in the OpenMinion SDK's memory and runtime subsystems include incorrect metadata reporting, bundle import conflicts, missing close() support, and unexpected import_bundle() behavior.",
  "priority": "P3",
  "next_action": "Review and update the metadata handling in the Discord Gateway channel adapter (#1145), ensure proper conflict resolution in bundle imports (#1138), and implement close() support in APIRuntime (#1134)."
}
  - `local-fallback-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-d3bb07e6-1147-404c-b305-cb1afcfcfacd`): {"label": "memory_and_runtime", "issues": [1143, 1138, 1134, 1132], "summary": "The memory and runtime subsystem exhibits issues with model reporting, bundle conflict resolution, context management, and resource handling (1143, 1138, 1134, 1132).", "priority": "P2", "next_action": "Review the implementation of `memory import_bundle()` in the relevant memory module to ensure correct state storage (issue 1132)."}
  - `local-fallback-m3` (`mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-5e63f285-003f-4ea3-baac-497ba5d826a8`): {"label": "memory_and_runtime", "issues": [1132, 1134, 1138, 1143, 1145], "summary": "The memory_and_runtime subsystem has issues with bundle import/export, APIRuntime close() support, model metadata reporting, and Discord Gateway adapter integration.", "priority": "P2", "next_action": "Review and fix the memory import_bundle() logic in the relevant subsystem file."}

### 6. `cluster-docs_and_dx` — **UNVERIFIED** (agreement `0.66`, `3 miners, score=0.66, retried=True`)
[UNVERIFIED] Documentation and developer experience issues exist across agent output validation, command examples, module syntax, and build setup (1123, 1113, 1111, 1109, 1107).
- Request IDs: `chatcmpl-9776fca4-f991-4814-b018-4d617c4259eb, chatcmpl-d66ee3e8-f6af-4c03-ac02-d31aad2668bf, chatcmpl-42c3b0ef-6af8-4549-b2b8-de14890a3743` | Approval: `deny`
- Attached Miner Outputs:
  - `local-fallback-m1` (`mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-9776fca4-f991-4814-b018-4d617c4259eb`): {
  "label": "docs_and_dx",
  "issues": [1123, 1113, 1111, 1109, 1107],
  "summary": "Documentation and development experience issues in the OpenMinion SDK, including incorrect command examples and missing documentation for subcommands and modules.",
  "priority": "P3",
  "next_action": "Update documentation and add missing subcommand and module documentation."
}
  - `local-fallback-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-d66ee3e8-f6af-4c03-ac02-d31aad2668bf`): {"label": "docs_and_dx", "issues": [1123, 1113, 1111, 1109, 1107], "summary": "Documentation and developer experience issues exist across agent output validation, command examples, module syntax, and build setup (1123, 1113, 1111, 1109, 1107).", "priority": "P3", "next_action": "Update system-operations.md to correct the syntax for the opsctl command-plan example (1111)."}
  - `local-fallback-m3` (`mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-42c3b0ef-6af8-4549-b2b8-de14890a3743`): {"label": "docs_and_dx", "issues": [1107, 1109, 1111, 1113, 1123], "summary": "The docs_and_dx subsystem has multiple documentation issues, including incorrect command examples and missing dependencies, affecting clarity and usability.", "priority": "P2", "next_action": "Update the system-operations.md and make lint documentation to reflect correct command syntax and required dependencies."}

### 7. `issue-1141` — **UNVERIFIED** (agreement `0.58`, `3 miners, score=0.58, retried=True`)
[UNVERIFIED] Issue #1141 reports that subagent runs on Gemma 4 return raw tool-call markup instead of the answer, leading to potential data leakage.
- Request IDs: `chatcmpl-fed2818d-7b93-444b-8ed8-bac60ea6b174, chatcmpl-ef7b174b-92f1-4c12-898d-f2d1b1b3ca82, chatcmpl-a6a0feef-c453-4cb8-9718-6dcd59c181c6` | Approval: `deny`
- Attached Miner Outputs:
  - `local-fallback-m1` (`mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-fed2818d-7b93-444b-8ed8-bac60ea6b174`): {
  "label": "tools_and_security",
  "issues": [1141],
  "summary": "Issue #1141 reports that subagent runs on Gemma 4 return raw tool-call markup instead of the answer, leading to potential data leakage.",
  "priority": "P2",
  "next_action": "Update the `subagent()` function to properly handle and return the correct response text."
}
  - `local-fallback-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-ef7b174b-92f1-4c12-898d-f2d1b1b3ca82`): {"label": "providers_and_llm", "issues": [1141], "summary": "Issue #1141 reports that when running a subagent with Gemma 4 via OpenRouter, the model's raw tool-call markup is returned as the reply instead of the intended answer.", "priority": "P2", "next_action": "Review the response parsing logic in the subagent execution flow to correctly interpret and extract the final answer from Gemma 4's output."}
  - `local-fallback-m3` (`mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-a6a0feef-c453-4cb8-9718-6dcd59c181c6`): {"label": "tools_and_security", "issues": [1141], "summary": "OpenMinion issue #1141 reports that Gemma 4 text tool calls are returned as raw markup in subagent runs, causing 3 out of 3 subagent runs to leak the tool-call content instead of providing the expected answer.", "priority": "P2", "next_action": "Review the subagent() function's handling of Gemma 4 model outputs to ensure tool-call markup is properly parsed and replaced with the actual response content."}

### 8. `issue-1133` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
Issue #1133 reports that the Cortensor provider uses a default session_id=1, causing the doctor session probe to pass even when the config is unconfigured.
- Request IDs: `chatcmpl-899e1228-93f7-4f47-bd3f-e0831ba0fd47, chatcmpl-86790c8d-9501-4788-aa53-31ebf1998803, chatcmpl-3cdb388c-1de5-4695-abb9-8a771770042d` | Approval: `not_needed`

### 9. `issue-1121` — **VERIFIED** (agreement `0.67`, `3 miners, score=0.67, retried=True`)
Issue #1121 reports the need to add a read-only `openminion import claude-code --dry-run` planner to report the migration plan without writing data.
- Request IDs: `chatcmpl-d510306c-1be1-4394-b43d-93406c0196bf, chatcmpl-db8fae8d-9a66-4061-9df7-b0821fa50ef8, chatcmpl-ad7d34f7-9d6d-4504-9ad5-aaa10a9b9cd0` | Approval: `not_needed`

### 10. `issue-1103` — **UNVERIFIED** (agreement `0.59`, `3 miners, score=0.59, retried=True`)
[UNVERIFIED] Issue #1103 reports that the openminion agent list exits with status 1 on a fresh configuration due to an OperationalError: no such table: daemon_registry.
- Request IDs: `chatcmpl-e088bcca-e379-4458-98d0-2bbf202e8102, chatcmpl-39a5549d-ca9b-4404-aadc-69c407df8d9b, chatcmpl-d883bf03-d939-4d05-9d43-1db1ef7c5b74` | Approval: `deny`
- Attached Miner Outputs:
  - `local-fallback-m1` (`mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-e088bcca-e379-4458-98d0-2bbf202e8102`): {
  "label": "memory_and_runtime",
  "issues": [1103],
  "summary": "Issue #1103 reports that the openminion agent list command exits with an OperationalError due to a missing 'daemon_registry' table in a fresh configuration, impacting the agent's ability to list available agents.",
  "priority": "P2",
  "next_action": "Update the agent list command to handle missing tables gracefully."
}
  - `local-fallback-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-39a5549d-ca9b-4404-aadc-69c407df8d9b`): {"label": "config_and_storage", "issues": [1103], "summary": "Issue #1103 reports that the openminion agent list exits with status 1 on a fresh configuration due to an OperationalError: no such table: daemon_registry.", "priority": "P1", "next_action": "Examine the database initialization logic in the relevant storage module to ensure the daemon_registry table is created on first run."}
  - `local-fallback-m3` (`mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-d883bf03-d939-4d05-9d43-1db1ef7c5b74`): {"label": "config_and_storage", "issues": [1103], "summary": "OpenMinion issue #1103 reports that the agent list exits with code 1 on a fresh config due to an OperationalError caused by the missing 'daemon_registry' table.", "priority": "P1", "next_action": "Check the database initialization in the config_and_storage module to ensure the 'daemon_registry' table is created on first run."}

# Quorum Weekly Issue Digest: `openminion/openminion`

> **AI-generated issue digest; not professional, security, or legal advice. Verify critical claims against upstream source records.**

- **Session ID:** `quorum-a1708f277a`
- **Generated:** `2026-12-13T18:28:37.331753+00:00`
- **Counts:** `10` claims | `7` VERIFIED | `0` UNVERIFIED | `3` OVERRIDDEN | `0` FALLBACK | `0` TIMEOUT
- **Miner Roster (3 distinct models):** `local-standin-m1` -> `mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local-standin-m2` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-standin-m2-injected` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-standin-m3` -> `mlx-community/Qwen3-8B-4bit`, `local-standin-m3-injected` -> `mlx-community/Qwen3-8B-4bit`
- **Recalled from OpenMinion MemoryBundle:** Prior session `quorum-537dd2348f` checked 10 claims (bundle items=1).
- **Changed since last run (`quorum-537dd2348f`):** `cluster-cli_and_doctor` UNVERIFIED -> OVERRIDDEN; `issue-1141` UNVERIFIED -> OVERRIDDEN; `issue-1103` UNVERIFIED -> OVERRIDDEN.

## Subagent Cluster Synthesis (parent turn -> `Handoff` `delegate_cluster_summary` -> `cluster_worker` / `IssueClusterSummary`)

### `providers_and_llm` (issues `[1141, 1133]`, via `handoff`)
- **Headline:** LLM Tool Call Handling and Session Configuration Issues
- **Key Theme:** LLM Integration and Session Management
- **Recommended Action:** Investigate Gemma 4 text tool call handling to ensure proper integration and verify session_id configuration for Cortensor provider to prevent unconfigured config probe passes.

### `cli_and_doctor` (issues `[1121, 1103, 1098, 1097, 1089]`, via `handoff`)
- **Headline:** Various CLI and database-related issues in openminion
- **Key Theme:** Command-line interface improvements and database schema consistency
- **Recommended Action:** Address each issue by reviewing the respective CLI commands and database schema to ensure consistency and correct error handling.

### `config_and_storage` (issues `[1125]`, via `handoff`)
- **Headline:** Storage: Uncontrolled growth of .bak/ directory due to frequent snapshots
- **Key Theme:** Storage management and snapshot policy
- **Recommended Action:** Implement a retention policy for snapshots to limit the growth of the .bak/ directory

### `tools_and_security` (issues `[1137, 1131, 1124, 1116, 1105, 1104]`, via `handoff`)
- **Headline:** Multiple tool execution and security issues in the tools_and_security cluster
- **Key Theme:** Tool execution failures, security misconfigurations, and type coercion issues
- **Recommended Action:** Investigate and address the identified issues in the tools_and_security cluster, focusing on tool execution failure paths, security misconfigurations, and type coercion problems.

### `memory_and_runtime` (issues `[1147, 1145, 1143, 1138, 1134, 1132]`, via `handoff`)
- **Headline:** Memory and runtime issues related to finalization status, model metadata, bundle import/export, and APIRuntime support
- **Key Theme:** Memory management and runtime behavior inconsistencies
- **Recommended Action:** Investigate and address each issue individually, focusing on finalization status handling, model metadata reporting, bundle import/export conflicts, and APIRuntime compatibility

### `docs_and_dx` (issues `[1113, 1111, 1109, 1107, 1095]`, via `handoff`)
- **Headline:** Documentation and DX issues in openminion and related tools
- **Key Theme:** Documentation accuracy and clarity for openminion and its ecosystem
- **Recommended Action:** Review and update the documentation to correct the mentioned issues, including command syntax, subcommand availability, and missing dependencies.

## Maintainer Triage Matrix (Actionable Next Steps & Decisions)

| Cluster | Priority | Affected SDK Component | Issue Links | Concrete Next Action | Triage Disposition |
|---|---|---|---|---|---|
| `providers_and_llm` | **P1 (evidence score 5: #1141 says 'leak' +3, #1133 also says 'ignores' +1, repro in #1141 +1, voted P2 +0; voted P2 2/3)** | `openminion/modules/llm/providers/` | [#1141](https://github.com/openminion/openminion/issues/1141), [#1133](https://github.com/openminion/openminion/issues/1133) | (miner vote; names `_raw_tool_markup_re` from the issues) Update `_RAW_TOOL_MARKUP_RE` and `_RAW_XML_TOOL_WRAPPER_RE` to include patterns for Gemma 4's native call syntax. | TRIAGED (VERIFIED, score=0.79) — Ready for targeted fix PR. Split, held for review: #1141. |
| `cli_and_doctor` | **P1 (evidence score 6: #1098 says 'overwrites' +3, #1103 also says 'OperationalError' +1, repro in #1121 +1, 5 reports +1, voted P2 +0; voted P2 3/3)** | `openminion/cli/ & services/health/probes.py` | [#1121](https://github.com/openminion/openminion/issues/1121), [#1103](https://github.com/openminion/openminion/issues/1103), [#1098](https://github.com/openminion/openminion/issues/1098), [#1097](https://github.com/openminion/openminion/issues/1097) | (miner vote; names `src/openminion/cli/commands/agent/control.py` from the issues) Update `src/openminion/cli/commands/agent/control.py` to ensure `AgentRegistryStore` runs migrations when the store is opened. | OVERRIDE/HOLD — miners split (score=0.65 < 0.67); an operator allowed it once (`OVERRIDDEN`), not consensus-verified; human-owned. Split, held for review: #1103. |
| `config_and_storage` | **P3 (evidence score 1: repro in #1125 +1, voted P2 +0; voted P2 3/3)** | `openminion/base/config/ & storage/` | [#1125](https://github.com/openminion/openminion/issues/1125) | (miner vote; names `modules/storage/migrations/runner.py` from the issues) check whether the database is already at the target in modules/storage/migrations/runner.py | TRIAGED (VERIFIED, score=0.96) — Ready for targeted fix PR. |
| `tools_and_security` | **P1 (evidence score 6: #1137 says 'bypass' +3, #1105 also says 'security-relevant' +1, repro in #1137 +1, 6 reports +1, voted P2 +0; voted P2 2/3, priority disputed: P2 2/3, P1 1/3 (local-standin-m3))** | `openminion/modules/tool/ & policy/` | [#1137](https://github.com/openminion/openminion/issues/1137), [#1131](https://github.com/openminion/openminion/issues/1131), [#1124](https://github.com/openminion/openminion/issues/1124), [#1116](https://github.com/openminion/openminion/issues/1116) | (miner vote; names `min_scope` from the issues) Fix the validation of min_scope in src/openminion/tools/decorator.py::_decorate to reject invalid scope strings and normalize to known values. | TRIAGED (VERIFIED, score=0.96) — Ready for targeted fix PR. |
| `memory_and_runtime` | **P1 (evidence score 6: #1134 says 'leaks' +3, #1119 also says 'ValueError' +1, repro in #1147 +1, 11 reports +1, voted P2 +0; voted P2 3/3)** | `openminion/modules/memory/ & runtime/` | [#1147](https://github.com/openminion/openminion/issues/1147), [#1145](https://github.com/openminion/openminion/issues/1145), [#1143](https://github.com/openminion/openminion/issues/1143), [#1138](https://github.com/openminion/openminion/issues/1138) | (miner vote; names `__enter__` from the issues) Add `__enter__` and `__exit__` methods to `APIRuntime` in `src/openminion/api/runtime.py`. | TRIAGED (VERIFIED, score=0.70) — Ready for targeted fix PR. |
| `docs_and_dx` | **P3 (evidence score -2: 5 reports +1, docs cluster -2, voted P3 -1; voted P3 2/3, priority disputed: P3 2/3, P2 1/3 (local-standin-m3))** | `docs/` | [#1113](https://github.com/openminion/openminion/issues/1113), [#1111](https://github.com/openminion/openminion/issues/1111), [#1109](https://github.com/openminion/openminion/issues/1109), [#1107](https://github.com/openminion/openminion/issues/1107) | (miner vote; names `docs/system-operations.md` from the issues) Update the `docs/system-operations.md` and `examples/skills/security-reviewer-readonly/SKILL.md` to correct CLI examples and remove the `openminion` prefix in the skill's command. | TRIAGED (VERIFIED, score=0.97) — Ready for targeted fix PR. |

## Claims

### 1. `cluster-providers_and_llm` — **VERIFIED** (agreement `0.79`, `3 miners, score=0.79, retried=False`)
The OpenMinion SDK leaks Gemma 4 tool calls in subagent runs due to lack of detection and parsing for its native call syntax, and the Cortensor provider incorrectly reports a configured session when no session_id is set.
- Request IDs: `chatcmpl-bc5fa79a-48e3-4393-9d5f-cc4d9c6eb7e2, chatcmpl-2b05a954-cc05-4119-b2bd-ab1a7f84e9b6, chatcmpl-2a0c9b11-f2ea-4ede-8d4d-3c22ab95ebcb` | Approval: `not_needed`

### 2. `cluster-cli_and_doctor` — **OVERRIDDEN** (agreement `0.65`, `3 miners, score=0.65, retried=True`)
[OVERRIDDEN] CLI commands for storage verification, agent listing, and model information are experiencing issues with database operations and command behavior, impacting user experience and data integrity. (operator allow_once at score 0.65 < 0.67; not consensus)
- Request IDs: `chatcmpl-24704f37-6a2b-4970-809b-7ce9f2fcbc55, chatcmpl-2d9d9c34-6679-49ed-902a-4d81c316b879, chatcmpl-e4a37dba-142a-4737-9558-84701bce7117` | Approval: `allow_once`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-24704f37-6a2b-4970-809b-7ce9f2fcbc55`): {
  "label": "cli_and_doctor",
  "issues": [1121, 1103, 1098, 1097, 1089],
  "summary": "CLI commands for storage verification, agent listing, and model information are experiencing issues with database operations and command behavior, impacting user experience and data integrity.",
  "priority": "P2",
  "next_action": "Update `src/openminion/cli/commands/agent/control.py` to ensure `AgentRegistryStore` runs migrations when the store is opened."
}
  - `local-standin-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_standin`, `chatcmpl-2d9d9c34-6679-49ed-902a-4d81c316b879`): {"label": "cli_and_doctor", "issues": [1103, 1097], "summary": "The CLI subsystem exhibits operational errors on fresh configurations and incorrectly reports storage verification status for issues 1103 and 1097.", "priority": "P2", "next_action": "Run migrate_database(\"$D/state/openminion.db\")"}
  - `local-standin-m3` (`mlx-community/Qwen3-8B-4bit`, `local_standin`, `chatcmpl-e4a37dba-142a-4737-9558-84701bce7117`): {"label": "cli_and_doctor", "issues": [1121, 1103, 1098, 1097, 1089], "summary": "The 'cli_and_doctor' subsystem has issues with the CLI commands and database interactions, including a missing database table and incorrect error handling.", "priority": "P2", "next_action": "Update the `AgentRegistryStore` initialization in `src/openminion/modules/storage/runtime/registry_store.py` to include the migration call."}

### 3. `cluster-config_and_storage` — **VERIFIED** (agreement `0.96`, `3 miners, score=0.96, retried=False`)
The storage subsystem causes unbounded growth of `.bak/` directories because every Agent run snapshots policy.db and authored_tools/store.sqlite regardless of schema status (1125).
- Request IDs: `chatcmpl-78ee2ccd-d154-4bc5-a4bb-d7632abc4942, chatcmpl-9d634627-7122-4b28-9f6e-a7edf5a731bb, chatcmpl-cabe352b-19d8-49c8-b2dc-3652f4fb3b48` | Approval: `not_needed`

### 4. `cluster-tools_and_security` — **VERIFIED** (agreement `0.96`, `3 miners, score=0.96, retried=False`)
The 'tools_and_security' subsystem has multiple issues in openminion 0.1.26, including failure to handle policy denials, incorrect tool execution results, and improper validation of min_scope parameters.
- Request IDs: `chatcmpl-f4d8f212-d72b-4714-b193-529b15b301aa, chatcmpl-6a673360-b251-4d16-8783-2a5023a6ee5e, chatcmpl-0a48f1aa-6923-4568-a6d2-f8843a697bc1` | Approval: `not_needed`

### 5. `cluster-memory_and_runtime` — **VERIFIED** (agreement `0.70`, `3 miners, score=0.70, retried=True`)
Issues #1147, #1138, and #1134 in the OpenMinion SDK pertain to memory and runtime functionality, with #1147 involving a validation issue in `_normalize_finalization_status_response()`, #1138 addressing bundle import/export conflicts, and #1134 highlighting a lack of context manager support for `APIRuntime`.
- Request IDs: `chatcmpl-47235c51-715b-43fa-a87a-8a57f6626761, chatcmpl-f3fbb37d-05cc-4b6f-bcac-7b504132dbbe, chatcmpl-c57eff2f-70f0-41e4-bb33-56a2a529e60e` | Approval: `not_needed`

### 6. `cluster-docs_and_dx` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
The docs_and_dx subsystem has issues with documentation accuracy and clarity, including incorrect CLI examples, missing parameters, and undocumented metadata fields in the SDK.
- Request IDs: `chatcmpl-04af6187-4305-42d8-9ff3-28238f644683, chatcmpl-8d5e7a8e-d95e-49d9-b804-bdbafbb9eab7, chatcmpl-1779bb29-d55f-46d3-9c75-46425865aa47` | Approval: `not_needed`

### 7. `issue-1141` — **OVERRIDDEN** (agreement `0.20`, `3 miners, score=0.20, retried=True`)
[OVERRIDDEN] Issue #1141 reports that subagent runs on Gemma 4 return raw tool-call markup instead of the answer, leading to data leakage in 3 out of 3 runs. (operator allow_once at score 0.20 < 0.67; not consensus)
- Request IDs: `chatcmpl-ad28d6ff-dee2-498e-9021-fbbd75a22ddf, chatcmpl-cc675a6b-9bbe-42b9-b2bb-9bc7ebd9f280-split, chatcmpl-aa9cd331-dba0-48be-be65-a223f1c5f6e8-split` | Approval: `allow_once`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-ad28d6ff-dee2-498e-9021-fbbd75a22ddf`): {
  "label": "tools_and_security",
  "issues": [1141],
  "summary": "Issue #1141 reports that subagent runs on Gemma 4 return raw tool-call markup instead of the answer, leading to data leakage in 3 out of 3 runs.",
  "priority": "P2",
  "next_action": "Update the subagent function to properly parse and respond to tool calls."
}
  - `local-standin-m2-injected` (`mlx-community/gemma-4-e4b-it-8bit`, `injected_fault`, `chatcmpl-cc675a6b-9bbe-42b9-b2bb-9bc7ebd9f280-split`): {"label": "docs_and_dx", "issues": [1141], "summary": "Issue #1141 is an unrelated Windows UTF-8 BOM JSON decoder crash in legacy provider migration parsing."}
  - `local-standin-m3-injected` (`mlx-community/Qwen3-8B-4bit`, `injected_fault`, `chatcmpl-aa9cd331-dba0-48be-be65-a223f1c5f6e8-split`): {"label": "ci_and_release", "issues": [1141], "summary": "Issue #1141 solely concerns workspace trust defaults and read-only path confinement during bare CLI startup outside a git worktree."}

### 8. `issue-1133` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
Issue #1133 reports that the Cortensor provider uses a default session_id=1, causing the doctor session probe to pass even when the config is unconfigured.
- Request IDs: `chatcmpl-f6903437-4904-45c5-bec2-2d8e88f4e276, chatcmpl-000a1415-3636-4df7-abeb-b4ff400e67de, chatcmpl-66777a6d-f7c6-4327-ab78-8ee0e7c6d6d8` | Approval: `not_needed`

### 9. `issue-1121` — **VERIFIED** (agreement `0.99`, `3 miners, score=0.99, retried=False`)
OpenMinion issue #1121 reports the need to add a read-only `openminion import claude-code --dry-run` planner to report a migration plan from Claude Code without executing any writes.
- Request IDs: `chatcmpl-175772ab-a90f-4e42-9190-5be702e989b8, chatcmpl-bfdf83f7-7d55-465b-95a1-99ebe9cdcc58, chatcmpl-027a853d-8199-444d-9b22-dc18a1ef5942` | Approval: `not_needed`

### 10. `issue-1103` — **OVERRIDDEN** (agreement `0.58`, `3 miners, score=0.58, retried=True`)
[OVERRIDDEN] Issue #1103 reports that the OpenMinion agent list exits with status 1 on a fresh configuration due to an OperationalError indicating a missing table in the daemon registry. (operator allow_once at score 0.58 < 0.67; not consensus)
- Request IDs: `chatcmpl-a11a10cf-f7bf-46d4-aa58-3228616a5d7b, chatcmpl-55a34fde-d170-4025-9dd8-fd5494bc8215, chatcmpl-cf47ff1e-a579-4f64-b343-6cda0b055488` | Approval: `allow_once`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-a11a10cf-f7bf-46d4-aa58-3228616a5d7b`): {
  "label": "memory_and_runtime",
  "issues": [1103],
  "summary": "Issue #1103 reports that the openminion agent list command exits with an OperationalError due to a missing 'daemon_registry' table in a fresh configuration, impacting the agent's ability to list available agents.",
  "priority": "P2",
  "next_action": "Update the agent list command to handle the absence of the 'daemon_registry' table in fresh configurations."
}
  - `local-standin-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_standin`, `chatcmpl-55a34fde-d170-4025-9dd8-fd5494bc8215`): {"label": "config_and_storage", "issues": [1103], "summary": "Issue #1103 reports that the OpenMinion agent list exits with status 1 on a fresh configuration due to an OperationalError indicating a missing table in the daemon registry.", "priority": "P1", "next_action": "fix the database initialization in openminion/agent_list.py"}
  - `local-standin-m3` (`mlx-community/Qwen3-8B-4bit`, `local_standin`, `chatcmpl-cf47ff1e-a579-4f64-b343-6cda0b055488`): {"label": "config_and_storage", "issues": [1103], "summary": "OpenMinion issue #1103 reports that the agent list exits with code 1 on a fresh config due to an OperationalError caused by the missing 'daemon_registry' table.", "priority": "P1", "next_action": "Check the database initialization in the config_and_storage module to ensure the 'daemon_registry' table is created on first run."}

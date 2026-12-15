# Quorum Weekly Issue Digest: `openminion/openminion`

> **AI-generated issue digest; not professional, security, or legal advice. Verify critical claims against upstream source records.**

- **Session ID:** `quorum-4e73c8f891`
- **Generated:** `2026-12-13T18:05:31.737561+00:00`
- **Counts:** `10` claims | `6` VERIFIED | `4` UNVERIFIED | `0` OVERRIDDEN | `0` FALLBACK | `0` TIMEOUT
- **Miner Roster (3 distinct models):** `local-standin-m1` -> `mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local-standin-m2` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-standin-m2-injected` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-standin-m3` -> `mlx-community/Qwen3-8B-4bit`, `local-standin-m3-injected` -> `mlx-community/Qwen3-8B-4bit`

## Subagent Cluster Synthesis (parent turn -> `Handoff` `delegate_cluster_summary` -> `cluster_worker` / `IssueClusterSummary`)

### `providers_and_llm` (issues `[1141, 1133]`, via `handoff`)
- **Headline:** Issues with Gemma 4 text tool calls and Cortensor provider session_id default
- **Key Theme:** Tool behavior and configuration issues
- **Recommended Action:** Investigate and adjust the handling of Gemma 4 text tool calls and the default session_id for Cortensor provider to ensure proper configuration and behavior.

### `cli_and_doctor` (issues `[1121, 1103, 1098, 1097, 1089]`, via `handoff`)
- **Headline:** Various CLI and database-related issues in openminion
- **Key Theme:** Command-line interface improvements and database schema consistency
- **Recommended Action:** Address each issue by reviewing the respective CLI commands and database schema to ensure consistency and correct error handling.

### `config_and_storage` (issues `[1125]`, via `handoff`)
- **Headline:** Storage: Every Agent run snapshots policy.db and authored_tools/store.sqlite even at schema head, leading to unbounded .bak/ growth
- **Key Theme:** Storage management and snapshot policy
- **Recommended Action:** Implement a mechanism to limit the number of snapshots or introduce a retention policy to prevent unbounded growth of .bak/ directory

### `tools_and_security` (issues `[1137, 1131, 1124, 1116, 1105, 1104]`, via `handoff`)
- **Headline:** Multiple tool execution and security issues in the tools_and_security cluster
- **Key Theme:** Tool execution failures, security misconfigurations, and type coercion issues
- **Recommended Action:** Investigate and address the reported issues, including failure path handling, instance method binding, scope validation, JSON coercion, and typo handling in tool configurations.

### `memory_and_runtime` (issues `[1147, 1145, 1143, 1138, 1134, 1132]`, via `handoff`)
- **Headline:** Memory and runtime issues related to finalization status, model metadata, bundle import/export, and APIRuntime support
- **Key Theme:** Memory management, runtime behavior, and API consistency
- **Recommended Action:** Investigate and address each issue individually, focusing on finalization status handling, model metadata reporting, bundle import conflicts, and APIRuntime compatibility.

### `docs_and_dx` (issues `[1113, 1111, 1109, 1107, 1095]`, via `handoff`)
- **Headline:** Documentation and DX issues in openminion and related tools
- **Key Theme:** Documentation inaccuracies and missing information
- **Recommended Action:** Review and update the documentation to correct the mentioned issues, including command syntax, subcommand availability, and missing dependencies.

## Maintainer Triage Matrix (Actionable Next Steps & Decisions)

| Cluster | Priority | Affected SDK Component | Issue Links | Concrete Next Action | Triage Disposition |
|---|---|---|---|---|---|
| `providers_and_llm` | **P1 (evidence score 5: #1141 says 'leak' +3, #1133 also says 'ignores' +1, repro in #1141 +1, voted P2 +0; voted P2 2/3)** | `openminion/modules/llm/providers/` | [#1141](https://github.com/openminion/openminion/issues/1141), [#1133](https://github.com/openminion/openminion/issues/1133) | (miner vote; names `_raw_tool_markup_re` from the issues) Update `_RAW_TOOL_MARKUP_RE` and `_RAW_XML_TOOL_WRAPPER_RE` to include patterns for Gemma 4's native call syntax. | TRIAGED (VERIFIED, score=0.79) — Ready for targeted fix PR. Split, held for review: #1141. |
| `cli_and_doctor` | **P1 (evidence score 7: #1098 says 'overwrites' +3, #1103 also says 'OperationalError' +1, repro in #1121 +1, 5 reports +1, voted P1 +1; voted P1 1/3, priority disputed: P1 1/3, P2 1/3 (local-standin-m1))** | `openminion/cli/ & services/health/probes.py` | [#1121](https://github.com/openminion/openminion/issues/1121), [#1103](https://github.com/openminion/openminion/issues/1103), [#1098](https://github.com/openminion/openminion/issues/1098), [#1097](https://github.com/openminion/openminion/issues/1097) | (miner vote; names `registry_store.py` from the issues) Update the database migration logic in registry_store.py to ensure migrations are run on store initialization. | HOLD — miner decision split (score=0.66 < threshold=0.67; majority label=cli_and_doctor; dissenting=local-standin-m2 same label, cited [1097, 1103] vs [1089, 1097, 1098, 1103, 1121]; priority P2 vs P1) (`UNVERIFIED`; human review required). Split, held for review: #1103. |
| `config_and_storage` | **P3 (evidence score 1: repro in #1125 +1, voted P2 +0; voted P2 3/3)** | `openminion/base/config/ & storage/` | [#1125](https://github.com/openminion/openminion/issues/1125) | (miner vote; names `modules/storage/migrations/runner.py` from the issues) check whether the database is already at the target in modules/storage/migrations/runner.py | TRIAGED (VERIFIED, score=0.96) — Ready for targeted fix PR. |
| `tools_and_security` | **P1 (evidence score 6: #1137 says 'bypass' +3, #1105 also says 'security-relevant' +1, repro in #1137 +1, 6 reports +1, voted P2 +0; voted P2 3/3)** | `openminion/modules/tool/ & policy/` | [#1137](https://github.com/openminion/openminion/issues/1137), [#1131](https://github.com/openminion/openminion/issues/1131), [#1124](https://github.com/openminion/openminion/issues/1124), [#1116](https://github.com/openminion/openminion/issues/1116) | (miner vote; names `min_scope` from the issues) validate min_scope against the documented scope set in src/openminion/tools/decorator.py::_decorate | TRIAGED (VERIFIED, score=0.97) — Ready for targeted fix PR. |
| `memory_and_runtime` | **P1 (evidence score 6: #1134 says 'leaks' +3, #1119 also says 'ValueError' +1, repro in #1147 +1, 11 reports +1, voted P2 +0; voted P2 3/3)** | `openminion/modules/memory/ & runtime/` | [#1147](https://github.com/openminion/openminion/issues/1147), [#1145](https://github.com/openminion/openminion/issues/1145), [#1143](https://github.com/openminion/openminion/issues/1143), [#1138](https://github.com/openminion/openminion/issues/1138) | (miner vote; names `__enter__` from the issues) Add `__enter__` and `__exit__` methods to `APIRuntime` in `src/openminion/api/runtime.py`. | HOLD — issue-ID set mismatch: local-standin-m2 cited [1134, 1138] vs [1134, 1138, 1147]; local-standin-m3 cited [1134, 1138, 1143, 1145, 1147] vs [1134, 1138, 1147] (`UNVERIFIED`; human review required). |
| `docs_and_dx` | **P3 (evidence score -1: 5 reports +1, docs cluster -2, voted P2 +0; voted P2 2/3, priority disputed: P2 2/3, P3 1/3 (local-standin-m1))** | `docs/` | [#1113](https://github.com/openminion/openminion/issues/1113), [#1111](https://github.com/openminion/openminion/issues/1111), [#1109](https://github.com/openminion/openminion/issues/1109), [#1107](https://github.com/openminion/openminion/issues/1107) | (miner vote; names `docs/system-operations.md` from the issues) Update the `docs/system-operations.md` and `examples/skills/security-reviewer-readonly/SKILL.md` to correct command syntax and add missing context for `openminion debug module` and `artifactctl` usage. | TRIAGED (VERIFIED, score=0.97) — Ready for targeted fix PR. |

## Claims

### 1. `cluster-providers_and_llm` — **VERIFIED** (agreement `0.79`, `3 miners, score=0.79, retried=False`)
The OpenMinion SDK leaks Gemma 4 tool calls in subagent runs due to lack of detection and parsing for its native call syntax, and the Cortensor provider incorrectly reports a configured session when no session_id is set.
- Request IDs: `chatcmpl-dd8064fc-347b-402c-951a-4d3777ebf971, chatcmpl-04e33e06-378c-4a04-8624-251139bf5dd4, chatcmpl-18fd0770-b719-423f-a3cf-15df6115916e` | Approval: `not_needed`

### 2. `cluster-cli_and_doctor` — **UNVERIFIED** (agreement `0.66`, `3 miners, score=0.66, retried=True`)
[UNVERIFIED] The 'cli_and_doctor' subsystem has issues with the CLI commands and database interactions, including a crash on fresh config and incorrect verification reports.
- Request IDs: `chatcmpl-e0a3bb30-96c9-4bf6-a652-2a263fa39549, chatcmpl-86df5b01-4a90-4ff1-a58b-3b0a84a71a40, chatcmpl-dbf70283-7508-4dc6-95b7-b772d75effa6` | Approval: `deny`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-e0a3bb30-96c9-4bf6-a652-2a263fa39549`): {
  "label": "cli_and_doctor",
  "issues": [1121, 1103, 1098, 1097, 1089],
  "summary": "CLI commands for storage verification, agent listing, and model information are experiencing issues with database operations and command behavior, impacting user experience and data integrity.",
  "priority": "P2",
  "next_action": "Update `src/openminion/cli/commands/agent/control.py` to ensure `AgentRegistryStore` runs migrations when the store is opened."
}
  - `local-standin-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_standin`, `chatcmpl-86df5b01-4a90-4ff1-a58b-3b0a84a71a40`): {"label": "cli_and_doctor", "issues": [1103, 1097], "summary": "The CLI subsystem exhibits operational errors on fresh configurations and incorrectly reports database verification status in issues 1103 and 1097.", "priority": "P2", "next_action": "migrate_database(database_path)"}
  - `local-standin-m3` (`mlx-community/Qwen3-8B-4bit`, `local_standin`, `chatcmpl-dbf70283-7508-4dc6-95b7-b772d75effa6`): {"label": "cli_and_doctor", "issues": [1121, 1103, 1098, 1097, 1089], "summary": "The 'cli_and_doctor' subsystem has issues with the CLI commands and database interactions, including a crash on fresh config and incorrect verification reports.", "priority": "P1", "next_action": "Update the database migration logic in registry_store.py to ensure migrations are run on store initialization."}

### 3. `cluster-config_and_storage` — **VERIFIED** (agreement `0.96`, `3 miners, score=0.96, retried=False`)
The storage subsystem causes unbounded growth of `.bak/` directories because Agent runs snapshot policy.db and authored_tools/store.sqlite even when the schema is at head (1125).
- Request IDs: `chatcmpl-e01a2f16-6603-4fc0-9100-0b14880aac57, chatcmpl-bd82fae3-45f0-4b7e-8560-3eed95f8e491, chatcmpl-2acf98ef-7297-4759-be96-c399b2643157` | Approval: `not_needed`

### 4. `cluster-tools_and_security` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
The tools subsystem has issues related to execution path loss (1137), incorrect instance method binding (1131), silent scope escalation from lowercase strings (1124), JSON coercion failures for optional arguments (1116), and silent risk downgrades from misspelled scope strings (1105).
- Request IDs: `chatcmpl-2fb99c3c-fdfe-4036-8c26-7429b7bdd1ef, chatcmpl-8fbbca16-a7f5-4807-863e-16431b72bc84, chatcmpl-f1d729a2-8142-4426-9094-de5f27b934af` | Approval: `not_needed`

### 5. `cluster-memory_and_runtime` — **UNVERIFIED** (agreement `0.85`, `3 miners, score=0.85, retried=True`)
[UNVERIFIED] Issues #1147, #1138, and #1134 in the OpenMinion SDK pertain to memory and runtime functionality, with #1147 involving a validation issue in `_normalize_finalization_status_response()`, #1138 addressing bundle import/export conflicts, and #1134 highlighting a lack of context manager support for `APIRuntime`.
- Request IDs: `chatcmpl-3ded5f8e-e312-42e8-9aec-25fe855e4b71, chatcmpl-a90b6586-dffd-46d7-884c-12638d5a9932, chatcmpl-3cbb7e67-30c8-4abd-a151-06d5de0e0cb3` | Approval: `deny`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-3ded5f8e-e312-42e8-9aec-25fe855e4b71`): {
  "label": "memory_and_runtime",
  "issues": [1147, 1138, 1134],
  "summary": "Issues #1147, #1138, and #1134 in the OpenMinion SDK pertain to memory and runtime functionality, with #1147 involving a validation issue in `_normalize_finalization_status_response()`, #1138 addressing bundle import/export conflicts, and #1134 highlighting a lack of context manager support for `APIRuntime`.",
  "priority": "P2",
  "next_action": "Add `__enter__` and `__exit__` methods to `APIRuntime` in `src/openminion/api/runtime.py`."
}
  - `local-standin-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_standin`, `chatcmpl-a90b6586-dffd-46d7-884c-12638d5a9932`): {"label": "memory_and_runtime", "issues": [1138, 1134], "summary": "Memory portability issues exist where `conflict_mode=\"supersede\"` fails to supersede records and a full export drops candidates (1138), and `APIRuntime` lacks context manager support despite `Agent` having it (1134).", "priority": "P2", "next_action": "Add __enter__ (returns self) and __exit__ (calls close()) to src/openminion/api/runtime.py"}
  - `local-standin-m3` (`mlx-community/Qwen3-8B-4bit`, `local_standin`, `chatcmpl-3cbb7e67-30c8-4abd-a151-06d5de0e0cb3`): {"label": "memory_and_runtime", "issues": [1147, 1145, 1143, 1138, 1134], "summary": "The 'memory_and_runtime' subsystem has issues with tool call validation, model metadata reporting, bundle import/export conflicts, and context manager support, all affecting runtime behavior and data integrity.", "priority": "P2", "next_action": "Implement `__enter__` and `__exit__` in `APIRuntime` to support context manager protocol as seen in `Agent`"}

### 6. `cluster-docs_and_dx` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
The docs_and_dx subsystem has issues with documentation accuracy and missing context for commands and metadata, affecting user experience and reliability.
- Request IDs: `chatcmpl-8c23af86-e973-461e-81b7-2c6af2f9b660, chatcmpl-097f9e44-e964-43d7-891a-deec66bcf9f8, chatcmpl-0d360949-5376-4515-95c6-dd83c67b16b1` | Approval: `not_needed`

### 7. `issue-1141` — **UNVERIFIED** (agreement `0.20`, `3 miners, score=0.20, retried=True`)
[UNVERIFIED] Issue #1141 reports that subagent runs on Gemma 4 return raw tool-call markup instead of the answer, leading to data leakage in 3 out of 3 runs.
- Request IDs: `chatcmpl-1e3fd65b-4ce2-4b33-bd0e-e11d22b060b1, chatcmpl-3129172c-eb6e-4132-82db-dac5a6e6b6c1-split, chatcmpl-9f597701-f964-41ee-8ad7-a82cf5e42ebc-split` | Approval: `deny`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-1e3fd65b-4ce2-4b33-bd0e-e11d22b060b1`): {
  "label": "tools_and_security",
  "issues": [1141],
  "summary": "Issue #1141 reports that subagent runs on Gemma 4 return raw tool-call markup instead of the answer, leading to data leakage in 3 out of 3 runs.",
  "priority": "P2",
  "next_action": "Update the subagent function to properly parse and respond to tool calls."
}
  - `local-standin-m2-injected` (`mlx-community/gemma-4-e4b-it-8bit`, `injected_fault`, `chatcmpl-3129172c-eb6e-4132-82db-dac5a6e6b6c1-split`): {"label": "docs_and_dx", "issues": [1141], "summary": "Issue #1141 is an unrelated Windows UTF-8 BOM JSON decoder crash in legacy provider migration parsing."}
  - `local-standin-m3-injected` (`mlx-community/Qwen3-8B-4bit`, `injected_fault`, `chatcmpl-9f597701-f964-41ee-8ad7-a82cf5e42ebc-split`): {"label": "ci_and_release", "issues": [1141], "summary": "Issue #1141 solely concerns workspace trust defaults and read-only path confinement during bare CLI startup outside a git worktree."}

### 8. `issue-1133` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
Issue #1133 reports that the Cortensor provider uses a default session_id=1, causing the doctor session probe to pass even when the config is unconfigured.
- Request IDs: `chatcmpl-3cbb5d7b-09ad-4485-b3c6-fbe91cd97a66, chatcmpl-1265c6c4-7387-41c1-9588-0fa02928c601, chatcmpl-0bbc6efb-1399-4bd1-bfe8-440ee14fad5a` | Approval: `not_needed`

### 9. `issue-1121` — **VERIFIED** (agreement `0.99`, `3 miners, score=0.99, retried=False`)
Issue #1121 proposes adding a `openminion import claude-code --dry-run` planner to read a user's accumulated changes in Claude Code without performing any actual import, providing a migration plan.
- Request IDs: `chatcmpl-b1295a18-24c0-4e5f-8c36-b25d6517e454, chatcmpl-d392134e-3fca-4adf-909d-66ec073df05d, chatcmpl-997990a3-aa5b-480c-b05d-f19e068daec7` | Approval: `not_needed`

### 10. `issue-1103` — **UNVERIFIED** (agreement `0.60`, `3 miners, score=0.60, retried=True`)
[UNVERIFIED] Issue #1103 reports that the openminion agent list exits with an OperationalError: no such table: daemon_registry when run with a fresh configuration.
- Request IDs: `chatcmpl-54c0b1fe-dd09-4fe1-a985-d278418d0bd4, chatcmpl-ef442d6c-257a-4789-8a24-1008ae3c0123, chatcmpl-4241f1c1-c1eb-4775-bd21-fd87ed348c7d` | Approval: `deny`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-54c0b1fe-dd09-4fe1-a985-d278418d0bd4`): {
  "label": "memory_and_runtime",
  "issues": [1103],
  "summary": "Issue #1103 reports that the openminion agent list command exits with an OperationalError due to a missing 'daemon_registry' table in a fresh configuration, impacting the agent's ability to list available agents.",
  "priority": "P2",
  "next_action": "Update the agent list command to handle the absence of the 'daemon_registry' table in fresh configurations."
}
  - `local-standin-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_standin`, `chatcmpl-ef442d6c-257a-4789-8a24-1008ae3c0123`): {"label": "config_and_storage", "issues": [1103], "summary": "Issue #1103 reports that the openminion agent list exits with an OperationalError: no such table: daemon_registry when run with a fresh configuration.", "priority": "P1", "next_action": "migrate the database schema in the relevant initialization function"}
  - `local-standin-m3` (`mlx-community/Qwen3-8B-4bit`, `local_standin`, `chatcmpl-4241f1c1-c1eb-4775-bd21-fd87ed348c7d`): {"label": "config_and_storage", "issues": [1103], "summary": "OpenMinion issue #1103 reports that the agent list exits with code 1 on a fresh config due to an OperationalError caused by the missing 'daemon_registry' table.", "priority": "P1", "next_action": "Check the database initialization process in the config_and_storage module to ensure the 'daemon_registry' table is created on startup."}

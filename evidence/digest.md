# Quorum Weekly Issue Digest: `openminion/openminion`

> **AI-generated issue digest; not professional, security, or legal advice. Verify critical claims against upstream source records.**

- **Session ID:** `quorum-8ace3a56da`
- **Generated:** `2026-12-13T16:18:51.695445+00:00`
- **Counts:** `10` claims | `5` VERIFIED | `5` UNVERIFIED | `0` OVERRIDDEN | `0` FALLBACK | `0` TIMEOUT
- **Miner Roster (3 distinct models):** `local-standin-m1` -> `mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local-standin-m2` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-standin-m2-injected` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-standin-m3` -> `mlx-community/Qwen3-8B-4bit`, `local-standin-m3-injected` -> `mlx-community/Qwen3-8B-4bit`

## Subagent Cluster Synthesis (parent turn -> `Handoff` `delegate_cluster_summary` -> `cluster_worker` / `IssueClusterSummary`)

### `providers_and_llm` (issues `[1141, 1133]`, via `handoff`)
- **Headline:** LLM Tool Call Handling and Session Configuration Issues
- **Key Theme:** LLM Integration and Session Management
- **Recommended Action:** Investigate Gemma 4's tool call handling to ensure proper integration and configure Cortensor's session_id to avoid unconfigured config probe.

### `cli_and_doctor` (issues `[1121, 1103, 1098, 1097, 1089]`, via `handoff`)
- **Headline:** Various CLI and database-related issues in openminion
- **Key Theme:** Command-line interface improvements and database schema consistency
- **Recommended Action:** Review and address each issue individually, focusing on CLI functionality enhancements and database schema updates to resolve errors and improve reliability.

### `config_and_storage` (issues `[1125]`, via `handoff`)
- **Headline:** Storage: Uncontrolled growth of .bak/ directory due to frequent snapshots
- **Key Theme:** Storage management and snapshot policy
- **Recommended Action:** Implement a retention policy for snapshots and monitor the .bak/ directory growth

### `tools_and_security` (issues `[1137, 1131, 1124, 1116, 1105, 1104]`, via `handoff`)
- **Headline:** Multiple tool execution and security issues in the tools_and_security cluster
- **Key Theme:** Tool execution failures, security misconfigurations, and type coercion issues
- **Recommended Action:** Investigate and address the reported issues, including failure path handling, instance method binding, scope validation, type coercion, and typo handling in tool configurations.

### `memory_and_runtime` (issues `[1147, 1145, 1143, 1138, 1134, 1132]`, via `handoff`)
- **Headline:** Memory and runtime issues related to finalization status, model metadata, bundle import/export, and APIRuntime functionality
- **Key Theme:** Memory management and runtime behavior inconsistencies
- **Recommended Action:** Investigate and address each issue individually, focusing on finalization status handling, model metadata reporting, bundle import/export conflicts, and APIRuntime compatibility with 'with' statement support.

### `docs_and_dx` (issues `[1113, 1111, 1109, 1107, 1095]`, via `handoff`)
- **Headline:** Documentation and DX issues in openminion and related tools
- **Key Theme:** Documentation inaccuracies and missing details in openminion and its ecosystem
- **Recommended Action:** Review and update the documentation to correct the mentioned issues, including command syntax, subcommand availability, and missing dependencies.

## Maintainer Triage Matrix (Actionable Next Steps & Decisions)

| Cluster | Priority | Affected SDK Component | Issue Links | Concrete Next Action | Triage Disposition |
|---|---|---|---|---|---|
| `providers_and_llm` | **P1 (evidence score 5: #1141 says 'leak' +3, #1133 also says 'ignores' +1, repro in #1141 +1, voted P2 +0; voted P2 2/3)** | `openminion/modules/llm/providers/` | [#1141](https://github.com/openminion/openminion/issues/1141), [#1133](https://github.com/openminion/openminion/issues/1133) | (miner vote; names `_raw_tool_markup_re` from the issues) Update `_RAW_TOOL_MARKUP_RE` and `_RAW_XML_TOOL_WRAPPER_RE` to include patterns for Gemma 4's native call syntax. | TRIAGED (VERIFIED, score=0.79) — Ready for targeted fix PR. Split, held for review: #1141. |
| `cli_and_doctor` | **P1 (evidence score 6: #1098 says 'overwrites' +3, #1103 also says 'OperationalError' +1, repro in #1121 +1, 5 reports +1, voted P2 +0; voted P2 2/3)** | `openminion/cli/ & services/health/probes.py` | [#1121](https://github.com/openminion/openminion/issues/1121), [#1103](https://github.com/openminion/openminion/issues/1103), [#1098](https://github.com/openminion/openminion/issues/1098), [#1097](https://github.com/openminion/openminion/issues/1097) | (miner vote; names `src/openminion/cli/commands/agent/control.py` from the issues) Update `src/openminion/cli/commands/agent/control.py` to ensure `AgentRegistryStore` runs migrations when the store is opened. | HOLD — miner decision split (score=0.35 < threshold=0.67; majority label=cli_and_doctor; dissenting=local-standin-m2 same label, cited [1097, 1103] vs [1089, 1097, 1098, 1103, 1121], local-standin-m3 same label, priority P1 vs P2) (`UNVERIFIED`; human review required). Split, held for review: #1103. |
| `config_and_storage` | **P3 (evidence score 1: repro in #1125 +1, voted P2 +0; voted P2 3/3)** | `openminion/base/config/ & storage/` | [#1125](https://github.com/openminion/openminion/issues/1125) | (miner vote; names `modules/storage/migrations/runner.py` from the issues) check whether the database is already at the target in modules/storage/migrations/runner.py | TRIAGED (VERIFIED, score=0.96) — Ready for targeted fix PR. |
| `tools_and_security` | **P1 (evidence score 6: #1137 says 'bypass' +3, #1105 also says 'security-relevant' +1, repro in #1137 +1, 6 reports +1, voted P2 +0; voted P2 3/3)** | `openminion/modules/tool/ & policy/` | [#1137](https://github.com/openminion/openminion/issues/1137), [#1131](https://github.com/openminion/openminion/issues/1131), [#1124](https://github.com/openminion/openminion/issues/1124), [#1116](https://github.com/openminion/openminion/issues/1116) | (miner vote; names `_decorate` from the issues) Fix the `_decorate` function in `src/openminion/tools/decorator.py` to validate and normalize `min_scope` values. | TRIAGED (VERIFIED, score=0.97) — Ready for targeted fix PR. |
| `memory_and_runtime` | **P1 (evidence score 6: #1134 says 'leaks' +3, #1119 also says 'ValueError' +1, repro in #1147 +1, 11 reports +1, voted P2 +0; voted P2 2/3)** | `openminion/modules/memory/ & runtime/` | [#1147](https://github.com/openminion/openminion/issues/1147), [#1145](https://github.com/openminion/openminion/issues/1145), [#1143](https://github.com/openminion/openminion/issues/1143), [#1138](https://github.com/openminion/openminion/issues/1138) | (miner vote; names `__enter__` from the issues) Add `__enter__` and `__exit__` methods to `APIRuntime` in `src/openminion/api/runtime.py`. | HOLD — miner decision split (score=0.64 < threshold=0.67; majority label=memory_and_runtime; dissenting=local-standin-m3 same label, cited [1134, 1138, 1143, 1145, 1147] vs [1134, 1138, 1147]; priority P1 vs P2) (`UNVERIFIED`; human review required). |
| `docs_and_dx` | **P3 (evidence score -2: 5 reports +1, docs cluster -2, voted P3 -1; voted P3 2/3)** | `docs/` | [#1113](https://github.com/openminion/openminion/issues/1113), [#1111](https://github.com/openminion/openminion/issues/1111), [#1109](https://github.com/openminion/openminion/issues/1109), [#1107](https://github.com/openminion/openminion/issues/1107) | (miner vote; names `examples/skills/security-reviewer-readonly/skill.md` from the issues) drop the `openminion ` prefix in examples/skills/security-reviewer-readonly/SKILL.md | HOLD — miner decision split (score=0.66 < threshold=0.67; majority label=docs_and_dx; dissenting=local-standin-m3 same label, priority P2 vs P3) (`UNVERIFIED`; human review required). |

## Claims

### 1. `cluster-providers_and_llm` — **VERIFIED** (agreement `0.79`, `3 miners, score=0.79, retried=False`)
The OpenMinion SDK leaks Gemma 4 tool calls in subagent runs due to lack of detection and parsing for its native call syntax, and the Cortensor provider incorrectly reports a configured session when no session_id is set.
- Request IDs: `chatcmpl-308455a0-e915-4bf3-89a3-7917923833fc, chatcmpl-3b824d82-6a4e-4deb-8b74-ef3d860f09cd, chatcmpl-481ec16b-6aaa-44a0-b838-6adf59402dcc` | Approval: `not_needed`

### 2. `cluster-cli_and_doctor` — **UNVERIFIED** (agreement `0.35`, `3 miners, score=0.35, retried=True`)
[UNVERIFIED] CLI commands for storage verification, agent listing, and model information are experiencing issues with database operations and command behavior, impacting user experience and data integrity.
- Request IDs: `chatcmpl-b9d985cf-333a-43f1-8e7d-1536713c964d, chatcmpl-e9213bc3-726a-41f7-9ec2-e531d0c68022, chatcmpl-960e5fae-921a-42a5-a983-3b90714d3e9e` | Approval: `deny`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-b9d985cf-333a-43f1-8e7d-1536713c964d`): {
  "label": "cli_and_doctor",
  "issues": [1121, 1103, 1098, 1097, 1089],
  "summary": "CLI commands for storage verification, agent listing, and model information are experiencing issues with database operations and command behavior, impacting user experience and data integrity.",
  "priority": "P2",
  "next_action": "Update `src/openminion/cli/commands/agent/control.py` to ensure `AgentRegistryStore` runs migrations when the store is opened."
}
  - `local-standin-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_standin`, `chatcmpl-e9213bc3-726a-41f7-9ec2-e531d0c68022`): {"label": "cli_and_doctor", "issues": [1103, 1097], "summary": "The CLI subsystem exhibits operational errors on fresh configurations and incorrectly reports storage verification status for issues 1103 and 1097.", "priority": "P2", "next_action": "Run migrate_database(\"$D/state/openminion.db\")"}
  - `local-standin-m3` (`mlx-community/Qwen3-8B-4bit`, `local_standin`, `chatcmpl-960e5fae-921a-42a5-a983-3b90714d3e9e`): {"label": "cli_and_doctor", "issues": [1121, 1103, 1098, 1097, 1089], "summary": "The 'cli_and_doctor' subsystem has issues with the CLI commands and database interactions, including a crash due to missing database tables and incorrect behavior in storage verification.", "priority": "P1", "next_action": "Update the registry_store.py to include the migration call on initialization to ensure the database table exists before querying."}

### 3. `cluster-config_and_storage` — **VERIFIED** (agreement `0.96`, `3 miners, score=0.96, retried=False`)
The storage subsystem causes unbounded growth of `.bak/` directories because Agent runs snapshot policy.db and authored_tools/store.sqlite even when the schema is already at head (1125).
- Request IDs: `chatcmpl-7c7aa91a-6ee8-4eaa-99ff-dbdc9b62b4d0, chatcmpl-ce6a02ae-2080-4892-8e2a-25f292cbe56a, chatcmpl-5bb5bc00-6451-4170-bc87-c0fb05ccf916` | Approval: `not_needed`

### 4. `cluster-tools_and_security` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
The 'tools_and_security' subsystem has multiple issues in openminion 0.1.26, including failure to handle policy denials, incorrect error reporting, and improper scope validation.
- Request IDs: `chatcmpl-282309f1-cd5a-46a5-a7b6-9f457b059a0c, chatcmpl-4d26ed17-a937-4957-9720-57fa9bc0858d, chatcmpl-7e092a21-958f-4b80-8fea-a4f941e86daf` | Approval: `not_needed`

### 5. `cluster-memory_and_runtime` — **UNVERIFIED** (agreement `0.64`, `3 miners, score=0.64, retried=True`)
[UNVERIFIED] Issues #1147, #1138, and #1134 in the OpenMinion SDK pertain to memory and runtime functionality, with #1147 involving a validation issue in `_normalize_finalization_status_response()`, #1138 addressing bundle import/export conflicts, and #1134 highlighting a lack of context manager support for `APIRuntime`.
- Request IDs: `chatcmpl-0d50bb30-d97d-4ad2-b951-82d93955f4da, chatcmpl-3f352ae3-6f01-480c-9b00-0349a5953fbd, chatcmpl-95740383-c0f6-4d37-a158-de34b75a2f11` | Approval: `deny`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-0d50bb30-d97d-4ad2-b951-82d93955f4da`): {
  "label": "memory_and_runtime",
  "issues": [1147, 1138, 1134],
  "summary": "Issues #1147, #1138, and #1134 in the OpenMinion SDK pertain to memory and runtime functionality, with #1147 involving a validation issue in `_normalize_finalization_status_response()`, #1138 addressing bundle import/export conflicts, and #1134 highlighting a lack of context manager support for `APIRuntime`.",
  "priority": "P2",
  "next_action": "Add `__enter__` and `__exit__` methods to `APIRuntime` in `src/openminion/api/runtime.py`."
}
  - `local-standin-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_standin`, `chatcmpl-3f352ae3-6f01-480c-9b00-0349a5953fbd`): {"label": "memory_and_runtime", "issues": [1147, 1138, 1134], "summary": "The memory and runtime subsystems exhibit issues where native finalization status tool calls are ignored (1147), memory bundle imports fail to supersede existing records or drop candidates during full export (1138), and APIRuntime lacks context manager support (1134).", "priority": "P2", "next_action": "Add __enter__ (returns self) and __exit__ (calls close()) to src/openminion/api/runtime.py"}
  - `local-standin-m3` (`mlx-community/Qwen3-8B-4bit`, `local_standin`, `chatcmpl-95740383-c0f6-4d37-a158-de34b75a2f11`): {"label": "memory_and_runtime", "issues": [1147, 1145, 1143, 1138, 1134], "summary": "The 'memory_and_runtime' subsystem has issues with tool call validation, model metadata reporting, memory bundle import/export, and context manager support, leading to disallowed tool errors and data loss.", "priority": "P1", "next_action": "Implement `__enter__` and `__exit__` in `APIRuntime` to support context manager protocol as per issue #1134"}

### 6. `cluster-docs_and_dx` — **UNVERIFIED** (agreement `0.66`, `3 miners, score=0.66, retried=True`)
[UNVERIFIED] The docs_and_dx cluster contains issues regarding incorrect command syntax in documentation (1113, 1111, 1109), missing prerequisites for linting (1107), and undocumented metadata fields in the SDK API (1095).
- Request IDs: `chatcmpl-d9dd170a-dc4a-49d8-803b-4abfd2bd8b67, chatcmpl-14cb5012-ba5e-40e3-a7b3-14f651d5bd23, chatcmpl-fa1693c3-c768-463e-8f9b-8caa86533c64` | Approval: `deny`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-d9dd170a-dc4a-49d8-803b-4abfd2bd8b67`): {
  "label": "docs_and_dx",
  "issues": [1113, 1111, 1109, 1107, 1095],
  "summary": "The OpenMinion SDK documentation and CLI examples contain errors and omissions that need correction, including missing documentation for `openminion artifactctl view`, `opsctl command-plan`, `openminion debug module`, and `make lint` requirements, as well as the absence of documented metadata in the `AgentRunResult` class.",
  "priority": "P3",
  "next_action": "Submit a pull request to correct the documentation and add the missing metadata fields to the `AgentRunResult` class."
}
  - `local-standin-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_standin`, `chatcmpl-14cb5012-ba5e-40e3-a7b3-14f651d5bd23`): {"label": "docs_and_dx", "issues": [1113, 1111, 1109, 1107, 1095], "summary": "The docs_and_dx cluster contains issues regarding incorrect command syntax in documentation (1113, 1111, 1109), missing prerequisites for linting (1107), and undocumented metadata fields in the SDK API (1095).", "priority": "P3", "next_action": "drop the `openminion ` prefix in examples/skills/security-reviewer-readonly/SKILL.md"}
  - `local-standin-m3` (`mlx-community/Qwen3-8B-4bit`, `local_standin`, `chatcmpl-fa1693c3-c768-463e-8f9b-8caa86533c64`): {"label": "docs_and_dx", "issues": [1113, 1111, 1109, 1107, 1095], "summary": "The docs_and_dx subsystem has issues with documentation accuracy and clarity, including incorrect CLI examples, missing parameters, and undocumented metadata fields in the SDK.", "priority": "P2", "next_action": "Update the `docs/system-operations.md` and `examples/skills/security-reviewer-readonly/SKILL.md` to correct CLI examples and remove the `openminion` prefix in the skill's command."}

### 7. `issue-1141` — **UNVERIFIED** (agreement `0.20`, `3 miners, score=0.20, retried=True`)
[UNVERIFIED] Issue #1141 reports that subagent runs on Gemma 4 return raw tool-call markup instead of the answer, leading to data leakage in 3 out of 3 runs.
- Request IDs: `chatcmpl-31b0fcaa-4353-4c41-a341-25e9e5d28713, chatcmpl-2d122e5b-3842-4cc5-9a5b-9df06873c62f-split, chatcmpl-bbe6827c-1402-44f5-9211-016fd1ac4120-split` | Approval: `deny`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-31b0fcaa-4353-4c41-a341-25e9e5d28713`): {
  "label": "tools_and_security",
  "issues": [1141],
  "summary": "Issue #1141 reports that subagent runs on Gemma 4 return raw tool-call markup instead of the answer, leading to data leakage in 3 out of 3 runs.",
  "priority": "P2",
  "next_action": "Update the subagent function to properly parse and respond to tool calls."
}
  - `local-standin-m2-injected` (`mlx-community/gemma-4-e4b-it-8bit`, `injected_fault`, `chatcmpl-2d122e5b-3842-4cc5-9a5b-9df06873c62f-split`): {"label": "docs_and_dx", "issues": [1141], "summary": "Issue #1141 is an unrelated Windows UTF-8 BOM JSON decoder crash in legacy provider migration parsing."}
  - `local-standin-m3-injected` (`mlx-community/Qwen3-8B-4bit`, `injected_fault`, `chatcmpl-bbe6827c-1402-44f5-9211-016fd1ac4120-split`): {"label": "ci_and_release", "issues": [1141], "summary": "Issue #1141 solely concerns workspace trust defaults and read-only path confinement during bare CLI startup outside a git worktree."}

### 8. `issue-1133` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
Issue #1133 reports that the Cortensor provider uses a default session_id=1, causing the doctor session probe to pass even when the config is unconfigured.
- Request IDs: `chatcmpl-6d4b6d81-df64-4d0d-b21e-0cf5ff2dbfc7, chatcmpl-a2a4aff3-9a57-4b94-843c-6b6630e4425c, chatcmpl-82b3f697-9e92-418d-8a2b-1d8601ed2462` | Approval: `not_needed`

### 9. `issue-1121` — **VERIFIED** (agreement `0.68`, `3 miners, score=0.68, retried=False`)
Issue #1121 reports the need to add a read-only `openminion import claude-code --dry-run` planner to report the migration plan without writing data.
- Request IDs: `chatcmpl-a5145579-e50a-4c21-9609-9be1876b2b03, chatcmpl-c44db02e-a9c9-4f25-bace-738858a25422, chatcmpl-2e77edd8-629e-4bc9-a42a-848b22e4b166` | Approval: `not_needed`

### 10. `issue-1103` — **UNVERIFIED** (agreement `0.60`, `3 miners, score=0.60, retried=True`)
[UNVERIFIED] Issue #1103 reports that the openminion agent list exits with status 1 on a fresh configuration due to an OperationalError: no such table: daemon_registry.
- Request IDs: `chatcmpl-66f197a4-7092-4b08-b9e1-5e468070778f, chatcmpl-3d822b31-5c42-4523-a3f0-a4c1d1f78a1e, chatcmpl-24f56df9-c086-44dd-9988-0be383713def` | Approval: `deny`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-66f197a4-7092-4b08-b9e1-5e468070778f`): {
  "label": "memory_and_runtime",
  "issues": [1103],
  "summary": "Issue #1103 reports that the openminion agent list command exits with an OperationalError due to a missing 'daemon_registry' table in a fresh configuration, impacting the agent's ability to list available agents.",
  "priority": "P2",
  "next_action": "Update the agent list command to handle the absence of the 'daemon_registry' table in fresh configurations."
}
  - `local-standin-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_standin`, `chatcmpl-3d822b31-5c42-4523-a3f0-a4c1d1f78a1e`): {"label": "config_and_storage", "issues": [1103], "summary": "Issue #1103 reports that the openminion agent list exits with status 1 on a fresh configuration due to an OperationalError: no such table: daemon_registry.", "priority": "P1", "next_action": "fix the database initialization in openminion"}
  - `local-standin-m3` (`mlx-community/Qwen3-8B-4bit`, `local_standin`, `chatcmpl-24f56df9-c086-44dd-9988-0be383713def`): {"label": "config_and_storage", "issues": [1103], "summary": "OpenMinion issue #1103 reports that the agent list exits with code 1 on a fresh config due to an OperationalError caused by the missing 'daemon_registry' table.", "priority": "P1", "next_action": "Check the database initialization in the config_and_storage module to ensure the 'daemon_registry' table is created on first run."}

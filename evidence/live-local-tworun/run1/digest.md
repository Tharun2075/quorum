# Quorum Weekly Issue Digest: `openminion/openminion`

> **AI-generated issue digest; not professional, security, or legal advice. Verify critical claims against upstream source records.**

- **Session ID:** `quorum-92b71d1e8f`
- **Generated:** `2026-12-13T16:26:49.147610+00:00`
- **Counts:** `10` claims | `4` VERIFIED | `6` UNVERIFIED | `0` OVERRIDDEN | `0` FALLBACK | `0` TIMEOUT
- **Miner Roster (3 distinct models):** `local-standin-m1` -> `mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local-standin-m2` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-standin-m2-injected` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-standin-m3` -> `mlx-community/Qwen3-8B-4bit`, `local-standin-m3-injected` -> `mlx-community/Qwen3-8B-4bit`

## Subagent Cluster Synthesis (parent turn -> `Handoff` `delegate_cluster_summary` -> `cluster_worker` / `IssueClusterSummary`)

### `providers_and_llm` (issues `[1141, 1133]`, via `handoff`)
- **Headline:** LLM Tool Call Handling and Session Configuration Issues
- **Key Theme:** LLM Integration and Session Management
- **Recommended Action:** Investigate Gemma 4 text tool call handling to ensure proper integration and configure Cortensor provider session_id to avoid unconfigured config probe.

### `cli_and_doctor` (issues `[1121, 1103, 1098, 1097, 1089]`, via `handoff`)
- **Headline:** Various CLI and database-related issues in openminion
- **Key Theme:** Command-line interface improvements and database schema consistency
- **Recommended Action:** Address each issue by reviewing the respective CLI commands and database schema to ensure consistency and correct error handling.

### `config_and_storage` (issues `[1125]`, via `handoff`)
- **Headline:** Storage: Uncontrolled growth of .bak/ directory due to frequent snapshots
- **Key Theme:** Storage management and snapshot policy
- **Recommended Action:** Implement a retention policy for snapshots and monitor the .bak/ directory growth.

### `tools_and_security` (issues `[1137, 1131, 1124, 1116, 1105, 1104]`, via `handoff`)
- **Headline:** Multiple tool execution and security issues in the tools_and_security cluster
- **Key Theme:** Tool execution failures, security misconfigurations, and type coercion issues
- **Recommended Action:** Investigate and address the reported issues, including failure path handling, instance method binding, scope validation, type coercion, and typo handling in tool configurations.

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
| `cli_and_doctor` | **P1 (evidence score 6: #1098 says 'overwrites' +3, #1103 also says 'OperationalError' +1, repro in #1121 +1, 5 reports +1, voted P2 +0; voted P2 3/3)** | `openminion/cli/ & services/health/probes.py` | [#1121](https://github.com/openminion/openminion/issues/1121), [#1103](https://github.com/openminion/openminion/issues/1103), [#1098](https://github.com/openminion/openminion/issues/1098), [#1097](https://github.com/openminion/openminion/issues/1097) | (miner vote; names `src/openminion/cli/commands/agent/control.py` from the issues) Update `src/openminion/cli/commands/agent/control.py` to ensure `AgentRegistryStore` runs migrations when the store is opened. | HOLD — miner decision split (score=0.65 < threshold=0.67; majority label=cli_and_doctor; dissenting=local-standin-m2 same label, cited [1097, 1103] vs [1089, 1097, 1098, 1103, 1121]) (`UNVERIFIED`; human review required). Split, held for review: #1103. |
| `config_and_storage` | **P3 (evidence score 1: repro in #1125 +1, voted P2 +0; voted P2 3/3)** | `openminion/base/config/ & storage/` | [#1125](https://github.com/openminion/openminion/issues/1125) | (miner vote; names `modules/storage/migrations/runner.py` from the issues) check whether the database is already at the target in modules/storage/migrations/runner.py | TRIAGED (VERIFIED, score=0.96) — Ready for targeted fix PR. |
| `tools_and_security` | **P1 (evidence score 6: #1137 says 'bypass' +3, #1105 also says 'security-relevant' +1, repro in #1137 +1, 6 reports +1, voted P2 +0; voted P2 2/3)** | `openminion/modules/tool/ & policy/` | [#1137](https://github.com/openminion/openminion/issues/1137), [#1131](https://github.com/openminion/openminion/issues/1131), [#1124](https://github.com/openminion/openminion/issues/1124), [#1116](https://github.com/openminion/openminion/issues/1116) | (miner vote; names `min_scope` from the issues) validate min_scope against the documented scope set in src/openminion/tools/decorator.py::_decorate | HOLD — miner decision split (score=0.67 < threshold=0.67; majority label=tools_and_security; dissenting=local-standin-m3 same label, priority P1 vs P2) (`UNVERIFIED`; human review required). |
| `memory_and_runtime` | **P1 (evidence score 6: #1134 says 'leaks' +3, #1119 also says 'ValueError' +1, repro in #1147 +1, 11 reports +1, voted P2 +0; voted P2 3/3)** | `openminion/modules/memory/ & runtime/` | [#1147](https://github.com/openminion/openminion/issues/1147), [#1145](https://github.com/openminion/openminion/issues/1145), [#1143](https://github.com/openminion/openminion/issues/1143), [#1138](https://github.com/openminion/openminion/issues/1138) | (miner vote; names `__enter__` from the issues) Add `__enter__` and `__exit__` methods to `APIRuntime` in `src/openminion/api/runtime.py`. | HOLD — issue-ID set mismatch: local-standin-m3 cited [1134, 1138, 1143, 1145, 1147] vs [1134, 1138, 1147] (`UNVERIFIED`; human review required). |
| `docs_and_dx` | **P3 (evidence score -2: 5 reports +1, docs cluster -2, voted P3 -1; voted P3 2/3)** | `docs/` | [#1113](https://github.com/openminion/openminion/issues/1113), [#1111](https://github.com/openminion/openminion/issues/1111), [#1109](https://github.com/openminion/openminion/issues/1109), [#1107](https://github.com/openminion/openminion/issues/1107) | (miner vote; names `examples/skills/security-reviewer-readonly/skill.md` from the issues) drop the `openminion ` prefix in examples/skills/security-reviewer-readonly/SKILL.md | HOLD — miner decision split (score=0.66 < threshold=0.67; majority label=docs_and_dx; dissenting=local-standin-m3 same label, priority P2 vs P3) (`UNVERIFIED`; human review required). |

## Claims

### 1. `cluster-providers_and_llm` — **VERIFIED** (agreement `0.79`, `3 miners, score=0.79, retried=False`)
The OpenMinion SDK leaks Gemma 4 tool calls in subagent runs due to lack of detection and parsing for its native call syntax, and the Cortensor provider incorrectly reports a configured session when no session_id is set.
- Request IDs: `chatcmpl-1f30516b-970e-4229-83e9-cde9bcfa87dd, chatcmpl-3e818bed-630e-4aa6-a78e-aa80523408a8, chatcmpl-5d15838b-f925-48e7-b3d1-e52733652cdd` | Approval: `not_needed`

### 2. `cluster-cli_and_doctor` — **UNVERIFIED** (agreement `0.65`, `3 miners, score=0.65, retried=True`)
[UNVERIFIED] CLI commands for storage verification, agent listing, and model information are experiencing issues with database operations and command behavior, impacting user experience and data integrity.
- Request IDs: `chatcmpl-4b776cb0-efd8-466c-8a32-4b28462d346d, chatcmpl-b7d412ce-c2e2-4108-bd30-bb79baddc005, chatcmpl-2caa2f0c-4982-4234-9c20-539d0397886a` | Approval: `deny`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-4b776cb0-efd8-466c-8a32-4b28462d346d`): {
  "label": "cli_and_doctor",
  "issues": [1121, 1103, 1098, 1097, 1089],
  "summary": "CLI commands for storage verification, agent listing, and model information are experiencing issues with database operations and command behavior, impacting user experience and data integrity.",
  "priority": "P2",
  "next_action": "Update `src/openminion/cli/commands/agent/control.py` to ensure `AgentRegistryStore` runs migrations when the store is opened."
}
  - `local-standin-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_standin`, `chatcmpl-b7d412ce-c2e2-4108-bd30-bb79baddc005`): {"label": "cli_and_doctor", "issues": [1103, 1097], "summary": "The CLI subsystem exhibits operational errors on fresh configurations and incorrectly reports storage verification status for issues 1103 and 1097.", "priority": "P2", "next_action": "Run migrate_database(\"$D/state/openminion.db\")"}
  - `local-standin-m3` (`mlx-community/Qwen3-8B-4bit`, `local_standin`, `chatcmpl-2caa2f0c-4982-4234-9c20-539d0397886a`): {"label": "cli_and_doctor", "issues": [1121, 1103, 1098, 1097, 1089], "summary": "The 'cli_and_doctor' subsystem has issues with the CLI commands and database interactions, including a missing database table and incorrect error handling.", "priority": "P2", "next_action": "Update the `AgentRegistryStore` initialization in `src/openminion/modules/storage/runtime/registry_store.py` to include the migration call."}

### 3. `cluster-config_and_storage` — **VERIFIED** (agreement `0.96`, `3 miners, score=0.96, retried=False`)
The storage subsystem causes unbounded growth of `.bak/` directories because snapshots are taken on every Agent run regardless of schema migration status (1125).
- Request IDs: `chatcmpl-8b641404-169e-45d4-bb5a-f08a9b8c038f, chatcmpl-f53a8c49-5e33-4410-b619-9c1f028f41d4, chatcmpl-94e6b437-de0a-480a-af53-f89b49e99002` | Approval: `not_needed`

### 4. `cluster-tools_and_security` — **UNVERIFIED** (agreement `0.67`, `3 miners, score=0.67, retried=True`)
[UNVERIFIED] The tools subsystem exhibits issues related to execution path loss (1137), incorrect instance method binding (1131), silent scope escalation from invalid strings (1124, 1105), and JSON coercion failures for optional arguments (1116).
- Request IDs: `chatcmpl-8f9f28d9-270a-4e48-9561-68b8b87e5d3e, chatcmpl-35e5e2e0-5af4-4bd6-a6b5-62df794291e9, chatcmpl-a48eb45b-cffd-40bf-a6e4-696cc876f317` | Approval: `deny`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-8f9f28d9-270a-4e48-9561-68b8b87e5d3e`): {
  "label": "tools_and_security",
  "issues": [1137, 1131, 1124, 1116, 1105],
  "summary": "Security vulnerabilities and incorrect behavior in tool execution and scope validation, including loss of failure paths, incorrect tool execution results, and unvalidated scope strings.",
  "priority": "P2",
  "next_action": "Review and update the `execute_tool_spec_call` function in `src/openminion/modules/tool/runtime/registry_toolspec.py` to ensure proper handling of failure paths and watch-target mismatches."
}
  - `local-standin-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_standin`, `chatcmpl-35e5e2e0-5af4-4bd6-a6b5-62df794291e9`): {"label": "tools_and_security", "issues": [1137, 1131, 1124, 1116, 1105], "summary": "The tools subsystem exhibits issues related to execution path loss (1137), incorrect instance method binding (1131), silent scope escalation from invalid strings (1124, 1105), and JSON coercion failures for optional arguments (1116).", "priority": "P2", "next_action": "validate min_scope against the documented scope set in src/openminion/tools/decorator.py::_decorate"}
  - `local-standin-m3` (`mlx-community/Qwen3-8B-4bit`, `local_standin`, `chatcmpl-a48eb45b-cffd-40bf-a6e4-696cc876f317`): {"label": "tools_and_security", "issues": [1137, 1131, 1124, 1116, 1105], "summary": "The 'tools_and_security' subsystem has multiple issues in OpenMinion 0.1.26, including execution errors and security scope validation problems.", "priority": "P1", "next_action": "Fix the scope validation in openminion/tools/decorator.py::_decorate to reject invalid min_scope values and normalize them to the documented set."}

### 5. `cluster-memory_and_runtime` — **UNVERIFIED** (agreement `0.90`, `3 miners, score=0.90, retried=True`)
[UNVERIFIED] Issues #1147, #1138, and #1134 in the OpenMinion SDK pertain to memory and runtime functionality, with #1147 involving a validation issue in `_normalize_finalization_status_response()`, #1138 addressing bundle import/export conflicts, and #1134 highlighting a lack of context manager support for `APIRuntime`.
- Request IDs: `chatcmpl-8c4bbe57-67d9-405f-ab5b-af0cb64ca13e, chatcmpl-93c4ac38-100c-4db4-a947-1709659063e0, chatcmpl-626ed652-a9e1-40e9-b9ca-fb381bedd60a` | Approval: `deny`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-8c4bbe57-67d9-405f-ab5b-af0cb64ca13e`): {
  "label": "memory_and_runtime",
  "issues": [1147, 1138, 1134],
  "summary": "Issues #1147, #1138, and #1134 in the OpenMinion SDK pertain to memory and runtime functionality, with #1147 involving a validation issue in `_normalize_finalization_status_response()`, #1138 addressing bundle import/export conflicts, and #1134 highlighting a lack of context manager support for `APIRuntime`.",
  "priority": "P2",
  "next_action": "Add `__enter__` and `__exit__` methods to `APIRuntime` in `src/openminion/api/runtime.py`."
}
  - `local-standin-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_standin`, `chatcmpl-93c4ac38-100c-4db4-a947-1709659063e0`): {"label": "memory_and_runtime", "issues": [1147, 1138, 1134], "summary": "The memory and runtime subsystems exhibit issues where native tool calls are ignored during finalization (1147), memory bundle operations fail to correctly supersede or export candidates (1138), and APIRuntime lacks context manager support (1134).", "priority": "P2", "next_action": "Add __enter__ (returns self) and __exit__ (calls close()) to src/openminion/api/runtime.py"}
  - `local-standin-m3` (`mlx-community/Qwen3-8B-4bit`, `local_standin`, `chatcmpl-626ed652-a9e1-40e9-b9ca-fb381bedd60a`): {"label": "memory_and_runtime", "issues": [1147, 1145, 1143, 1138, 1134], "summary": "The 'memory_and_runtime' subsystem has issues with tool call validation, model metadata reporting, bundle import/export conflicts, and context manager support, all affecting runtime behavior and data integrity.", "priority": "P2", "next_action": "Implement `__enter__` and `__exit__` in `APIRuntime` to support context manager protocol as seen in `Agent`"}

### 6. `cluster-docs_and_dx` — **UNVERIFIED** (agreement `0.66`, `3 miners, score=0.66, retried=True`)
[UNVERIFIED] The docs_and_dx cluster contains issues regarding incorrect command syntax in documentation (1113, 1111, 1109), missing prerequisites for linting (1107), and undocumented metadata fields in the SDK (1095).
- Request IDs: `chatcmpl-31a805ba-5bef-4029-b917-21df6b0269d3, chatcmpl-ce0c90bb-abe1-4b5d-a8a9-3c06bb5db16d, chatcmpl-be9bc8b3-6ce7-4339-b82b-a1df5e3a24a5` | Approval: `deny`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-31a805ba-5bef-4029-b917-21df6b0269d3`): {
  "label": "docs_and_dx",
  "issues": [1113, 1111, 1109, 1107, 1095],
  "summary": "The OpenMinion SDK documentation and CLI examples contain errors and omissions that need correction, including missing documentation for `openminion artifactctl view`, `opsctl command-plan`, `openminion debug module`, and `make lint` requirements, as well as the absence of documented metadata in the `AgentRunResult` class.",
  "priority": "P3",
  "next_action": "Submit a pull request to correct the documentation and add the missing metadata fields to the `AgentRunResult` class."
}
  - `local-standin-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_standin`, `chatcmpl-ce0c90bb-abe1-4b5d-a8a9-3c06bb5db16d`): {"label": "docs_and_dx", "issues": [1113, 1111, 1109, 1107, 1095], "summary": "The docs_and_dx cluster contains issues regarding incorrect command syntax in documentation (1113, 1111, 1109), missing prerequisites for linting (1107), and undocumented metadata fields in the SDK (1095).", "priority": "P3", "next_action": "drop the `openminion ` prefix in examples/skills/security-reviewer-readonly/SKILL.md"}
  - `local-standin-m3` (`mlx-community/Qwen3-8B-4bit`, `local_standin`, `chatcmpl-be9bc8b3-6ce7-4339-b82b-a1df5e3a24a5`): {"label": "docs_and_dx", "issues": [1113, 1111, 1109, 1107, 1095], "summary": "The docs_and_dx subsystem has issues with documentation accuracy and clarity, including incorrect CLI examples, missing required flags, and undocumented metadata fields in the SDK.", "priority": "P2", "next_action": "Update the `docs/system-operations.md` and `examples/skills/security-reviewer-readonly/SKILL.md` to correct CLI examples and remove the `openminion` prefix in the skill's command."}

### 7. `issue-1141` — **UNVERIFIED** (agreement `0.20`, `3 miners, score=0.20, retried=True`)
[UNVERIFIED] Issue #1141 reports that subagent runs on Gemma 4 return raw tool-call markup instead of the answer, leading to data leakage in 3 out of 3 runs.
- Request IDs: `chatcmpl-8ad040b7-441e-44d8-98d4-40a34d81975d, chatcmpl-26ca28cd-48cd-4f5d-b6ad-90dd10a517d2-split, chatcmpl-fac5d94d-39b5-4603-9636-b60c2317e406-split` | Approval: `deny`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-8ad040b7-441e-44d8-98d4-40a34d81975d`): {
  "label": "tools_and_security",
  "issues": [1141],
  "summary": "Issue #1141 reports that subagent runs on Gemma 4 return raw tool-call markup instead of the answer, leading to data leakage in 3 out of 3 runs.",
  "priority": "P2",
  "next_action": "Update the subagent function to properly parse and respond to tool calls."
}
  - `local-standin-m2-injected` (`mlx-community/gemma-4-e4b-it-8bit`, `injected_fault`, `chatcmpl-26ca28cd-48cd-4f5d-b6ad-90dd10a517d2-split`): {"label": "docs_and_dx", "issues": [1141], "summary": "Issue #1141 is an unrelated Windows UTF-8 BOM JSON decoder crash in legacy provider migration parsing."}
  - `local-standin-m3-injected` (`mlx-community/Qwen3-8B-4bit`, `injected_fault`, `chatcmpl-fac5d94d-39b5-4603-9636-b60c2317e406-split`): {"label": "ci_and_release", "issues": [1141], "summary": "Issue #1141 solely concerns workspace trust defaults and read-only path confinement during bare CLI startup outside a git worktree."}

### 8. `issue-1133` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
Issue #1133 reports that the Cortensor provider uses a default session_id=1, causing the doctor session probe to pass even when the config is unconfigured.
- Request IDs: `chatcmpl-f6277665-a6da-45ca-9c2a-103426b8ae20, chatcmpl-576f3677-3cd9-4156-b62b-b6f30561cd72, chatcmpl-ded29ef9-70bc-4de3-9e8b-154c244caefa` | Approval: `not_needed`

### 9. `issue-1121` — **VERIFIED** (agreement `0.68`, `3 miners, score=0.68, retried=False`)
Issue #1121 reports the need to add a read-only `openminion import claude-code --dry-run` planner to report the migration plan without writing data.
- Request IDs: `chatcmpl-53507a5a-99e8-4db9-8ad9-f300cfba49e6, chatcmpl-8d62fc60-e76c-4331-a6a7-c3d3dce7b3ed, chatcmpl-80fbecc6-03b1-48b5-8d38-a3d6ae30cac7` | Approval: `not_needed`

### 10. `issue-1103` — **UNVERIFIED** (agreement `0.60`, `3 miners, score=0.60, retried=True`)
[UNVERIFIED] Issue #1103 reports that the openminion agent list exits with an OperationalError: no such table: daemon_registry when run with a fresh configuration.
- Request IDs: `chatcmpl-1455f8b8-0086-49e5-8335-2a627e9a09fc, chatcmpl-0efa1baf-b2f1-4b93-857a-39e33f4b0282, chatcmpl-0b0dbd47-b977-4d93-9e5c-3089c2a876e4` | Approval: `deny`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-1455f8b8-0086-49e5-8335-2a627e9a09fc`): {
  "label": "memory_and_runtime",
  "issues": [1103],
  "summary": "Issue #1103 reports that the openminion agent list command exits with an OperationalError due to a missing 'daemon_registry' table in a fresh configuration, impacting the agent's ability to list available agents.",
  "priority": "P2",
  "next_action": "Update the agent list command to handle the absence of the 'daemon_registry' table in fresh configurations."
}
  - `local-standin-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_standin`, `chatcmpl-0efa1baf-b2f1-4b93-857a-39e33f4b0282`): {"label": "config_and_storage", "issues": [1103], "summary": "Issue #1103 reports that the openminion agent list exits with an OperationalError: no such table: daemon_registry when run with a fresh configuration.", "priority": "P1", "next_action": "migrate the database schema in the relevant initialization function"}
  - `local-standin-m3` (`mlx-community/Qwen3-8B-4bit`, `local_standin`, `chatcmpl-0b0dbd47-b977-4d93-9e5c-3089c2a876e4`): {"label": "config_and_storage", "issues": [1103], "summary": "OpenMinion issue #1103 reports that the agent list exits with code 1 on a fresh config due to an OperationalError caused by the missing 'daemon_registry' table.", "priority": "P1", "next_action": "Check the database initialization in the config_and_storage module to ensure the 'daemon_registry' table is created on first run."}

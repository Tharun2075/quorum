# Quorum Weekly Issue Digest: `openminion/openminion`

> **AI-generated issue digest; not professional, security, or legal advice. Verify critical claims against upstream source records.**

- **Session ID:** `quorum-537dd2348f`
- **Generated:** `2026-12-13T18:16:43.750122+00:00`
- **Counts:** `10` claims | `7` VERIFIED | `3` UNVERIFIED | `0` OVERRIDDEN | `0` FALLBACK | `0` TIMEOUT
- **Miner Roster (3 distinct models):** `local-standin-m1` -> `mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local-standin-m2` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-standin-m2-injected` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-standin-m3` -> `mlx-community/Qwen3-8B-4bit`, `local-standin-m3-injected` -> `mlx-community/Qwen3-8B-4bit`

## Subagent Cluster Synthesis (parent turn -> `Handoff` `delegate_cluster_summary` -> `cluster_worker` / `IssueClusterSummary`)

### `providers_and_llm` (issues `[1141, 1133]`, via `handoff`)
- **Headline:** LLM Tool Call Handling and Session Configuration Issues
- **Key Theme:** LLM Integration and Session Management
- **Recommended Action:** Investigate Gemma 4 text tool call handling to ensure proper integration and verify session configuration for Cortensor provider to prevent unconfigured config issues.

### `cli_and_doctor` (issues `[1121, 1103, 1098, 1097, 1089]`, via `handoff`)
- **Headline:** Various CLI and database-related issues in openminion
- **Key Theme:** CLI functionality and database schema inconsistencies
- **Recommended Action:** Investigate and address each issue individually, focusing on CLI improvements and database schema updates.

### `config_and_storage` (issues `[1125]`, via `handoff`)
- **Headline:** Storage: Uncontrolled growth of .bak/ directory due to frequent snapshots
- **Key Theme:** Storage management and disk space optimization
- **Recommended Action:** Implement a retention policy for snapshots and monitor disk usage to prevent unbounded growth of the .bak/ directory.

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
- **Key Theme:** Documentation inaccuracies and missing information
- **Recommended Action:** Review and update the documentation to correct the mentioned issues, including command syntax, required parameters, and missing dependencies.

## Maintainer Triage Matrix (Actionable Next Steps & Decisions)

| Cluster | Priority | Affected SDK Component | Issue Links | Concrete Next Action | Triage Disposition |
|---|---|---|---|---|---|
| `providers_and_llm` | **P1 (evidence score 5: #1141 says 'leak' +3, #1133 also says 'ignores' +1, repro in #1141 +1, voted P2 +0; voted P2 2/3)** | `openminion/modules/llm/providers/` | [#1141](https://github.com/openminion/openminion/issues/1141), [#1133](https://github.com/openminion/openminion/issues/1133) | (miner vote; names `_raw_tool_markup_re` from the issues) Update `_RAW_TOOL_MARKUP_RE` and `_RAW_XML_TOOL_WRAPPER_RE` to include patterns for Gemma 4's native call syntax. | TRIAGED (VERIFIED, score=0.79) — Ready for targeted fix PR. Split, held for review: #1141. |
| `cli_and_doctor` | **P1 (evidence score 7: #1098 says 'overwrites' +3, #1103 also says 'OperationalError' +1, repro in #1121 +1, 5 reports +1, voted P1 +1; voted P1 1/3, priority disputed: P1 1/3, P2 1/3 (local-standin-m1))** | `openminion/cli/ & services/health/probes.py` | [#1121](https://github.com/openminion/openminion/issues/1121), [#1103](https://github.com/openminion/openminion/issues/1103), [#1098](https://github.com/openminion/openminion/issues/1098), [#1097](https://github.com/openminion/openminion/issues/1097) | (miner vote; names `src/openminion/cli/commands/agent/control.py` from the issues) Update `src/openminion/cli/commands/agent/control.py` to ensure `AgentRegistryStore` runs migrations when the store is opened. | HOLD — miner decision split (score=0.65 < threshold=0.67; majority label=cli_and_doctor; dissenting=local-standin-m2 same label, cited [1097, 1103] vs [1089, 1097, 1098, 1103, 1121]) (`UNVERIFIED`; human review required). Split, held for review: #1103. |
| `config_and_storage` | **P3 (evidence score 1: repro in #1125 +1, voted P2 +0; voted P2 3/3)** | `openminion/base/config/ & storage/` | [#1125](https://github.com/openminion/openminion/issues/1125) | (miner vote; names `modules/storage/migrations/runner.py` from the issues) check whether the database is already at the target in modules/storage/migrations/runner.py | TRIAGED (VERIFIED, score=0.96) — Ready for targeted fix PR. |
| `tools_and_security` | **P1 (evidence score 6: #1137 says 'bypass' +3, #1105 also says 'security-relevant' +1, repro in #1137 +1, 6 reports +1, voted P2 +0; voted P2 2/3, priority disputed: P2 2/3, P1 1/3 (local-standin-m3))** | `openminion/modules/tool/ & policy/` | [#1137](https://github.com/openminion/openminion/issues/1137), [#1131](https://github.com/openminion/openminion/issues/1131), [#1124](https://github.com/openminion/openminion/issues/1124), [#1116](https://github.com/openminion/openminion/issues/1116) | (miner vote; names `min_scope` from the issues) validate min_scope against the documented scope set in src/openminion/tools/decorator.py::_decorate | TRIAGED (VERIFIED, score=0.97) — Ready for targeted fix PR. |
| `memory_and_runtime` | **P1 (evidence score 6: #1134 says 'leaks' +3, #1119 also says 'ValueError' +1, repro in #1147 +1, 11 reports +1, voted P2 +0; voted P2 2/3)** | `openminion/modules/memory/ & runtime/` | [#1147](https://github.com/openminion/openminion/issues/1147), [#1145](https://github.com/openminion/openminion/issues/1145), [#1143](https://github.com/openminion/openminion/issues/1143), [#1138](https://github.com/openminion/openminion/issues/1138) | (miner vote; names `__enter__` from the issues) Add `__enter__` and `__exit__` methods to `APIRuntime` in `src/openminion/api/runtime.py`. | TRIAGED (VERIFIED, score=0.70) — Ready for targeted fix PR. |
| `docs_and_dx` | **P3 (evidence score -1: 5 reports +1, docs cluster -2, voted P2 +0; voted P2 2/3, priority disputed: P2 2/3, P3 1/3 (local-standin-m1))** | `docs/` | [#1113](https://github.com/openminion/openminion/issues/1113), [#1111](https://github.com/openminion/openminion/issues/1111), [#1109](https://github.com/openminion/openminion/issues/1109), [#1107](https://github.com/openminion/openminion/issues/1107) | (miner vote; names `examples/skills/security-reviewer-readonly/skill.md` from the issues) Update the `examples/skills/security-reviewer-readonly/SKILL.md` to remove the `openminion ` prefix in the artifactctl command and add a test in `tests/tools/security/test_researcher_profile.py`. | TRIAGED (VERIFIED, score=0.96) — Ready for targeted fix PR. |

## Claims

### 1. `cluster-providers_and_llm` — **VERIFIED** (agreement `0.79`, `3 miners, score=0.79, retried=False`)
The OpenMinion SDK leaks Gemma 4 tool calls in subagent runs due to lack of detection and parsing for its native call syntax, and the Cortensor provider incorrectly reports a configured session when no session_id is set.
- Request IDs: `chatcmpl-b50fdd76-d7ea-4ede-a09a-9f1fa7733d36, chatcmpl-8471af3c-2e9e-4f38-a101-947669509c2b, chatcmpl-3a2dd222-dcc5-42c4-a06c-70476c18338d` | Approval: `not_needed`

### 2. `cluster-cli_and_doctor` — **UNVERIFIED** (agreement `0.65`, `3 miners, score=0.65, retried=True`)
[UNVERIFIED] CLI commands for storage verification, agent listing, and model information are experiencing issues with database operations and command behavior, impacting user experience and data integrity.
- Request IDs: `chatcmpl-083e7ce2-4c04-4758-bd00-8e55390c0b7f, chatcmpl-cb65bd4c-a5d8-4f29-a829-1f808a97d2a9, chatcmpl-eb0816e1-ecb9-4211-9caa-113460be0b5d` | Approval: `deny`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-083e7ce2-4c04-4758-bd00-8e55390c0b7f`): {
  "label": "cli_and_doctor",
  "issues": [1121, 1103, 1098, 1097, 1089],
  "summary": "CLI commands for storage verification, agent listing, and model information are experiencing issues with database operations and command behavior, impacting user experience and data integrity.",
  "priority": "P2",
  "next_action": "Update `src/openminion/cli/commands/agent/control.py` to ensure `AgentRegistryStore` runs migrations when the store is opened."
}
  - `local-standin-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_standin`, `chatcmpl-cb65bd4c-a5d8-4f29-a829-1f808a97d2a9`): {"label": "cli_and_doctor", "issues": [1103, 1097], "summary": "The CLI subsystem exhibits operational errors on fresh configurations (1103) and incorrectly reports database verification status as passed when checks fail (1097).", "priority": "P2", "next_action": "migrate_database(database_path)"}
  - `local-standin-m3` (`mlx-community/Qwen3-8B-4bit`, `local_standin`, `chatcmpl-eb0816e1-ecb9-4211-9caa-113460be0b5d`): {
  "label": "cli_and_doctor",
  "issues": [1121, 1103, 1098, 1097, 1089],
  "summary": "The 'cli_and_doctor' subsystem has issues with the CLI commands and database interactions, including a crash due to a missing database table and incorrect behavior in storage verification and migration.",
  "priority": "P1",
  "next_action": "Update the `AgentRegistryStore` initialization in `src/openminion/modules/storage/runtime/registry_store.py` to include the migration call."
}

### 3. `cluster-config_and_storage` — **VERIFIED** (agreement `0.96`, `3 miners, score=0.96, retried=False`)
The storage subsystem causes unbounded growth of `.bak/` directories because every Agent run snapshots policy.db and authored_tools/store.sqlite regardless of schema state (1125).
- Request IDs: `chatcmpl-43556113-e435-41da-9090-55c199bded9e, chatcmpl-5d2ddff1-b98b-4d90-921a-43f404f5d1bd, chatcmpl-21fa01d5-3ca3-4ef2-bd0a-a3faf248c8e0` | Approval: `not_needed`

### 4. `cluster-tools_and_security` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
The tools subsystem has issues related to execution path loss (1137), instance method binding failure (1131), incorrect scope validation leading to risk escalation (1124, 1105), and JSON coercion failures for optional arguments (1116).
- Request IDs: `chatcmpl-bf0e3997-0508-4612-b252-15df287f9d6c, chatcmpl-6e9ab541-4049-434e-9729-4589f82c2913, chatcmpl-4254d87a-3513-446f-ba1a-6f3556a82f5f` | Approval: `not_needed`

### 5. `cluster-memory_and_runtime` — **VERIFIED** (agreement `0.70`, `3 miners, score=0.70, retried=False`)
Issues #1147, #1138, and #1134 in the OpenMinion SDK pertain to memory and runtime functionality, with #1147 involving a validation issue in `_normalize_finalization_status_response()`, #1138 addressing bundle import/export conflicts, and #1134 highlighting a lack of context manager support for `APIRuntime`.
- Request IDs: `chatcmpl-4fc6126c-f9ac-414c-a71d-d7ff7d1dfd10, chatcmpl-247d2bcc-5f8e-47f7-b0ab-ab10dbd15ec5, chatcmpl-ccf6a404-1d8a-4bce-942f-6bd6f4fd9574` | Approval: `not_needed`

### 6. `cluster-docs_and_dx` — **VERIFIED** (agreement `0.96`, `3 miners, score=0.96, retried=False`)
Documentation issues in the docs_and_dx subsystem affect the security-reviewer-readonly skill, opsctl command-plan example, debug module, lint command, and undocumented metadata in AgentRunResult.
- Request IDs: `chatcmpl-1e974fca-51e2-4ac6-bd07-e4a0f3a31c04, chatcmpl-9b75b2e8-1e8f-4f41-96fb-6624facc898d, chatcmpl-41a46cf2-5829-4d00-818f-cd579996330b` | Approval: `not_needed`

### 7. `issue-1141` — **UNVERIFIED** (agreement `0.20`, `3 miners, score=0.20, retried=True`)
[UNVERIFIED] Issue #1141 reports that subagent runs on Gemma 4 return raw tool-call markup instead of the answer, leading to data leakage in 3 out of 3 runs.
- Request IDs: `chatcmpl-5aee6a11-e51b-404e-ac32-73e1064ba7d0, chatcmpl-ea3d3b20-9ce2-44fa-83ec-287c618c0d23-split, chatcmpl-7d63c02c-532e-4d13-9d06-aa099ba45586-split` | Approval: `deny`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-5aee6a11-e51b-404e-ac32-73e1064ba7d0`): {
  "label": "tools_and_security",
  "issues": [1141],
  "summary": "Issue #1141 reports that subagent runs on Gemma 4 return raw tool-call markup instead of the answer, leading to data leakage in 3 out of 3 runs.",
  "priority": "P2",
  "next_action": "Update the subagent function to properly parse and respond to tool calls."
}
  - `local-standin-m2-injected` (`mlx-community/gemma-4-e4b-it-8bit`, `injected_fault`, `chatcmpl-ea3d3b20-9ce2-44fa-83ec-287c618c0d23-split`): {"label": "docs_and_dx", "issues": [1141], "summary": "Issue #1141 is an unrelated Windows UTF-8 BOM JSON decoder crash in legacy provider migration parsing."}
  - `local-standin-m3-injected` (`mlx-community/Qwen3-8B-4bit`, `injected_fault`, `chatcmpl-7d63c02c-532e-4d13-9d06-aa099ba45586-split`): {"label": "ci_and_release", "issues": [1141], "summary": "Issue #1141 solely concerns workspace trust defaults and read-only path confinement during bare CLI startup outside a git worktree."}

### 8. `issue-1133` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
Issue #1133 reports that the Cortensor provider uses a default session_id=1, causing the doctor session probe to pass even when the config is unconfigured.
- Request IDs: `chatcmpl-ac9d3e85-3aaf-4053-a160-e3b8b2fd8ce5, chatcmpl-222b4b9b-d85f-4cd5-8879-1d3d3b85af03, chatcmpl-77bf2c67-7652-44b5-ba1c-3566e041bdf2` | Approval: `not_needed`

### 9. `issue-1121` — **VERIFIED** (agreement `0.99`, `3 miners, score=0.99, retried=False`)
Issue #1121 proposes adding a `openminion import claude-code --dry-run` planner to read a user's accumulated changes in Claude Code without performing any actual import, providing a migration plan.
- Request IDs: `chatcmpl-123abf4c-4e0e-40da-90bf-d903c85f837e, chatcmpl-98b2785c-ae46-41bc-8be9-3d773c4f7064, chatcmpl-6367055f-70f1-4404-8d22-728ee416c3aa` | Approval: `not_needed`

### 10. `issue-1103` — **UNVERIFIED** (agreement `0.60`, `3 miners, score=0.60, retried=True`)
[UNVERIFIED] Issue #1103 reports that the openminion agent list exits with status 1 on a fresh configuration due to an OperationalError: no such table: daemon_registry.
- Request IDs: `chatcmpl-56347ce6-c57a-45bc-99fc-6c2071bed92c, chatcmpl-cd19558e-97cf-4f76-877a-1170a0176447, chatcmpl-61fcab39-ab48-434e-a5d3-48f85cb04f15` | Approval: `deny`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-56347ce6-c57a-45bc-99fc-6c2071bed92c`): {
  "label": "memory_and_runtime",
  "issues": [1103],
  "summary": "Issue #1103 reports that the openminion agent list command exits with an OperationalError due to a missing 'daemon_registry' table in a fresh configuration, impacting the agent's ability to list available agents.",
  "priority": "P2",
  "next_action": "Update the agent list command to handle the absence of the 'daemon_registry' table in fresh configurations."
}
  - `local-standin-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_standin`, `chatcmpl-cd19558e-97cf-4f76-877a-1170a0176447`): {"label": "config_and_storage", "issues": [1103], "summary": "Issue #1103 reports that the openminion agent list exits with status 1 on a fresh configuration due to an OperationalError: no such table: daemon_registry.", "priority": "P1", "next_action": "fix the database initialization in openminion"}
  - `local-standin-m3` (`mlx-community/Qwen3-8B-4bit`, `local_standin`, `chatcmpl-61fcab39-ab48-434e-a5d3-48f85cb04f15`): {"label": "config_and_storage", "issues": [1103], "summary": "OpenMinion issue #1103 reports that the agent list exits with code 1 on a fresh config due to an OperationalError caused by the missing 'daemon_registry' table.", "priority": "P1", "next_action": "Check the database initialization process in the config_and_storage module to ensure the 'daemon_registry' table is created on startup."}

# Quorum Weekly Issue Digest: `openminion/openminion`

> **AI-generated issue digest; not professional, security, or legal advice. Verify critical claims against upstream source records.**

- **Session ID:** `quorum-529a0a49fb`
- **Generated:** `2026-12-13T16:34:03.109156+00:00`
- **Counts:** `10` claims | `6` VERIFIED | `0` UNVERIFIED | `4` OVERRIDDEN | `0` FALLBACK | `0` TIMEOUT
- **Miner Roster (3 distinct models):** `local-standin-m1` -> `mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local-standin-m2` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-standin-m2-injected` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-standin-m3` -> `mlx-community/Qwen3-8B-4bit`, `local-standin-m3-injected` -> `mlx-community/Qwen3-8B-4bit`
- **Recalled from OpenMinion MemoryBundle:** Prior session `quorum-92b71d1e8f` checked 10 claims (bundle items=1).
- **Changed since last run (`quorum-92b71d1e8f`):** `cluster-cli_and_doctor` UNVERIFIED -> OVERRIDDEN; `cluster-tools_and_security` UNVERIFIED -> VERIFIED; `cluster-memory_and_runtime` UNVERIFIED -> VERIFIED; `cluster-docs_and_dx` UNVERIFIED -> OVERRIDDEN; `issue-1141` UNVERIFIED -> OVERRIDDEN; `issue-1103` UNVERIFIED -> OVERRIDDEN.

## Subagent Cluster Synthesis (parent turn -> `Handoff` `delegate_cluster_summary` -> `cluster_worker` / `IssueClusterSummary`)

### `providers_and_llm` (issues `[1141, 1133]`, via `handoff`)
- **Headline:** LLM Tool Call Handling and Session Configuration Issues
- **Key Theme:** LLM Integration and Session Management
- **Recommended Action:** Investigate Gemma 4 text tool call handling to ensure proper integration and configure Cortensor provider session settings to avoid unconfigured config issues.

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
- **Recommended Action:** Investigate and address the reported issues, including failure path handling, instance method binding, scope validation, type coercion, and typo handling in tool configurations.

### `memory_and_runtime` (issues `[1147, 1145, 1143, 1138, 1134, 1132]`, via `handoff`)
- **Headline:** Memory and runtime issues related to finalization status, model metadata, bundle import/export, and APIRuntime support
- **Key Theme:** Memory management, runtime behavior, and API consistency
- **Recommended Action:** Investigate and address each issue individually, focusing on finalization status handling, model metadata reporting, bundle import/export conflicts, and APIRuntime compatibility.

### `docs_and_dx` (issues `[1113, 1111, 1109, 1107, 1095]`, via `handoff`)
- **Headline:** Documentation and DX issues in openminion and related tools
- **Key Theme:** Documentation inaccuracies and missing information
- **Recommended Action:** Review and update the documentation to correct the mentioned issues, including command syntax, required parameters, and missing metadata explanations.

## Maintainer Triage Matrix (Actionable Next Steps & Decisions)

| Cluster | Priority | Affected SDK Component | Issue Links | Concrete Next Action | Triage Disposition |
|---|---|---|---|---|---|
| `providers_and_llm` | **P1 (evidence score 5: #1141 says 'leak' +3, #1133 also says 'ignores' +1, repro in #1141 +1, voted P2 +0; voted P2 2/3)** | `openminion/modules/llm/providers/` | [#1141](https://github.com/openminion/openminion/issues/1141), [#1133](https://github.com/openminion/openminion/issues/1133) | (miner vote; names `_raw_tool_markup_re` from the issues) Update `_RAW_TOOL_MARKUP_RE` and `_RAW_XML_TOOL_WRAPPER_RE` to include patterns for Gemma 4's native call syntax. | TRIAGED (VERIFIED, score=0.79) — Ready for targeted fix PR. Split, held for review: #1141. |
| `cli_and_doctor` | **P1 (evidence score 6: #1098 says 'overwrites' +3, #1103 also says 'OperationalError' +1, repro in #1121 +1, 5 reports +1, voted P2 +0; voted P2 2/3)** | `openminion/cli/ & services/health/probes.py` | [#1121](https://github.com/openminion/openminion/issues/1121), [#1103](https://github.com/openminion/openminion/issues/1103), [#1098](https://github.com/openminion/openminion/issues/1098), [#1097](https://github.com/openminion/openminion/issues/1097) | (miner vote; names `src/openminion/cli/commands/agent/control.py` from the issues) Update `src/openminion/cli/commands/agent/control.py` to ensure `AgentRegistryStore` runs migrations when the store is opened. | OVERRIDE/HOLD — miners split (score=0.36 < 0.67); an operator allowed it once (`OVERRIDDEN`), not consensus-verified; human-owned. Split, held for review: #1103. |
| `config_and_storage` | **P3 (evidence score 1: repro in #1125 +1, voted P2 +0; voted P2 3/3)** | `openminion/base/config/ & storage/` | [#1125](https://github.com/openminion/openminion/issues/1125) | (miner vote; names `modules/storage/migrations/runner.py` from the issues) check whether the database is already at the target in modules/storage/migrations/runner.py | TRIAGED (VERIFIED, score=0.96) — Ready for targeted fix PR. |
| `tools_and_security` | **P1 (evidence score 6: #1137 says 'bypass' +3, #1105 also says 'security-relevant' +1, repro in #1137 +1, 6 reports +1, voted P2 +0; voted P2 2/3)** | `openminion/modules/tool/ & policy/` | [#1137](https://github.com/openminion/openminion/issues/1137), [#1131](https://github.com/openminion/openminion/issues/1131), [#1124](https://github.com/openminion/openminion/issues/1124), [#1116](https://github.com/openminion/openminion/issues/1116) | (miner vote; names `min_scope` from the issues) validate min_scope against the documented scope set in src/openminion/tools/decorator.py::_decorate | TRIAGED (VERIFIED, score=0.67) — Ready for targeted fix PR. |
| `memory_and_runtime` | **P1 (evidence score 6: #1134 says 'leaks' +3, #1119 also says 'ValueError' +1, repro in #1147 +1, 11 reports +1, voted P2 +0; voted P2 3/3)** | `openminion/modules/memory/ & runtime/` | [#1147](https://github.com/openminion/openminion/issues/1147), [#1145](https://github.com/openminion/openminion/issues/1145), [#1143](https://github.com/openminion/openminion/issues/1143), [#1138](https://github.com/openminion/openminion/issues/1138) | (miner vote; names `__enter__` from the issues) Add `__enter__` and `__exit__` methods to `APIRuntime` in `src/openminion/api/runtime.py`. | TRIAGED (VERIFIED, score=0.70) — Ready for targeted fix PR. |
| `docs_and_dx` | **P3 (evidence score -2: 5 reports +1, docs cluster -2, voted P3 -1; voted P3 2/3)** | `docs/` | [#1113](https://github.com/openminion/openminion/issues/1113), [#1111](https://github.com/openminion/openminion/issues/1111), [#1109](https://github.com/openminion/openminion/issues/1109), [#1107](https://github.com/openminion/openminion/issues/1107) | (miner vote; names `examples/skills/security-reviewer-readonly/skill.md` from the issues) drop the `openminion ` prefix in examples/skills/security-reviewer-readonly/SKILL.md | OVERRIDE/HOLD — miners split (score=0.66 < 0.67); an operator allowed it once (`OVERRIDDEN`), not consensus-verified; human-owned. |

## Claims

### 1. `cluster-providers_and_llm` — **VERIFIED** (agreement `0.79`, `3 miners, score=0.79, retried=False`)
The OpenMinion SDK leaks Gemma 4 tool calls in subagent runs due to lack of detection and parsing for its native call syntax, and the Cortensor provider incorrectly reports a configured session when no session_id is set.
- Request IDs: `chatcmpl-fb077a64-19b5-4d71-a623-a423a91feab4, chatcmpl-2b420281-d464-4382-aaea-837a9149aaf6, chatcmpl-67b0fefb-76a5-4bf8-808f-13c5a395a2ae` | Approval: `not_needed`

### 2. `cluster-cli_and_doctor` — **OVERRIDDEN** (agreement `0.36`, `3 miners, score=0.36, retried=True`)
[OVERRIDDEN] CLI commands for storage verification, agent listing, and model information are experiencing issues with database operations and command behavior, impacting user experience and data integrity. (operator allow_once at score 0.36 < 0.67; not consensus)
- Request IDs: `chatcmpl-d40ef5b2-75eb-4921-800c-f06b090661d6, chatcmpl-8c51a2b2-cbbd-4eab-8c38-9729ad3ab55f, chatcmpl-2da7af50-0a99-410c-82f4-16e23cf3b854` | Approval: `allow_once`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-d40ef5b2-75eb-4921-800c-f06b090661d6`): {
  "label": "cli_and_doctor",
  "issues": [1121, 1103, 1098, 1097, 1089],
  "summary": "CLI commands for storage verification, agent listing, and model information are experiencing issues with database operations and command behavior, impacting user experience and data integrity.",
  "priority": "P2",
  "next_action": "Update `src/openminion/cli/commands/agent/control.py` to ensure `AgentRegistryStore` runs migrations when the store is opened."
}
  - `local-standin-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_standin`, `chatcmpl-8c51a2b2-cbbd-4eab-8c38-9729ad3ab55f`): {"label": "cli_and_doctor", "issues": [1103, 1097], "summary": "The CLI subsystem exhibits operational errors on fresh configurations and incorrectly reports storage verification status for issues 1103 and 1097.", "priority": "P2", "next_action": "Run migrate_database(\"$D/state/openminion.db\")"}
  - `local-standin-m3` (`mlx-community/Qwen3-8B-4bit`, `local_standin`, `chatcmpl-2da7af50-0a99-410c-82f4-16e23cf3b854`): {"label": "cli_and_doctor", "issues": [1121, 1103, 1098, 1097, 1089], "summary": "The 'cli_and_doctor' subsystem has issues with the CLI commands and database interactions, including a crash on fresh config and incorrect verification reports.", "priority": "P1", "next_action": "Update the database migration logic in src/openminion/modules/storage/runtime/registry_store.py to ensure migrations are run when the store is opened."}

### 3. `cluster-config_and_storage` — **VERIFIED** (agreement `0.96`, `3 miners, score=0.96, retried=False`)
The storage subsystem causes unbounded growth of `.bak/` directories because snapshots are taken on every Agent run even when the schema is at head, as detailed in issue 1125.
- Request IDs: `chatcmpl-f87bcd09-5a18-4c33-bffb-96162d06c337, chatcmpl-807a4430-cd55-42ee-a2fd-da67a185adf5, chatcmpl-24783e6c-1ddc-402d-a4f7-6d93a4880445` | Approval: `not_needed`

### 4. `cluster-tools_and_security` — **VERIFIED** (agreement `0.67`, `3 miners, score=0.67, retried=False`)
The tools subsystem has issues related to execution path loss (1137), incorrect instance method binding (1131), silent scope escalation from invalid strings (1124, 1105), and JSON coercion failures for optional arguments (1116).
- Request IDs: `chatcmpl-df7f1204-fe02-424a-b0e6-6480ab10654b, chatcmpl-bdfe8975-f3bf-4fd2-9587-cb7678d360a0, chatcmpl-d719bccc-116c-4948-8039-770eee883bd9` | Approval: `not_needed`

### 5. `cluster-memory_and_runtime` — **VERIFIED** (agreement `0.70`, `3 miners, score=0.70, retried=False`)
Issues #1147, #1138, and #1134 in the OpenMinion SDK pertain to memory and runtime functionality, with #1147 involving a validation issue in `_normalize_finalization_status_response()`, #1138 addressing bundle import/export conflicts, and #1134 highlighting a lack of context manager support for `APIRuntime`.
- Request IDs: `chatcmpl-2fa696db-092d-43d2-b9af-5b263971d918, chatcmpl-cad1e6c7-d970-4afb-a4ec-b5e37e1024ca, chatcmpl-cd1d68ed-fbe2-441c-ac8f-0793834f9afe` | Approval: `not_needed`

### 6. `cluster-docs_and_dx` — **OVERRIDDEN** (agreement `0.66`, `3 miners, score=0.66, retried=True`)
[OVERRIDDEN] The docs_and_dx cluster contains issues related to incorrect command syntax in documentation (1113, 1111, 1109), missing prerequisites for linting (1107), and undocumented metadata fields in the SDK API (1095). (operator allow_once at score 0.66 < 0.67; not consensus)
- Request IDs: `chatcmpl-46f54771-d48f-4a9f-81c8-3216369aee9e, chatcmpl-b372ce52-4807-4b22-9a7e-95b521313d1e, chatcmpl-a2d8db18-061d-4da3-b594-6e2ce026f8a6` | Approval: `allow_once`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-46f54771-d48f-4a9f-81c8-3216369aee9e`): {
  "label": "docs_and_dx",
  "issues": [1113, 1111, 1109, 1107, 1095],
  "summary": "The OpenMinion SDK documentation and CLI examples contain errors and omissions that need correction, including missing documentation for `openminion artifactctl view`, `opsctl command-plan`, `openminion debug module`, and `make lint` requirements, as well as the absence of documented metadata in the `AgentRunResult` class.",
  "priority": "P3",
  "next_action": "Submit a pull request to correct the documentation and add the missing metadata fields to the `AgentRunResult` class."
}
  - `local-standin-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_standin`, `chatcmpl-b372ce52-4807-4b22-9a7e-95b521313d1e`): {"label": "docs_and_dx", "issues": [1113, 1111, 1109, 1107, 1095], "summary": "The docs_and_dx cluster contains issues related to incorrect command syntax in documentation (1113, 1111, 1109), missing prerequisites for linting (1107), and undocumented metadata fields in the SDK API (1095).", "priority": "P3", "next_action": "drop the `openminion ` prefix in examples/skills/security-reviewer-readonly/SKILL.md"}
  - `local-standin-m3` (`mlx-community/Qwen3-8B-4bit`, `local_standin`, `chatcmpl-a2d8db18-061d-4da3-b594-6e2ce026f8a6`): {"label": "docs_and_dx", "issues": [1113, 1111, 1109, 1107, 1095], "summary": "Documentation issues in the docs_and_dx subsystem affect the security-reviewer-readonly skill, opsctl command-plan example, debug module documentation, lint command prerequisites, and undocumented metadata in the AgentRunResult.", "priority": "P2", "next_action": "Update the `examples/skills/security-reviewer-readonly/SKILL.md` to remove the `openminion ` prefix in the artifactctl command and add a test in `tests/tools/security/test_researcher_profile.py`."}

### 7. `issue-1141` — **OVERRIDDEN** (agreement `0.20`, `3 miners, score=0.20, retried=True`)
[OVERRIDDEN] Issue #1141 reports that subagent runs on Gemma 4 return raw tool-call markup instead of the answer, leading to data leakage in 3 out of 3 runs. (operator allow_once at score 0.20 < 0.67; not consensus)
- Request IDs: `chatcmpl-45272b11-d02e-47d3-8300-17e45c60589a, chatcmpl-bbe82399-fd52-42f7-ba41-ab204fc72b3c-split, chatcmpl-ea658ee0-a047-457a-834d-9052ba55b463-split` | Approval: `allow_once`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-45272b11-d02e-47d3-8300-17e45c60589a`): {
  "label": "tools_and_security",
  "issues": [1141],
  "summary": "Issue #1141 reports that subagent runs on Gemma 4 return raw tool-call markup instead of the answer, leading to data leakage in 3 out of 3 runs.",
  "priority": "P2",
  "next_action": "Update the subagent function to properly parse and respond to tool calls."
}
  - `local-standin-m2-injected` (`mlx-community/gemma-4-e4b-it-8bit`, `injected_fault`, `chatcmpl-bbe82399-fd52-42f7-ba41-ab204fc72b3c-split`): {"label": "docs_and_dx", "issues": [1141], "summary": "Issue #1141 is an unrelated Windows UTF-8 BOM JSON decoder crash in legacy provider migration parsing."}
  - `local-standin-m3-injected` (`mlx-community/Qwen3-8B-4bit`, `injected_fault`, `chatcmpl-ea658ee0-a047-457a-834d-9052ba55b463-split`): {"label": "ci_and_release", "issues": [1141], "summary": "Issue #1141 solely concerns workspace trust defaults and read-only path confinement during bare CLI startup outside a git worktree."}

### 8. `issue-1133` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
Issue #1133 reports that the Cortensor provider uses a default session_id=1, causing the doctor session probe to pass even when the config is unconfigured.
- Request IDs: `chatcmpl-4c05dc24-6cd3-429e-a12c-5013303eb1bf, chatcmpl-681980b7-c777-41f2-8658-f1e80511f865, chatcmpl-4e899a28-75b1-4e42-852c-198d04bfc523` | Approval: `not_needed`

### 9. `issue-1121` — **VERIFIED** (agreement `0.68`, `3 miners, score=0.68, retried=False`)
Issue #1121 reports the need to add a read-only `openminion import claude-code --dry-run` planner to report the migration plan without writing data.
- Request IDs: `chatcmpl-8b0d1fdb-c772-4886-8108-25752d56c2f6, chatcmpl-f1d262ae-5f4d-430e-a548-14cdceca5769, chatcmpl-de827c12-b087-4b79-9be4-a4d2ba1a12fe` | Approval: `not_needed`

### 10. `issue-1103` — **OVERRIDDEN** (agreement `0.60`, `3 miners, score=0.60, retried=True`)
[OVERRIDDEN] Issue #1103 reports that the openminion agent list exits with an OperationalError: no such table: daemon_registry when run with a fresh configuration. (operator allow_once at score 0.60 < 0.67; not consensus)
- Request IDs: `chatcmpl-ea00d307-d263-48e6-a90f-b138d7db97e8, chatcmpl-292279d3-e7cb-44f2-9ac3-c27765f19a22, chatcmpl-2db57504-8807-4433-89df-461683b1dc9e` | Approval: `allow_once`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-ea00d307-d263-48e6-a90f-b138d7db97e8`): {
  "label": "memory_and_runtime",
  "issues": [1103],
  "summary": "Issue #1103 reports that the openminion agent list command exits with an OperationalError due to a missing 'daemon_registry' table in a fresh configuration, impacting the agent's ability to list available agents.",
  "priority": "P2",
  "next_action": "Update the agent list command to handle the absence of the 'daemon_registry' table in fresh configurations."
}
  - `local-standin-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_standin`, `chatcmpl-292279d3-e7cb-44f2-9ac3-c27765f19a22`): {"label": "config_and_storage", "issues": [1103], "summary": "Issue #1103 reports that the openminion agent list exits with an OperationalError: no such table: daemon_registry when run with a fresh configuration.", "priority": "P1", "next_action": "fix the database initialization in openminion"}
  - `local-standin-m3` (`mlx-community/Qwen3-8B-4bit`, `local_standin`, `chatcmpl-2db57504-8807-4433-89df-461683b1dc9e`): {"label": "config_and_storage", "issues": [1103], "summary": "OpenMinion issue #1103 reports that the agent list exits with code 1 on a fresh config due to an OperationalError caused by the missing 'daemon_registry' table.", "priority": "P1", "next_action": "Check the database initialization process in the config_and_storage module to ensure the 'daemon_registry' table is created upon first run."}

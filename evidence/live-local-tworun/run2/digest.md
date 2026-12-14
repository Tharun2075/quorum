# Quorum Weekly Issue Digest: `openminion/openminion`

> **AI-generated issue digest; not professional, security, or legal advice. Verify critical claims against upstream source records.**

- **Session ID:** `quorum-7dc9f2ce8f`
- **Generated:** `2026-12-14T19:55:31.995307+00:00`
- **Counts:** `10` claims | `9` VERIFIED | `0` UNVERIFIED | `1` OVERRIDDEN | `0` FALLBACK | `0` TIMEOUT
- **Miner Roster (3 distinct models):** `local-standin-m1` -> `mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local-standin-m2` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-standin-m2-injected` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-standin-m3` -> `mlx-community/Qwen3-8B-4bit`, `local-standin-m3-injected` -> `mlx-community/Qwen3-8B-4bit`
- **Recalled from OpenMinion MemoryBundle:** Prior session `quorum-0b4f3e2a4f` checked 10 claims (bundle items=1).
- **Changed since last run (`quorum-0b4f3e2a4f`):** `cluster-memory_and_runtime-2` UNVERIFIED -> OVERRIDDEN.

## Subagent Cluster Synthesis (parent turn -> `Handoff` `delegate_cluster_summary` -> `cluster_worker` / `IssueClusterSummary`)

### `providers_and_llm` (issues `[1171, 1170, 1157, 1148, 1141, 1133]`, via `handoff`)
- **Headline:** Various issues related to providers and LLM interactions
- **Key Theme:** Provider and LLM integration issues
- **Recommended Action:** Review and address each issue individually, focusing on tool validation, JSON output handling, connection management, timeout configurations, and session ID handling.

### `cli_and_doctor` (issues `[1121]`, via `handoff`)
- **Headline:** cli: add an openminion import claude-code dry-run planner
- **Key Theme:** Command-line interface enhancement for dry-run planning
- **Recommended Action:** Implement a new CLI command to facilitate a dry-run planner for importing Claude code using OpenMinion.

### `config_and_storage` (issues `[1168, 1125]`, via `handoff`)
- **Headline:** Agent fails with JSON objects and storage issues due to excessive snapshots
- **Key Theme:** Configuration and storage management
- **Recommended Action:** Investigate the Agent's handling of JSON objects and implement a more efficient snapshot management system to prevent unbounded growth of .bak/ directories.

### `docs_and_dx` (issues `[1159]`, via `handoff`)
- **Headline:** skill.ingest prints an admit command that admission rejects for skills without verification
- **Key Theme:** Skill ingestion and admission process
- **Recommended Action:** Verify the skill ingestion process to ensure proper admission checks are in place before printing admit commands.

## Maintainer Triage Matrix (Actionable Next Steps & Decisions)

| Cluster | Priority | Affected SDK Component | Issue Links | Concrete Next Action | Triage Disposition |
|---|---|---|---|---|---|
| `providers_and_llm` | **P1 (evidence score 6: #1157 says 'crashes' +3, #1141 also says 'leak' +1, repro in #1171 +1, 6 reports +1, voted P2 +0; voted P2 2/3)** | `openminion/modules/llm/providers/` | [#1171](https://github.com/openminion/openminion/issues/1171), [#1170](https://github.com/openminion/openminion/issues/1170), [#1157](https://github.com/openminion/openminion/issues/1157), [#1148](https://github.com/openminion/openminion/issues/1148) | (miner vote; names `_minimum_api_turn_timeout_for_provider` from the issues) Update `_minimum_api_turn_timeout_for_provider` to handle non-Cortensor providers' `timeout_seconds`. | TRIAGED (VERIFIED, score=0.75) — Ready for targeted fix PR. |
| `cli_and_doctor` | **P3 (evidence score 0: repro in #1121 +1, voted P3 -1; voted P3 2/3, priority disputed: P3 2/3, P2 1/3 (local-standin-m3))** | `openminion/cli/ & services/health/probes.py` | [#1121](https://github.com/openminion/openminion/issues/1121) | (miner vote; names `openminion import claude-code --dry-run` from the issues) Implement the `openminion import claude-code --dry-run` planner in `cli/commands/import_agent.py` as a read-only dry-run command. | TRIAGED (VERIFIED, score=0.98) — Ready for targeted fix PR. |
| `config_and_storage` | **P3 (evidence score 1: repro in #1168 +1, voted P2 +0; voted P2 3/3)** | `openminion/base/config/ & storage/` | [#1168](https://github.com/openminion/openminion/issues/1168), [#1125](https://github.com/openminion/openminion/issues/1125) | (miner vote; names `modules/storage/migrations/runner.py` from the issues) check whether the database is already at the target in modules/storage/migrations/runner.py | TRIAGED (VERIFIED, score=0.97) — Ready for targeted fix PR. |
| `tools_and_security` | **P1 (evidence score 5: #1137 says 'bypass' +3, #1150 also says 'ValueError' +1, repro in #1150 +1, voted P2 +0; voted P2 2/3, priority disputed: P2 2/3, P1 1/3 (local-standin-m3))** | `openminion/modules/tool/ & policy/` | [#1150](https://github.com/openminion/openminion/issues/1150), [#1137](https://github.com/openminion/openminion/issues/1137), [#1131](https://github.com/openminion/openminion/issues/1131), [#1124](https://github.com/openminion/openminion/issues/1124) | (miner vote; names `src/openminion/modules/tool/runtime/registry_toolspec.py` from the issues) Remove the catch-all retry inside the owning function in src/openminion/modules/tool/runtime/registry_toolspec.py | TRIAGED (VERIFIED, score=0.96) — Ready for targeted fix PR. |
| `memory_and_runtime` | **P1 (evidence score 6: #1134 says 'leaks' +3, #1163 also says 'ValueError' +1, repro in #1166 +1, 16 reports +1, voted P2 +0; voted P2 2/3, priority disputed: P2 2/3, P1 1/3 (local-standin-m3))** | `openminion/modules/memory/ & runtime/` | [#1166](https://github.com/openminion/openminion/issues/1166), [#1165](https://github.com/openminion/openminion/issues/1165), [#1164](https://github.com/openminion/openminion/issues/1164), [#1163](https://github.com/openminion/openminion/issues/1163) | (miner vote; names `runtime.memory.write_record(record` from the issues) Update the `openminion` package to expose a supported writer for durable memory records, such as `runtime.memory.write_record(record)` and `runtime.memory.list(...)`, and document them. | TRIAGED (VERIFIED, score=0.96) — Ready for targeted fix PR. Split, held for review: #1151. |
| `docs_and_dx` | **P3 (evidence score -1: repro in #1159 +1, docs cluster -2, voted P2 +0; voted P2 3/3)** | `docs/` | [#1159](https://github.com/openminion/openminion/issues/1159) | (retry by mlx-community/Qwen2.5-VL-7B-Instruct-8bit; names `tools/skill/url_ingest.py` from the issues) update _admission_lint_errors in tools/skill/url_ingest.py to waive `status.requires_verification` for skills without verification sections. | TRIAGED (VERIFIED, score=0.98) — Ready for targeted fix PR. |

## Claims

### 1. `cluster-providers_and_llm` — **VERIFIED** (agreement `0.75`, `3 miners, score=0.75, retried=False`)
Issues include JSON parsing errors, unexpected tool execution failures, connection reuse crashes, and incorrect timeout handling for non-Cortensor providers, affecting the OpenMinion SDK's providers and LLM subsystems.
- Request IDs: `chatcmpl-27db07d5-d0ee-4fd7-a7e6-b653b4a1a211, chatcmpl-97fd192d-a3fc-4341-89b7-7df5d5f78528, chatcmpl-d3d6d383-b4ea-479e-8e15-57af1a974eb7` | Approval: `not_needed`

### 2. `cluster-providers_and_llm-2` — **VERIFIED** (agreement `1.00`, `3 miners, score=1.00, retried=False`)
The Cortensor provider incorrectly reports a session as configured when no session ID is set due to a default value of 1 in the configuration, as detailed in issue 1133.
- Request IDs: `chatcmpl-89d3d2a8-721c-4395-98c9-4ce8bfcb2f82, chatcmpl-5fa93d0b-f4ac-4dac-8252-acd2ba0e327e, chatcmpl-86ecf718-5fb8-45c2-b9e9-b149da161251` | Approval: `not_needed`

### 3. `cluster-cli_and_doctor` — **VERIFIED** (agreement `0.98`, `3 miners, score=0.98, retried=False`)
The cli_and_doctor subsystem has an issue with the openminion import claude-code dry-run planner (issue #1121).
- Request IDs: `chatcmpl-bcaad5da-425e-40ff-abf0-3e977b95687b, chatcmpl-5f030bdf-fb32-4ad9-beac-62db006f4237, chatcmpl-2d2c3851-37bf-40d2-84cc-9779b4c24f4d` | Approval: `not_needed`

### 4. `cluster-config_and_storage` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
The config_and_storage subsystem exhibits issues where Agent output coercion fails on complex prose structures (1168) and database backups grow unboundedly on every Agent run (1125).
- Request IDs: `chatcmpl-a9e11029-65c3-4417-98ce-67fced8c552c, chatcmpl-14ec7934-bde0-4034-9699-21668b156497, chatcmpl-615be0ff-adf2-43a8-b766-2c1f5ecf08a2` | Approval: `not_needed`

### 5. `cluster-tools_and_security` — **VERIFIED** (agreement `0.96`, `3 miners, score=0.96, retried=False`)
The tools subsystem has issues including double execution of tool handlers (1150), loss of failure paths in tool execution (1137), failure to bind self for instance methods decorated with @tool (1131), and silent acceptance of unvalidated min_scope strings (1124).
- Request IDs: `chatcmpl-a075bfa1-3840-4a82-8953-c7de98e1023a, chatcmpl-fd65a26a-3544-4de4-b5b6-60fbb2af7beb, chatcmpl-2fb482cd-e784-40d3-9030-f1c4777b3d53` | Approval: `not_needed`

### 6. `cluster-memory_and_runtime` — **VERIFIED** (agreement `0.96`, `3 miners, score=0.96, retried=False`)
The OpenMinion SDK lacks a documented Python interface for durable memory records, and there are issues with memory blocks and tool execution recording.
- Request IDs: `chatcmpl-c1d70b7e-ad98-43fa-8aef-58740a5863bf, chatcmpl-cb025571-b3ed-418b-877e-8f8e7b057bf9, chatcmpl-b1115f39-ff77-49bd-aa7c-8b1561e06d51` | Approval: `not_needed`

### 7. `cluster-memory_and_runtime-2` — **OVERRIDDEN** (agreement `0.20`, `3 miners, score=0.20, retried=True`)
[OVERRIDDEN] The `subagent` function in `handoff.py` incorrectly freezes the absolute deadline into a relative timeout at construction, causing subsequent runs to ignore the deadline. (operator allow_once at score 0.20 < 0.67; not consensus)
- Request IDs: `chatcmpl-8b4cd974-3e20-4ef4-9b47-c972d799b0e9, chatcmpl-9d7caa64-2ae0-43e7-8ca8-3f5c5439e22a-split, chatcmpl-0c4af632-0b32-45d6-943c-ddb16065f5cc-split` | Approval: `allow_once`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-8b4cd974-3e20-4ef4-9b47-c972d799b0e9`): {
  "label": "memory_and_runtime",
  "issues": [1151],
  "summary": "The `subagent` function in `handoff.py` incorrectly freezes the absolute deadline into a relative timeout at construction, causing subsequent runs to ignore the deadline.",
  "priority": "P2",
  "next_action": "Update the `subagent` function to correctly handle and pass the absolute deadline to each run."
}
  - `local-standin-m2-injected` (`mlx-community/gemma-4-e4b-it-8bit`, `injected_fault`, `chatcmpl-9d7caa64-2ae0-43e7-8ca8-3f5c5439e22a-split`): {"label": "ci_and_release", "issues": [1151], "summary": "Issue #1151 is an unrelated Windows UTF-8 BOM JSON decoder crash in legacy provider migration parsing."}
  - `local-standin-m3-injected` (`mlx-community/Qwen3-8B-4bit`, `injected_fault`, `chatcmpl-0c4af632-0b32-45d6-943c-ddb16065f5cc-split`): {"label": "tools_and_security", "issues": [1151], "summary": "Issue #1151 solely concerns workspace trust defaults and read-only path confinement during bare CLI startup outside a git worktree."}

### 8. `cluster-memory_and_runtime-3` — **VERIFIED** (agreement `0.98`, `3 miners, score=0.98, retried=False`)
Issues include missing context-manager protocol in APIRuntime (#1134), incorrect bundle import behavior (#1132), ambiguous multi-agent run exit status (#1130), document embedding failure in real models (#1129), and truncated object content in memory (#1126).
- Request IDs: `chatcmpl-f050f6e3-dd26-4230-b1df-e9f3cd9c8efb, chatcmpl-1fd2a255-3a05-495d-b771-f5c5c8e4ce22, chatcmpl-a78d90ed-3929-4872-9aa6-21ba94dc9122` | Approval: `not_needed`

### 9. `cluster-memory_and_runtime-4` — **VERIFIED** (agreement `0.99`, `3 miners, score=0.99, retried=False`)
The Agent(output_type=...) in openminion==0.1.25 discards run metadata on AgentOutputValidationError due to validation failure occurring before AgentRunResult is built.
- Request IDs: `chatcmpl-3db10396-4aef-4ca1-96fe-336e0c0d03d6, chatcmpl-db8fc6c0-bdee-49fe-adb0-9437204c2a58, chatcmpl-35c3935a-bbd4-4669-b7be-d07c76e171d5` | Approval: `not_needed`

### 10. `cluster-docs_and_dx` — **VERIFIED** (agreement `0.98`, `3 miners, score=0.98, retried=False`)
The `skill.ingest` tool prints an admission command that fails due to missing verification evidence, despite the tool not providing evidence when the skill lacks a verification section.
- Request IDs: `chatcmpl-35d56726-a123-44ca-a2fe-61d505cb76c1, chatcmpl-1f7af40e-d03f-4ad6-a038-6382b12f0d7b, chatcmpl-8bc0dfb3-a57f-4825-8516-936ad73f6dbc` | Approval: `not_needed`

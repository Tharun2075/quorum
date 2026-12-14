# Quorum Weekly Issue Digest: `openminion/openminion`

> **AI-generated issue digest; not professional, security, or legal advice. Verify critical claims against upstream source records.**

- **Session ID:** `quorum-0b4f3e2a4f`
- **Generated:** `2026-12-14T19:45:25.767016+00:00`
- **Counts:** `10` claims | `9` VERIFIED | `1` UNVERIFIED | `0` OVERRIDDEN | `0` FALLBACK | `0` TIMEOUT
- **Miner Roster (3 distinct models):** `local-standin-m1` -> `mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local-standin-m2` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-standin-m2-injected` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-standin-m3` -> `mlx-community/Qwen3-8B-4bit`, `local-standin-m3-injected` -> `mlx-community/Qwen3-8B-4bit`

## Subagent Cluster Synthesis (parent turn -> `Handoff` `delegate_cluster_summary` -> `cluster_worker` / `IssueClusterSummary`)

### `providers_and_llm` (issues `[1171, 1170, 1157, 1148, 1141, 1133]`, via `handoff`)
- **Headline:** Issues related to providers and LLM interactions
- **Key Theme:** Provider and LLM integration issues
- **Recommended Action:** Review and address each issue individually, focusing on tool validation, JSON output handling, connection management, timeout configurations, and session ID handling.

### `cli_and_doctor` (issues `[1121]`, via `handoff`)
- **Headline:** cli: add an openminion import claude-code dry-run planner
- **Key Theme:** Command-line interface enhancement for dry-run planning
- **Recommended Action:** Implement a new CLI command to facilitate a dry-run planner for importing Claude code using OpenMinion.

### `config_and_storage` (issues `[1168, 1125]`, via `handoff`)
- **Headline:** Agent output_type=BaseModel fails with JSON or respond envelopes; storage issues with .bak/ directory growth
- **Key Theme:** Configuration and storage issues affecting agent output and data management
- **Recommended Action:** Investigate and resolve the Agent's failure to handle JSON objects and respond envelopes, and address the unbounded growth of the .bak/ directory by optimizing storage snapshots.

### `docs_and_dx` (issues `[1159]`, via `handoff`)
- **Headline:** skill.ingest prints an admit command that admission rejects for skills without verification
- **Key Theme:** Skill ingestion and admission control
- **Recommended Action:** Investigate the skill.ingest process to ensure that skills are properly verified before attempting to admit them, to prevent admission rejections due to missing verification.

## Maintainer Triage Matrix (Actionable Next Steps & Decisions)

| Cluster | Priority | Affected SDK Component | Issue Links | Concrete Next Action | Triage Disposition |
|---|---|---|---|---|---|
| `providers_and_llm` | **P1 (evidence score 6: #1157 says 'crashes' +3, #1141 also says 'leak' +1, repro in #1171 +1, 6 reports +1, voted P2 +0; voted P2 2/3)** | `openminion/modules/llm/providers/` | [#1171](https://github.com/openminion/openminion/issues/1171), [#1170](https://github.com/openminion/openminion/issues/1170), [#1157](https://github.com/openminion/openminion/issues/1157), [#1148](https://github.com/openminion/openminion/issues/1148) | (miner vote; names `_minimum_api_turn_timeout_for_provider` from the issues) Update `_minimum_api_turn_timeout_for_provider` to handle non-Cortensor providers' `timeout_seconds`. | TRIAGED (VERIFIED, score=0.75) — Ready for targeted fix PR. |
| `cli_and_doctor` | **P3 (evidence score 0: repro in #1121 +1, voted P3 -1; voted P3 2/3, priority disputed: P3 2/3, P2 1/3 (local-standin-m3))** | `openminion/cli/ & services/health/probes.py` | [#1121](https://github.com/openminion/openminion/issues/1121) | (miner vote; names `openminion import claude-code --dry-run` from the issues) Review and merge the PR for the `openminion import claude-code --dry-run` command in `cli/commands/import_agent.py`. | TRIAGED (VERIFIED, score=0.98) — Ready for targeted fix PR. |
| `config_and_storage` | **P3 (evidence score 1: repro in #1168 +1, voted P2 +0; voted P2 3/3)** | `openminion/base/config/ & storage/` | [#1168](https://github.com/openminion/openminion/issues/1168), [#1125](https://github.com/openminion/openminion/issues/1125) | (miner vote; names `modules/storage/migrations/runner.py` from the issues) check whether the database is already at the target in modules/storage/migrations/runner.py | TRIAGED (VERIFIED, score=0.97) — Ready for targeted fix PR. |
| `tools_and_security` | **P1 (evidence score 5: #1137 says 'bypass' +3, #1150 also says 'ValueError' +1, repro in #1150 +1, voted P2 +0; voted P2 2/3, priority disputed: P2 2/3, P1 1/3 (local-standin-m3))** | `openminion/modules/tool/ & policy/` | [#1150](https://github.com/openminion/openminion/issues/1150), [#1137](https://github.com/openminion/openminion/issues/1137), [#1131](https://github.com/openminion/openminion/issues/1131), [#1124](https://github.com/openminion/openminion/issues/1124) | (miner vote; names `registry_toolspec.py` from the issues) Fix the retry logic in registry_toolspec.py to prevent handler re-execution on exceptions | TRIAGED (VERIFIED, score=0.96) — Ready for targeted fix PR. |
| `memory_and_runtime` | **P1 (evidence score 6: #1134 says 'leaks' +3, #1163 also says 'ValueError' +1, repro in #1166 +1, 16 reports +1, voted P2 +0; voted P2 2/3, priority disputed: P2 2/3, P1 1/3 (local-standin-m3))** | `openminion/modules/memory/ & runtime/` | [#1166](https://github.com/openminion/openminion/issues/1166), [#1165](https://github.com/openminion/openminion/issues/1165), [#1164](https://github.com/openminion/openminion/issues/1164), [#1163](https://github.com/openminion/openminion/issues/1163) | (miner vote; names `available_memory_refs` from the issues) add "available_memory_refs" to the "judge" set in src/openminion/modules/brain/runtime/context.py | TRIAGED (VERIFIED, score=0.98) — Ready for targeted fix PR. Split, held for review: #1151. |
| `docs_and_dx` | **P3 (evidence score -1: repro in #1159 +1, docs cluster -2, voted P2 +0; voted P2 3/3)** | `docs/` | [#1159](https://github.com/openminion/openminion/issues/1159) | (cluster_worker; names `skill.ingest` from the issues) Investigate the skill.ingest process to ensure that skills are properly verified before attempting to admit them, to prevent admission rejections due to missing verification. | TRIAGED (VERIFIED, score=0.98) — Ready for targeted fix PR. |

## Claims

### 1. `cluster-providers_and_llm` — **VERIFIED** (agreement `0.75`, `3 miners, score=0.75, retried=False`)
Issues include JSON parsing errors, unexpected tool execution failures, connection reuse crashes, and incorrect timeout handling for non-Cortensor providers, affecting the OpenMinion SDK's providers and LLM subsystems.
- Request IDs: `chatcmpl-d23faeea-0d0f-43de-823b-57b67c8cc944, chatcmpl-ff116876-31d3-4ce2-86eb-3d03e8393a79, chatcmpl-6ac36493-b5dc-4fc1-933b-4fdf299687e5` | Approval: `not_needed`

### 2. `cluster-providers_and_llm-2` — **VERIFIED** (agreement `1.00`, `3 miners, score=1.00, retried=False`)
The Cortensor provider incorrectly reports a session as configured when no session ID is set due to a default value of 1 in the configuration, as detailed in issue #1133.
- Request IDs: `chatcmpl-6bd7ee51-aca4-4b4a-93a8-bedb423fe427, chatcmpl-99acaf96-6b3d-4d5a-a4d6-e5732cf64366, chatcmpl-ffe9e494-90c0-4749-88ba-d0087412a6d1` | Approval: `not_needed`

### 3. `cluster-cli_and_doctor` — **VERIFIED** (agreement `0.98`, `3 miners, score=0.98, retried=False`)
Add a read-only `openminion import claude-code --dry-run` planner that reads user accumulated data in Claude Code and reports the migration plan without writing anything.
- Request IDs: `chatcmpl-4d704e0e-6b94-4f76-8f38-e0cc114176f9, chatcmpl-f4f7b751-5fcf-40e6-b4e9-fb08397faad6, chatcmpl-6e68bb4a-c33a-47be-946e-47c778c09519` | Approval: `not_needed`

### 4. `cluster-config_and_storage` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
The config and storage subsystem exhibits issues where Agent output coercion fails on complex prose structures (1168) and database backups grow unboundedly on every Agent run (1125).
- Request IDs: `chatcmpl-b98fddef-3f7d-4915-84cc-8d024143791d, chatcmpl-625de3f5-e52e-466c-8de4-4512cee16237, chatcmpl-c2228096-d54e-4347-bbbe-ddbc93a635b3` | Approval: `not_needed`

### 5. `cluster-tools_and_security` — **VERIFIED** (agreement `0.96`, `3 miners, score=0.96, retried=False`)
The tools_and_security subsystem has issues with tool execution side effects, failure path handling, instance method binding, and scope validation, affecting issue numbers 1150, 1137, 1131, and 1124.
- Request IDs: `chatcmpl-d8c3fe1c-c120-4d27-a0ca-1ec5c0452346, chatcmpl-d2801ff6-4061-4cb6-80c1-3002c0fbdb2b, chatcmpl-b72562c5-6377-4aa5-8fba-bb5e0093ff33` | Approval: `not_needed`

### 6. `cluster-memory_and_runtime` — **VERIFIED** (agreement `0.98`, `3 miners, score=0.98, retried=False`)
The memory and runtime subsystem has issues regarding the lack of a public Python write path for durable memory (1166), pinned memory blocks not reaching turns (1165), incorrect turn status reporting after tool cancellation (1164), a documented memory posture not being constructible via API (1163), and the judge phase hint filter dropping available memory references (1152).
- Request IDs: `chatcmpl-9cd8f2e5-7e80-45cc-b710-caf6ff42dab8, chatcmpl-7a3cfde1-0756-49d7-9b33-00f5c416df91, chatcmpl-38308d84-85ac-4769-8c2c-03eff7c1f62e` | Approval: `not_needed`

### 7. `cluster-memory_and_runtime-2` — **UNVERIFIED** (agreement `0.20`, `3 miners, score=0.20, retried=True`)
[UNVERIFIED] The `subagent` function in `handoff.py` incorrectly freezes the absolute deadline into a relative timeout at construction, causing subsequent runs to ignore the deadline.
- Request IDs: `chatcmpl-fdff3161-1975-4353-aaa2-962790dc24c1, chatcmpl-b8dc9d99-1e55-4224-98b4-eba57b301035-split, chatcmpl-1b034983-5df2-4abb-aed3-31e7a827fa67-split` | Approval: `deny`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-fdff3161-1975-4353-aaa2-962790dc24c1`): {
  "label": "memory_and_runtime",
  "issues": [1151],
  "summary": "The `subagent` function in `handoff.py` incorrectly freezes the absolute deadline into a relative timeout at construction, causing subsequent runs to ignore the deadline.",
  "priority": "P2",
  "next_action": "Update the `subagent` function to correctly handle and pass the absolute deadline to each run."
}
  - `local-standin-m2-injected` (`mlx-community/gemma-4-e4b-it-8bit`, `injected_fault`, `chatcmpl-b8dc9d99-1e55-4224-98b4-eba57b301035-split`): {"label": "ci_and_release", "issues": [1151], "summary": "Issue #1151 is an unrelated Windows UTF-8 BOM JSON decoder crash in legacy provider migration parsing."}
  - `local-standin-m3-injected` (`mlx-community/Qwen3-8B-4bit`, `injected_fault`, `chatcmpl-1b034983-5df2-4abb-aed3-31e7a827fa67-split`): {"label": "tools_and_security", "issues": [1151], "summary": "Issue #1151 solely concerns workspace trust defaults and read-only path confinement during bare CLI startup outside a git worktree."}

### 8. `cluster-memory_and_runtime-3` — **VERIFIED** (agreement `0.98`, `3 miners, score=0.98, retried=False`)
Issues include missing context-manager protocol in APIRuntime (#1134), incorrect bundle import behavior (#1132), ambiguous multi-agent run exit status (#1130), document embedding failure in real models (#1129), and truncated object content in memory (#1126).
- Request IDs: `chatcmpl-7b712ad6-2a70-458d-be91-08b2fabe73fe, chatcmpl-d39b9aeb-6e3b-44f0-bf77-9b7c27b21613, chatcmpl-9ec2b490-3cd0-4e95-8b03-1e196c352b52` | Approval: `not_needed`

### 9. `cluster-memory_and_runtime-4` — **VERIFIED** (agreement `0.99`, `3 miners, score=0.99, retried=False`)
The Agent(output_type=...) in openminion==0.1.25 discards run metadata on AgentOutputValidationError due to validation failing before AgentRunResult is built.
- Request IDs: `chatcmpl-c0866508-18fb-4505-ba59-e55f73a3feab, chatcmpl-5e68bd7d-d111-4141-9cf6-13f1a2e3ff81, chatcmpl-1619d5c6-c3b4-4cd8-8293-d64f4a156d35` | Approval: `not_needed`

### 10. `cluster-docs_and_dx` — **VERIFIED** (agreement `0.98`, `3 miners, score=0.98, retried=False`)
The `skill.ingest` tool prints an admission command that fails due to missing verification evidence, despite the tool not providing evidence when the skill lacks a verification section.
- Request IDs: `chatcmpl-85bce991-f275-46b6-98e1-028fe263d44a, chatcmpl-a6d993da-1ff3-4017-af42-3ad8d5641e48, chatcmpl-7ea8dd7e-7faa-442d-80a8-a6d3118d5f64` | Approval: `not_needed`

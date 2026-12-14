# Quorum Weekly Issue Digest: `openminion/openminion`

> **AI-generated issue digest; not professional, security, or legal advice. Verify critical claims against upstream source records.**

- **Session ID:** `quorum-708e2f73cc`
- **Generated:** `2026-12-14T19:34:53.501228+00:00`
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
- **Recommended Action:** Implement a dry-run planner for importing Claude code using OpenMinion

### `config_and_storage` (issues `[1168, 1125]`, via `handoff`)
- **Headline:** Agent output_type=BaseModel fails with JSON/prose conflicts; storage issues cause .bak/ bloat
- **Key Theme:** Configuration and storage management
- **Recommended Action:** Investigate JSON/prose conflict resolution in BaseModel output and implement storage optimization to prevent .bak/ directory bloat

### `docs_and_dx` (issues `[1159]`, via `handoff`)
- **Headline:** skill.ingest prints an admit command that admission rejects for skills without verification
- **Key Theme:** Skill ingestion and admission control
- **Recommended Action:** Investigate the skill.ingest process to ensure that skills are properly verified before attempting to admit them, and adjust the admission logic to handle unverified skills gracefully.

## Maintainer Triage Matrix (Actionable Next Steps & Decisions)

| Cluster | Priority | Affected SDK Component | Issue Links | Concrete Next Action | Triage Disposition |
|---|---|---|---|---|---|
| `providers_and_llm` | **P1 (evidence score 6: #1157 says 'crashes' +3, #1141 also says 'leak' +1, repro in #1171 +1, 6 reports +1, voted P2 +0; voted P2 2/3)** | `openminion/modules/llm/providers/` | [#1171](https://github.com/openminion/openminion/issues/1171), [#1170](https://github.com/openminion/openminion/issues/1170), [#1157](https://github.com/openminion/openminion/issues/1157), [#1148](https://github.com/openminion/openminion/issues/1148) | (miner vote; names `_raw_tool_markup_re` from the issues) Update `_RAW_TOOL_MARKUP_RE` in `modules/llm/providers/tool_calling/contracts.py` to include `<|tool_call>` and `<tool_call|>` patterns. | TRIAGED (VERIFIED, score=0.79) — Ready for targeted fix PR. |
| `cli_and_doctor` | **P3 (evidence score 0: repro in #1121 +1, voted P3 -1; voted P3 2/3, priority disputed: P3 2/3, P2 1/3 (local-standin-m3))** | `openminion/cli/ & services/health/probes.py` | [#1121](https://github.com/openminion/openminion/issues/1121) | No grounded action: no miner answer named a file, function, command or issue of this cluster as a step to take (retried 3 times); start at `openminion/cli/ & services/health/probes.py`. | TRIAGED (VERIFIED, score=0.98) — Ready for targeted fix PR. |
| `config_and_storage` | **P3 (evidence score 1: repro in #1168 +1, voted P2 +0; voted P2 3/3)** | `openminion/base/config/ & storage/` | [#1168](https://github.com/openminion/openminion/issues/1168), [#1125](https://github.com/openminion/openminion/issues/1125) | (miner vote; names `modules/storage/migrations/runner.py` from the issues) check whether the database is already at the target in modules/storage/migrations/runner.py | TRIAGED (VERIFIED, score=0.97) — Ready for targeted fix PR. |
| `tools_and_security` | **P1 (evidence score 5: #1137 says 'bypass' +3, #1150 also says 'ValueError' +1, repro in #1150 +1, voted P2 +0; voted P2 2/3, priority disputed: P2 2/3, P1 1/3 (local-standin-m3))** | `openminion/modules/tool/ & policy/` | [#1150](https://github.com/openminion/openminion/issues/1150), [#1137](https://github.com/openminion/openminion/issues/1137), [#1131](https://github.com/openminion/openminion/issues/1131), [#1124](https://github.com/openminion/openminion/issues/1124) | (miner vote; names `src/openminion/modules/tool/runtime/registry_toolspec.py` from the issues) Remove the catch-all retry inside the owning function in src/openminion/modules/tool/runtime/registry_toolspec.py | TRIAGED (VERIFIED, score=0.96) — Ready for targeted fix PR. |
| `memory_and_runtime` | **P1 (evidence score 6: #1134 says 'leaks' +3, #1163 also says 'ValueError' +1, repro in #1166 +1, 16 reports +1, voted P2 +0; voted P2 2/3, priority disputed: P2 2/3, P1 1/3 (local-standin-m3))** | `openminion/modules/memory/ & runtime/` | [#1166](https://github.com/openminion/openminion/issues/1166), [#1165](https://github.com/openminion/openminion/issues/1165), [#1164](https://github.com/openminion/openminion/issues/1164), [#1163](https://github.com/openminion/openminion/issues/1163) | (miner vote; names `runtime.memory.write_record(record` from the issues) Update the `openminion` package to expose a supported writer for durable memory records, such as `runtime.memory.write_record(record)` and `runtime.memory.list(...)`, and document them. | TRIAGED (VERIFIED, score=0.96) — Ready for targeted fix PR. Split, held for review: #1151. |
| `docs_and_dx` | **P3 (evidence score -1: repro in #1159 +1, docs cluster -2, voted P2 +0; voted P2 3/3)** | `docs/` | [#1159](https://github.com/openminion/openminion/issues/1159) | (miner vote; names `operator_admission_command` from the issues) Update the `operator_admission_command` in `tools/skill/url_ingest.py` to include verification evidence when the skill lacks a verification section. | TRIAGED (VERIFIED, score=0.98) — Ready for targeted fix PR. |

## Claims

### 1. `cluster-providers_and_llm` — **VERIFIED** (agreement `0.79`, `3 miners, score=0.79, retried=False`)
Issues include JSON parsing errors due to unexpected tool names, closure gate invalid structured output, IPv6 NO_PROXY entry crashes, and Gemma 4 tool calls not being parsed correctly in subagent runs.
- Request IDs: `chatcmpl-cfcef72b-2100-43ae-b440-b602ace56b82, chatcmpl-a00b9e5e-c0fa-4e8d-a82c-3afebee4c8b2, chatcmpl-aadfe372-d60f-4fca-add1-5c5e328ff992` | Approval: `not_needed`

### 2. `cluster-providers_and_llm-2` — **VERIFIED** (agreement `1.00`, `3 miners, score=1.00, retried=False`)
The Cortensor provider incorrectly reports a configured session when no session ID is set due to a default value of 1 in the provider configuration, as detailed in issue 1133.
- Request IDs: `chatcmpl-7dbd5df8-d1ca-4c85-ae0c-a2a07a444b99, chatcmpl-5f2f143c-a5c1-4d3f-97e3-23780e7ed40a, chatcmpl-59f68877-78cb-4191-977f-b5a48d424f61` | Approval: `not_needed`

### 3. `cluster-cli_and_doctor` — **VERIFIED** (agreement `0.98`, `3 miners, score=0.98, retried=False`)
The cli_and_doctor subsystem has an issue with the openminion import claude-code dry-run planner (issue #1121).
- Request IDs: `chatcmpl-8e9bd3ab-a2a2-4cc4-975d-cfdc699ee091, chatcmpl-3eaf70ca-56bd-4d8d-a2ed-90117e744136, chatcmpl-ae955f02-924b-4551-af3b-a333601afab6` | Approval: `not_needed`

### 4. `cluster-config_and_storage` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
The config and storage subsystem exhibits issues where Agent output coercion fails on complex prose containing JSON or tool envelopes (#1168), and Agent runs cause unbounded growth of backup files in storage (#1125).
- Request IDs: `chatcmpl-b6868f2e-65a7-478b-8b44-89af062ff11a, chatcmpl-7f069bc1-0d6a-4549-831b-2e8e5632ef02, chatcmpl-d2f7e7fb-94f3-4228-b79d-309547457083` | Approval: `not_needed`

### 5. `cluster-tools_and_security` — **VERIFIED** (agreement `0.96`, `3 miners, score=0.96, retried=False`)
Issues in the tools subsystem include double execution of handlers (1150), loss of failure paths and incorrect result reporting (1137), failure to bind self for instance methods (1131), and silent escalation of unvalidated min_scope strings (1124).
- Request IDs: `chatcmpl-a285f00f-a1fe-44d3-b58e-52037ab7be54, chatcmpl-0ee6e652-31b9-4d2d-bb2d-1c073cf7e274, chatcmpl-8f449ddc-faf9-42d4-825c-949eed396b92` | Approval: `not_needed`

### 6. `cluster-memory_and_runtime` — **VERIFIED** (agreement `0.96`, `3 miners, score=0.96, retried=False`)
The OpenMinion SDK lacks a documented Python API for durable memory records, and there are issues with memory blocks and tool recording.
- Request IDs: `chatcmpl-7508cd5b-91e4-4ba7-8764-3388c03b1229, chatcmpl-56cbf7a4-e05b-43ef-9e51-c492577eeab9, chatcmpl-bad479a7-48f0-4b6b-9aaf-687373b3a223` | Approval: `not_needed`

### 7. `cluster-memory_and_runtime-2` — **UNVERIFIED** (agreement `0.20`, `3 miners, score=0.20, retried=True`)
[UNVERIFIED] The `subagent` function in `openminion/api/handoff.py` incorrectly freezes the absolute deadline into a relative timeout at construction, causing subsequent runs to ignore the deadline.
- Request IDs: `chatcmpl-59f225af-08b7-4cfa-b6cc-580c72fc625a, chatcmpl-b6a7c244-16e5-4e8b-aeb4-04a01ff0be67-split, chatcmpl-73954738-f876-47d4-a3e2-69f26f986389-split` | Approval: `deny`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-59f225af-08b7-4cfa-b6cc-580c72fc625a`): {
  "label": "memory_and_runtime",
  "issues": [1151],
  "summary": "The `subagent` function in `openminion/api/handoff.py` incorrectly freezes the absolute deadline into a relative timeout at construction, causing subsequent runs to ignore the deadline.",
  "priority": "P2",
  "next_action": "Update the `subagent` function to correctly handle and pass the absolute deadline to each run."
}
  - `local-standin-m2-injected` (`mlx-community/gemma-4-e4b-it-8bit`, `injected_fault`, `chatcmpl-b6a7c244-16e5-4e8b-aeb4-04a01ff0be67-split`): {"label": "ci_and_release", "issues": [1151], "summary": "Issue #1151 is an unrelated Windows UTF-8 BOM JSON decoder crash in legacy provider migration parsing."}
  - `local-standin-m3-injected` (`mlx-community/Qwen3-8B-4bit`, `injected_fault`, `chatcmpl-73954738-f876-47d4-a3e2-69f26f986389-split`): {"label": "tools_and_security", "issues": [1151], "summary": "Issue #1151 solely concerns workspace trust defaults and read-only path confinement during bare CLI startup outside a git worktree."}

### 8. `cluster-memory_and_runtime-3` — **VERIFIED** (agreement `0.98`, `3 miners, score=0.98, retried=False`)
Issues include missing context-manager protocol in APIRuntime (#1134), incorrect bundle import (#1132), ambiguous run status (#1130), document embedding failure (#1129), and truncated object content (#1126).
- Request IDs: `chatcmpl-486b803a-6947-47d1-bda9-0e19705ac880, chatcmpl-66f2709a-a238-4a37-a8df-3da5c0eef902, chatcmpl-92f9c4de-f250-4cdf-8970-35c1e4ee59b0` | Approval: `not_needed`

### 9. `cluster-memory_and_runtime-4` — **VERIFIED** (agreement `0.99`, `3 miners, score=0.99, retried=False`)
The Agent(output_type=...) in openminion==0.1.25 discards run metadata on AgentOutputValidationError due to validation failing before AgentRunResult is built.
- Request IDs: `chatcmpl-b116677d-bc1d-42d8-b59e-6dccbc3b7de1, chatcmpl-26b71dc9-877c-496f-8f71-5e427a3cbe5d, chatcmpl-c2ba4dc4-0fed-45b2-bea4-3e2d5e191c01` | Approval: `not_needed`

### 10. `cluster-docs_and_dx` — **VERIFIED** (agreement `0.98`, `3 miners, score=0.98, retried=False`)
The `skill.ingest` command prints an admission command that fails due to missing verification evidence, despite the skill lacking a verification section.
- Request IDs: `chatcmpl-2303f02c-28ea-4587-9bea-3591e731cdb4, chatcmpl-a5b89f26-6b10-4eb8-95f8-a3c821a79f3f, chatcmpl-152509ce-1c16-40ab-800f-1e5e87eb8ce4` | Approval: `not_needed`

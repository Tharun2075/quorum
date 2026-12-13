# Quorum Weekly Issue Digest: `openminion/openminion`

> **AI-generated issue digest; not professional, security, or legal advice. Verify critical claims against upstream source records.**

- **Session ID:** `quorum-af68e79906`
- **Generated:** `2026-12-13T09:41:19.579822+00:00`
- **Counts:** `4` claims | `4` VERIFIED | `0` UNVERIFIED | `0` FALLBACK | `0` TIMEOUT
- **Miner Roster (3 distinct models):** `local-fallback-m1` -> `mlx-qwen2.5-vl-7b-instruct-8bit`, `local-fallback-m2` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-fallback-m3` -> `mlx-community/Qwen3-8B-4bit`

## Maintainer Triage Matrix (Actionable Next Steps & Decisions)

| Cluster | Priority | Affected SDK Component | Issue Links | Concrete Next Action | Triage Disposition |
|---|---|---|---|---|---|
| `providers_and_llm` | **P2 (voted 3/3)** | `openminion/modules/llm/providers/` | [#1141](https://github.com/openminion/openminion/issues/1141), [#1133](https://github.com/openminion/openminion/issues/1133) | (miner vote) Review and update the Gemma 4 text tool call handling in subagent runs and adjust the default session_id in the Cortensor provider configuration. | TRIAGED (VERIFIED, score=0.97) — Ready for targeted fix PR. |
| `cli_and_doctor` | **P2 (voted 3/3)** | `openminion/cli/ & services/health/probes.py` | [#1121](https://github.com/openminion/openminion/issues/1121), [#1103](https://github.com/openminion/openminion/issues/1103), [#1098](https://github.com/openminion/openminion/issues/1098), [#1097](https://github.com/openminion/openminion/issues/1097) | (miner vote) Review and fix the database schema and CLI error handling in the openminion agent and storage verify commands. | TRIAGED (VERIFIED, score=0.96) — Ready for targeted fix PR. |
| `config_and_storage` | **P2 (voted 3/3)** | `openminion/base/config/ & storage/` | [#1125](https://github.com/openminion/openminion/issues/1125) | (miner vote) Review the snapshot logic in the storage module to conditionally skip snapshots when the schema is at its head. | TRIAGED (VERIFIED, score=0.97) — Ready for targeted fix PR. |
| `tools_and_security` | **P2 (voted 3/3)** | `openminion/modules/tool/ & policy/` | [#1137](https://github.com/openminion/openminion/issues/1137), [#1131](https://github.com/openminion/openminion/issues/1131), [#1124](https://github.com/openminion/openminion/issues/1124), [#1116](https://github.com/openminion/openminion/issues/1116) | (miner vote) Review the validation logic in the tool decorator implementation for scope and string inputs. | TRIAGED (VERIFIED, score=0.97) — Ready for targeted fix PR. |
| `memory_and_runtime` | **P1 (keyword guess, not voted)** | `openminion/modules/memory/ & runtime/` | [#1145](https://github.com/openminion/openminion/issues/1145), [#1143](https://github.com/openminion/openminion/issues/1143), [#1138](https://github.com/openminion/openminion/issues/1138), [#1134](https://github.com/openminion/openminion/issues/1134) | Pending cluster_worker synthesis (no subagent output for this cluster in this run). | QUEUED — Pending consensus verification. |
| `docs_and_dx` | **P1 (keyword guess, not voted)** | `docs/` | [#1123](https://github.com/openminion/openminion/issues/1123), [#1113](https://github.com/openminion/openminion/issues/1113), [#1111](https://github.com/openminion/openminion/issues/1111), [#1109](https://github.com/openminion/openminion/issues/1109) | Pending cluster_worker synthesis (no subagent output for this cluster in this run). | QUEUED — Pending consensus verification. |

## Claims

### 1. `cluster-providers_and_llm` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
Issues #1141 and #1133 in the OpenMinion SDK relate to the LLM and provider subsystems, where Gemma 4 text tool calls are incorrectly returned as the reply in subagent runs and the Cortensor provider's default session_id=1 causes the doctor session probe to pass on an unconfigured config.
- Request IDs: `chatcmpl-bd268156-47a4-4b1b-97d7-0541eabc83f3, chatcmpl-5e6e93c8-d81b-46b3-8613-18b842a1a274, chatcmpl-29e40a00-0b3b-4c67-90c0-4476f68d9393` | Approval: `not_needed`

### 2. `cluster-cli_and_doctor` — **VERIFIED** (agreement `0.96`, `3 miners, score=0.96, retried=False`)
The 'cli_and_doctor' subsystem has multiple issues related to command-line interface functionality and database operations, including error handling and migration.
- Request IDs: `chatcmpl-787089ef-1ae4-4747-84d0-7594e8ded67e, chatcmpl-503654b5-432a-414c-a0a2-20c53ef03a85, chatcmpl-9cb73964-e816-41f6-8a4e-989dcefc5180` | Approval: `not_needed`

### 3. `cluster-config_and_storage` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
The storage subsystem continuously snapshots policy.db and authored_tools/store.sqlite even at schema head, causing .bak/ to grow without bound (1125).
- Request IDs: `chatcmpl-4f768ae2-a949-499e-8484-e4c8cffaf3b6, chatcmpl-0e4cabb6-1552-4185-8dd5-0178f96ff47b, chatcmpl-72f3a7e0-a470-45d6-a15b-fed6b1cb9891` | Approval: `not_needed`

### 4. `cluster-tools_and_security` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
The tools subsystem exhibits issues related to incomplete failure path handling, incorrect method binding, improper scope validation, JSON coercion failures, and silent risk reclassification based on tool definitions (1137, 1131, 1124, 1116, 1105).
- Request IDs: `chatcmpl-5c3e2e12-f4e0-49fa-b226-49ded4264e35, chatcmpl-b853846d-6ffd-44ca-b29d-81c92bb39d02, chatcmpl-3c3eabdf-cbda-47cb-9415-74bc7473cca8` | Approval: `not_needed`

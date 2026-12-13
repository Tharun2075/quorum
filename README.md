<p align="left">
  <img src="docs/quorum-mark.svg" width="96" height="96" alt="Quorum three-circle consensus mark" />
</p>

# Quorum — Weekly `openminion/openminion` Issue Digest Agent (OpenMinion 0.1 + Cortensor)

> **Three independent models must agree before the agent believes itself.**  
> **Workflow replaced:** Replaces manual weekly GitHub issue triage and summary review for OpenMinion and Cortensor maintainers with a severity-ranked Maintainer Triage Matrix and consensus-gated, offline-replayable digest ([evidence/digest.md](evidence/digest.md)).  
> **Transparency Notice:** Outputs produced by Quorum are **AI-generated** and **not professional advice** (not legal, security, or financial advice).

---

## Hosted Route Status & Tested Fallback Execution (Session `quorum-f9e8feae7c`)

Per official Cortensor Hackathon #5 rules: ***"Portal is optional for qualification while access and capacity are limited ... Participants without access will not be penalized."*** Quorum implements the full Cortensor `/delegate` + `/validate` multi-miner consensus contract (`tests/test_quorum.py`) **and** ships tested outage resilience as a first-class feature:

- **Why the recorded run used local models ([evidence/probe-history.jsonl](evidence/probe-history.jsonl)):** Across six scheduled probes between **`2026-12-12T10:55:24Z`** and **`2026-12-12T11:22:13Z`**, public router endpoints `https://router1-t0.cortensor.app` (`/api/v1/ping`, `/mcp`, `/api/v1/delegate`, `/api/v1/validate`) and `https://router1-t1a.cortensor.app/api/v1/ping` returned **`HTTP 502`** (`/api/v3/delegate` returned `HTTP 404`; `rpool.cortensor.app` returned `HTTP 403`), while Portal `https://api.cortensor.app/v1/models` returned **`HTTP 401 missing_api_key`** (no Portal key required under Hackathon #5 rules).
- **Honest Local Multi-Model Consensus (Named per Miner):** When `CortensorConsensusClient` caught `ProviderError`, Quorum automatically activated its **`FALLBACK`** pipeline across **three distinct local open model architectures** on macOS Apple Silicon (not repeated samples of a single model), stamping all 9 agreed claims **`FALLBACK`**:
  - `local-fallback-m1` (`127.0.0.1:8082/v1`): **`mlx-qwen2.5-vl-7b-instruct-8bit`**
  - `local-fallback-m2` (`127.0.0.1:8091/v1`): **`mlx-community/gemma-4-e4b-it-8bit`**
  - `local-fallback-m3` (`127.0.0.1:8092/v1`): **`mlx-community/Qwen3-8B-4bit`**
- **Tested Failure & Approval Gate (Call #7, `issue-1089`):** On Call #7, miner votes split (`score=0.36 < threshold=0.67`). Quorum retried once, halted at OpenMinion's `PolicyCtl` approval gate (`deny`), blocked `WRITE_SAFE` `write_issue_digest` (`Denied by policy: operation requires explicit confirmation`, `file_written: false`), held the `providers_and_llm` triage row for human verification, and published the claim as **`UNVERIFIED`** with all 3 miner outputs attached.

---

## Per-Call Miner Disagreement Table (`quorum-f9e8feae7c`)

| Call | Claim | Cluster | Score | Retried | Status | Approval | Request IDs (excerpt) |
|---:|---|---|---:|---|---|---|---|
| 1 | `cluster-providers_and_llm` | `providers_and_llm` | 0.89 | no | **FALLBACK** | `not_needed` | `chatcmpl-751f28a2…`, `chatcmpl-18d22886…`, `chatcmpl-278f2c84…` |
| 2 | `cluster-cli_and_doctor` | `cli_and_doctor` | 0.87 | no | **FALLBACK** | `not_needed` | `chatcmpl-57c71ae6…` (3 local models) |
| 3 | `cluster-config_and_storage` | `config_and_storage` | 0.88 | no | **FALLBACK** | `not_needed` | 3 local models |
| 4 | `cluster-tools_and_security` | `tools_and_security` | 0.88 | no | **FALLBACK** | `not_needed` | 3 local models |
| 5 | `cluster-memory_and_runtime` | `memory_and_runtime` | 0.97 | no | **FALLBACK** | `not_needed` | 3 local models |
| 6 | `cluster-docs_and_dx` | `docs_and_dx` | 0.88 | no | **FALLBACK** | `not_needed` | 3 local models |
| 7 | `issue-1089` | `providers_and_llm` | 0.36 | **yes** | **UNVERIFIED** | `deny` | `chatcmpl-86d6fe72…`, `…-split` (x2) |
| 8 | `issue-1087` | `providers_and_llm` | 0.95 | no | **FALLBACK** | `not_needed` | 3 local models |
| 9 | `issue-1081` | `providers_and_llm` | 0.88 | no | **FALLBACK** | `not_needed` | 3 local models |
| 10 | `issue-1075` | `providers_and_llm` | 0.89 | no | **FALLBACK** | `not_needed` | 3 local models |

Full artifacts: [evidence/digest.md](evidence/digest.md) (with **Maintainer Triage Matrix**) · [evidence/disagreement_table.md](evidence/disagreement_table.md) · [evidence/sdk_events.json](evidence/sdk_events.json) · [evidence/workbench.html](evidence/workbench.html) / [docs/index.html](docs/index.html)

---

## Visual Design Consistency (Title Card, End Card & Workbench Light/Dark)

Locked palette (`#FAF8F3` / `#13110E`, `#26416B`, `#D98E04`), `Space Grotesk` / `Inter` / `JetBrains Mono` typography, and the 3-circle Quorum mark (`docs/quorum-mark.svg`) verified across workbench HTML, SVG marks, README header, and video cards in [evidence/brand_palette_check.json](evidence/brand_palette_check.json) (`0` off-palette hexes).

| Video Title Card (`#FAF8F3` Light) | Video Closing Card (`#13110E` Dark) |
|---|---|
| ![Quorum Video Title Card](docs/screenshots/video-title-card.png) | ![Quorum Video Closing Card](docs/screenshots/video-end-card.png) |

| Workbench Light (`#FAF8F3`, Call #7 Inspector) | Workbench Dark (`#13110E`, Call #7 Inspector) |
|---|---|
| ![Quorum Workbench Light](docs/screenshots/workbench-light.png) | ![Quorum Workbench Dark](docs/screenshots/workbench-dark.png) |

---

## OpenMinion 0.1 SDK Workflow Table (Exact Call-Site Line Mapping)

Quorum executes 7+ OpenMinion `0.1.26` building blocks directly in its runtime pipeline ([evidence/sdk_events.json](evidence/sdk_events.json)):

| OpenMinion 0.1 Building Block | How It Drives the Digest Workflow | Exact Call-Site `file:line` & Evidence |
|---|---|---|
| `APIRuntime` & `runtime_posture` | Boots SQLite, `PolicyCtl`, and 106-tool inventory (`runtime_mode: "brain"`) | [`src/quorum/agent.py#L558-L569`](src/quorum/agent.py#L558-L569) · [evidence/sdk_events.json](evidence/sdk_events.json) |
| `subagent` & `Handoff` execution | Executes `worker_subagent.run()` inside isolated `SubagentRunContext` to produce typed `IssueClusterSummary` embedded in `digest.md` | [`src/quorum/agent.py#L581-L664`](src/quorum/agent.py#L581-L664) · [evidence/digest.md](evidence/digest.md) |
| `ToolRegistry.execute_calls` (`READ_ONLY`) | Drives `fetch_openminion_issues` + all 10 `quorum_consensus_call` calls (`tools_executed_count: 11`) through OpenMinion's `ToolRegistry` | [`src/quorum/tools.py#L28-L62`](src/quorum/tools.py#L28-L62), [`src/quorum/agent.py#L616-L702`](src/quorum/agent.py#L616-L702) |
| `PolicyCtl` approval gate (`WRITE_SAFE + dangerous`) | Checks `write_issue_digest`, blocks disk write on `deny` (`Denied by policy`, `file_written: false`), grants & permits on `allow_once` | [`src/quorum/tools.py#L64-L72`](src/quorum/tools.py#L64-L72), [`src/quorum/agent.py#L735-L797`](src/quorum/agent.py#L735-L797) |
| Durable Sessions & `quorum resume` | Restores `APIRuntime`, `plan.json`, `run.jsonl`, and `MemoryBundle`, then finishes claims `k+1..N` via `ToolRegistry.execute_calls` without duplication | [`src/quorum/agent.py#L854-L894`](src/quorum/agent.py#L854-L894) |
| `MemoryBundle` (`load_bundle`, `export_bundle`, `save_bundle`, `import_bundle`) | Persists weekly digest counts across sessions and recalls prior run metadata | [`src/quorum/agent.py#L490-L499`](src/quorum/agent.py#L490-L499), [`src/quorum/agent.py#L805-L821`](src/quorum/agent.py#L805-L821) |
| Diagnostics & Error Contracts (`ProviderError`, `TurnTimeoutError`, `doctor --check-turn --json`) | Bounds router outages (`FALLBACK`) and turn timeouts (`TIMEOUT`), backed by committed `openminion doctor` output (`27` checks) | [`src/quorum/cortensor_adapter.py#L383-L455`](src/quorum/cortensor_adapter.py#L383-L455) · [evidence/doctor_check_turn.json](evidence/doctor_check_turn.json) |

---

## Four `openminion==0.1.26` SDK Findings (Re-Audited `2026-12-13` Against All 1,130 Open & Closed Issues/PRs)

All **4 findings** (two new; Finding 2 is in the same function as `#967`; Finding 3 independently confirms `openminion#872`; and dated Upstream Deduplication Table excluding `#1009–#1015` and `#1028`/`PR #1033` as cross-references) live in [BUILDING_BLOCKS_TESTED.md](BUILDING_BLOCKS_TESTED.md) and [WHAT_WE_LEARNED.md](WHAT_WE_LEARNED.md), with offline repro tests in [tests/test_sdk_findings.py](tests/test_sdk_findings.py) and a ready draft issue/patch bundle in [docs/UPSTREAM_ISSUE_AND_FIX.md](docs/UPSTREAM_ISSUE_AND_FIX.md) & [docs/patches/openminion-0.1.26-fixes.patch](docs/patches/openminion-0.1.26-fixes.patch).

---

## Quick Start (One Command Setup & Offline Replay, Zero API Keys)

```bash
./scripts/verify.sh
```
That single command creates `.venv` (`Python >= 3.11`, pinned `openminion==0.1.26`), installs editable dev dependencies, runs **`pytest -q` (`45 passed`)**, and replays recorded Call #7 offline (`quorum replay evidence/run.jsonl --call 7`). Open [docs/index.html](docs/index.html) (or [evidence/workbench.html](evidence/workbench.html)) to inspect the interactive workbench.

### Run Live With 3 Distinct Local Open Models (Ollama or MLX) or Cortensor Portal Key
M1 (MLX, port `8082`) is Hugging Face `mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, the id `.openminion/agents.json` uses. Download it once with `huggingface-cli download mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, then either use that id or point `QUORUM_M1_MODEL` at a local copy (the launcher default `mlx-qwen2.5-vl-7b-instruct-8bit` is our local folder name). M2/M3 are `mlx-community/gemma-4-e4b-it-8bit` and `mlx-community/Qwen3-8B-4bit`; the Ollama path pulls `qwen2.5:7b`, `gemma3:4b`, `qwen3:8b`.
```bash
# Cross-platform multi-model launcher (writes .env & exports QUORUM_LOCAL_MINERS cleanly)
eval "$(./scripts/start_local_miners.sh ollama)"   # or: eval "$(./scripts/start_local_miners.sh mlx)"

# Optional Portal / Router credentials (Portal is optional under Hackathon #5 rules)
# export CORTENSOR_API_KEY="<your-portal-key>"
# export CORTENSOR_ROUTER_URL="https://api.cortensor.app"

quorum probe --log evidence/probe-history.jsonl

# OpenMinion doctor (needs any non-empty key; local servers ignore it, without it doctor exits 1)
export QUORUM_LOCAL_API_KEY=local
openminion --dir "$PWD" --config .openminion/agents.json doctor --check-turn --json
quorum digest --repo openminion/openminion --miners 3 --min-claims 10 --inject-split-call 7 --approval-mode deny --offline-issues
```

---

## Security & Hackathon Disclosures

- **OWASP LLM01 / LLM02 / LLM06:** Issue bodies truncated (`600` chars) inside fixed Pydantic schemas; read-only tools separated from `PolicyCtl`-gated `write_issue_digest`; zero secrets or API keys committed; security findings handled privately per `openminion/openminion` [SECURITY.md](https://github.com/openminion/openminion/blob/main/SECURITY.md).
- **Sponsor Attribution & Rules:** Plain-text references to "Cortensor" and "OpenMinion" imply no official endorsement; OpenMinion has no official token or staking program; DoraHacks submission only (no dedicated Hackathon #5 PR repository); acknowledges Cortensor Hackathon #5 `$COR` 50% liquid / 50% 1-month stake & KYC/OFAC terms.
- **Licenses:** Quorum code is **MIT** ([LICENSE](LICENSE)); `openminion==0.1.26` is **Apache-2.0** ([NOTICE](NOTICE)); `Space Grotesk`, `Inter`, `JetBrains Mono` are SIL OFL 1.1.

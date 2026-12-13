<p align="left">
  <img src="docs/quorum-mark.svg" width="96" height="96" alt="Quorum three-circle consensus mark" />
</p>

# Quorum: consensus-gated agent, 3 models must agree or nothing is written

**Film (2:28):** [youtu.be/yJ-eaM9W1Js](https://youtu.be/yJ-eaM9W1Js)

## Call 7: split -> retry -> deny -> UNVERIFIED

From the recorded Portal run `quorum-cce24d766e` on 2026-12-13 ([evidence/run.jsonl](evidence/run.jsonl), [evidence/portal_calls.jsonl](evidence/portal_calls.jsonl), [evidence/sdk_events.json](evidence/sdk_events.json)). On Call 7 (`cluster-docs_and_dx`) a split was injected on purpose (`--inject-split-call 7`) to prove the gate; the models are real (Cortensor Portal `gemma4` plus local open models). Call 10 (`issue-1074`) split on its own, with no injection, and took the same path.

| Step | What happened | Evidence |
|---|---|---|
| 1. Ask 3 models | `FALLBACK-m1` (`mlx-qwen2.5-vl-7b-instruct-8bit`) labels the cluster `docs_and_dx`; `portal-m2-injected` (Portal `gemma4`, request `gw-47e4374f…`) and `FALLBACK-m3-injected` (`Qwen3-8B-4bit`) give dissenting labels | `run.jsonl` call 7 `miners` |
| 2. Split | agreement `0.20 < 0.67` threshold, dissenting `ci_and_release`, `tools_and_security` | `disagreement_reason` |
| 3. Retry once | asked all 3 again; still split | `retried: true`, `retry_miners` |
| 4. Deny | OpenMinion PolicyCtl says `REQUIRE_CONFIRM`; operator answer `deny`; `write_issue_digest` (`WRITE_SAFE`) blocked, nothing written | `approval_decision: deny`, `approval_id`, event `tool.approval_denied_blocked` |
| 5. UNVERIFIED | claim published as `UNVERIFIED` with all 3 model outputs attached; nothing written by the gated tool | `status: UNVERIFIED`, [evidence/digest.md](evidence/digest.md) |

Only a claim whose status is `VERIFIED` may open the gated write; `TIMEOUT`, `FALLBACK`, errors and unknown statuses count as unverified. The claim summary itself runs through an OpenMinion `Agent(output_type=IssueClusterSummary, approval_callback=...)`: the SDK validates the structured output, and malformed output is rejected.

**Demo workload: weekly triage of `openminion/openminion` issues** (OpenMinion 0.1 + Cortensor).

> **Three independent models must agree before the agent believes itself.**  
> **Workflow replaced:** Replaces manual weekly GitHub issue triage and summary review for OpenMinion and Cortensor maintainers with a severity-ranked Maintainer Triage Matrix and consensus-gated, offline-replayable digest ([evidence/digest.md](evidence/digest.md)).  
> **Transparency Notice:** Outputs produced by Quorum are **AI-generated** and **not professional advice** (not legal, security, or financial advice).

---

## Hosted Route Status & Recorded Run (Session `quorum-cce24d766e`)

Per official Cortensor Hackathon #5 rules: ***"Portal is optional for qualification while access and capacity are limited ... Participants without access will not be penalized."*** Quorum implements the full Cortensor `/delegate` + `/validate` multi-miner consensus contract (`tests/test_quorum.py`), can send each miner slot to the Cortensor Portal (see [Run on Cortensor Portal](#run-on-cortensor-portal)), and ships tested outage resilience as a first-class feature:

- **Router outage ([evidence/probe-history.jsonl](evidence/probe-history.jsonl)):** across six scheduled probes on 2026-12-12 the public router endpoints (`router1-t0`, `router1-t1a`) returned `HTTP 502`, so the recorded run used the Portal API plus local fallback.
- **Portal votes:** in the 2026-12-13 run, `7` final votes came from Cortensor Portal `gemma4` (each with its `gw-…` request id from `x-request-id`). Portal `oss-20b` timed out after 180 s, so its slots ran on local open models; two `gemma4` calls also timed out (Calls 1 and 4). Every fallback vote is stamped `FALLBACK` ([evidence/portal_calls.jsonl](evidence/portal_calls.jsonl)).
- **Local fallback models (three distinct architectures, not repeated samples):** `mlx-qwen2.5-vl-7b-instruct-8bit`, `mlx-community/gemma-4-e4b-it-8bit`, `mlx-community/Qwen3-8B-4bit`.
- **Result:** `10` claims, `0` VERIFIED, `8` FALLBACK (all three votes agreed, but a fallback vote means never `VERIFIED`), `2` UNVERIFIED (Call 7 injected split, Call 10 natural split; both retried once, denied at the approval gate, nothing written). Mean agreement `0.840`.

---

## Per-Call Miner Disagreement Table (`quorum-cce24d766e`)

| Call | Claim | Cluster | Score | Retried | Status | Approval | Votes | Portal request IDs (excerpt) |
|---:|---|---|---:|---|---|---|---|---|
| 1 | `cluster-providers_and_llm` | `providers_and_llm` | 1.00 | no | **FALLBACK** | `not_needed` | 3 local | 3 local models |
| 2 | `cluster-cli_and_doctor` | `cli_and_doctor` | 1.00 | no | **FALLBACK** | `not_needed` | 1 Portal + 2 local | `gw-22939c58-60…` |
| 3 | `cluster-config_and_storage` | `config_and_storage` | 1.00 | no | **FALLBACK** | `not_needed` | 1 Portal + 2 local | `gw-ce8c9c19-83…` |
| 4 | `cluster-tools_and_security` | `tools_and_security` | 1.00 | no | **FALLBACK** | `not_needed` | 3 local | 3 local models |
| 5 | `cluster-memory_and_runtime` | `memory_and_runtime` | 1.00 | no | **FALLBACK** | `not_needed` | 1 Portal + 2 local | `gw-3249f27d-fc…` |
| 6 | `cluster-ci_and_release` | `ci_and_release` | 1.00 | no | **FALLBACK** | `not_needed` | 1 Portal + 2 local | `gw-cbbc4160-e1…` |
| 7 | `cluster-docs_and_dx` | `docs_and_dx` | 0.20 | **yes** | **UNVERIFIED** | `deny` | 1 Portal + 2 local | `gw-47e4374f-b4…` |
| 8 | `issue-1087` | `providers_and_llm` | 1.00 | no | **FALLBACK** | `not_needed` | 1 Portal + 2 local | `gw-c0638707-44…` |
| 9 | `issue-1081` | `providers_and_llm` | 1.00 | no | **FALLBACK** | `not_needed` | 1 Portal + 2 local | `gw-083d5059-d6…` |
| 10 | `issue-1074` | `providers_and_llm` | 0.20 | **yes** | **UNVERIFIED** | `deny` | 1 Portal + 2 local | `gw-41d6743c-d5…` |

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

## Five Novel Non-Duplicative `openminion==0.1.26` SDK Findings (Re-Audited `2026-12-13` Against All 1,130 Open & Closed Issues/PRs)

All **5 novel findings** (and dated Upstream Deduplication Table excluding `#1009–#1015` and `#1028`/`PR #1033` as cross-references) live in [BUILDING_BLOCKS_TESTED.md](BUILDING_BLOCKS_TESTED.md) and [WHAT_WE_LEARNED.md](WHAT_WE_LEARNED.md), with offline repro tests in [tests/test_sdk_findings.py](tests/test_sdk_findings.py) and a ready draft issue/patch bundle in [docs/UPSTREAM_ISSUE_AND_FIX.md](docs/UPSTREAM_ISSUE_AND_FIX.md) & [docs/patches/openminion-0.1.26-fixes.patch](docs/patches/openminion-0.1.26-fixes.patch).

---

## Quick Start (One Command Setup & Offline Replay, Zero API Keys)

```bash
./scripts/verify.sh
```
That single command creates `.venv` (`Python >= 3.11`, pinned `openminion==0.1.26`), installs editable dev dependencies, runs **`pytest -q` (`86 passed`)**, and replays recorded Call #7 offline (`quorum replay evidence/run.jsonl --call 7`). Open [docs/index.html](docs/index.html) (or [evidence/workbench.html](evidence/workbench.html)) to inspect the interactive workbench.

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


### Prove the Cortensor Route Offline (Local Stub of the Router Contract)
The public Cortensor routers answered HTTP 502/404 during the hackathon window ([evidence/probe-history.jsonl](evidence/probe-history.jsonl)), so this checks offline that the adapter keeps to the request shapes it was written against (taken from the adapter and Quorum's NOTICE, not from a published Cortensor spec):
```bash
python scripts/prove_cortensor_route.py
```
It starts [scripts/cortensor_router_stub.py](scripts/cortensor_router_stub.py) on a free local port and points the real adapter (`src/quorum/cortensor_adapter.py`) at it. The stub serves `/api/v3/delegate` + `/api/v3/validate` (and the `/api/v1/*` pair), answers with three miners (agree or split), and rejects any request body with a missing, unknown or wrong-typed field with HTTP 400 + a message. The script runs an agree case (3 delegates -> validate `VALID` -> `VERIFIED`), a split case (retry -> `UNVERIFIED`), a validator `RETRY`, the v3-404 -> v1 fallback, the full 10-claim digest with call 7 split, and the 400 schema guard: **22/22 PASS**, exit 0 ([evidence/cortensor_stub_run.txt](evidence/cortensor_stub_run.txt)); `tests/test_cortensor_stub.py` runs the same checks under `pytest`.

**Plainly: this is a stub of the contract, not the live Cortensor network.** Endpoint paths come from [NOTICE](NOTICE) section 2; the v1 and v3 field shapes are the ones the adapter sends (its four v1 delegate fields `session_id`, `prompt`, `max_tokens`, `temperature` are a subset of what the openminion Cortensor provider sends to `/api/v2/completions`); which fields are required, and their types, are inferred from the adapter and could not be confirmed against a live router.

---

## Run on Cortensor Portal

Quorum can send each miner slot to the [Cortensor Portal](https://api.cortensor.app) OpenAI-compatible API instead of the router. Each claim gets one chat call per slot, on 3 different Portal models (`oss-20b`, `qwen`, `gemma4`). Each vote records the Portal `gw-…` request id from the `x-request-id` header. A slot that times out (90 s) or hits a 429 quota falls back to the local mlx miner for that slot. It is labelled `FALLBACK` in the digest and the workbench, and is never shown as Portal output.

1. Get your own free key at https://dashboard.cortensor.app. The free plan gives a token quota per 2 h, and one digest run uses well under it.
2. Export the key in your shell. Never commit it; Quorum redacts it from every log.

```bash
export CORTENSOR_PORTAL_API_KEY="<your-portal-key>"
quorum probe                       # "portal_api": {"ok": true, "configured_models_listed": [...]}
openminion --dir "$PWD" --config .openminion/agents.portal.json doctor --check-turn --json   # agent turn on Portal gemma4
quorum digest --repo openminion/openminion --miners 3 --min-claims 10 --inject-split-call 7 \
  --approval-mode deny --offline-issues --backend portal
python scripts/portal_run_summary.py --dir evidence --command "<the command>" --start <UTC> --end <UTC>
```

`--backend portal` (or `QUORUM_BACKEND=portal`) also writes `evidence/portal_calls.jsonl`, one line per slot attempt with model, latency, request id, outcome and token usage. The recorded run (2026-12-13, 10 claims) is in [evidence/portal_calls.jsonl](evidence/portal_calls.jsonl) and [evidence/run.jsonl](evidence/run.jsonl). It used `CORTENSOR_PORTAL_MODELS=oss-20b,gemma4,oss-20b CORTENSOR_PORTAL_TIMEOUT_S=180`, because that night `qwen` timed out even at 300 s and `oss-120b` returned `router_error`. The Portal was overloaded: `gemma4` answered 10 of 12 slots (19-85 s, 6130 tokens), `oss-20b` timed out twice and its breaker then skipped it, so the other slots used the local fallback. Result: 8 calls `FALLBACK`, 2 `UNVERIFIED` (call 7 injected split, retried, denied; call 10 a real label split between Portal gemma4 and the local miner, denied), 0 `VERIFIED`. Fallback votes never count as verified; the threshold stays 0.67. The router route above stays the default (`--backend router`). `scripts/verify.sh` needs no key, because the tests use a fake Portal.

---

## Security & Hackathon Disclosures

- **OWASP LLM01 / LLM02 / LLM06:** Issue bodies truncated (`600` chars) inside fixed Pydantic schemas; read-only tools separated from `PolicyCtl`-gated `write_issue_digest`; zero secrets or API keys committed; security findings handled privately per `openminion/openminion` [SECURITY.md](https://github.com/openminion/openminion/blob/main/SECURITY.md).
- **Sponsor Attribution & Rules:** Plain-text references to "Cortensor" and "OpenMinion" imply no official endorsement; OpenMinion has no official token or staking program; DoraHacks submission only (no dedicated Hackathon #5 PR repository); acknowledges Cortensor Hackathon #5 `$COR` 50% liquid / 50% 1-month stake & KYC/OFAC terms.
- **Licenses:** Quorum code is **MIT** ([LICENSE](LICENSE)); `openminion==0.1.26` is **Apache-2.0** ([NOTICE](NOTICE)); `Space Grotesk`, `Inter`, `JetBrains Mono` are SIL OFL 1.1.

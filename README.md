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

- **Router outage ([evidence/probe-history.jsonl](evidence/probe-history.jsonl)):** across nine scheduled probes on 2026-12-12 (10:55Z-11:34Z) the public router endpoints (`router1-t0` `/api/v1/*` and `/mcp`, `router1-t1a` ping) returned `HTTP 502` in 9/9 rows (`router1-t0` `/api/v3/delegate`: 404), so the recorded run used the Portal API plus local fallback.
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

| OpenMinion 0.1 Building Block | How It Drives the Digest Workflow | Exact Call-Site `file:line` & Evidence | Live event ([evidence/sdk_events.json](evidence/sdk_events.json), session `quorum-cce24d766e`) |
|---|---|---|---|
| `APIRuntime` & `runtime_posture` | Boots SQLite, `PolicyCtl`, and 106-tool inventory (`runtime_mode: "brain"`) | [`src/quorum/agent.py#L558-L569`](src/quorum/agent.py#L558-L569) · [evidence/sdk_events.json](evidence/sdk_events.json) | `apiruntime.booted` at 2026-12-13T03:58:52Z (no run id on this event) |
| `subagent` & `Handoff` execution | Executes `worker_subagent.run()` inside isolated `SubagentRunContext` to produce typed `IssueClusterSummary` embedded in `digest.md` | [`src/quorum/agent.py#L581-L664`](src/quorum/agent.py#L581-L664) · [evidence/digest.md](evidence/digest.md) | `subagent.executed`, child run `a41ed11d…`, parent run `d7d6220b…`; note: all 7 handoffs logged `handoff.fallback_direct` |
| `ToolRegistry.execute_calls` (`READ_ONLY`) | Drives `fetch_openminion_issues` + all 10 `quorum_consensus_call` calls (`tools_executed_count: 11`) through OpenMinion's `ToolRegistry` | [`src/quorum/tools.py#L28-L62`](src/quorum/tools.py#L28-L62), [`src/quorum/agent.py#L616-L702`](src/quorum/agent.py#L616-L702) | `tool.executed` (11 events), e.g. call_id `call-fetch-quorum-cce24d766e` |
| `PolicyCtl` approval gate (`WRITE_SAFE + dangerous`) | Checks `write_issue_digest`, blocks disk write on `deny` (`Denied by policy`, `file_written: false`), grants & permits on `allow_once` | [`src/quorum/tools.py#L64-L72`](src/quorum/tools.py#L64-L72), [`src/quorum/agent.py#L735-L797`](src/quorum/agent.py#L735-L797) | `digest.write_allowed`, decision `allow_once`, grant `d0a4a959…`; deny record `decision: rejected`, `file_written: false` (in `approval_records`) |
| Durable Sessions & `quorum resume` | Restores `APIRuntime`, `plan.json`, `run.jsonl`, and `MemoryBundle`, then finishes claims `k+1..N` via `ToolRegistry.execute_calls` without duplication | [`src/quorum/agent.py#L854-L894`](src/quorum/agent.py#L854-L894) | test only (`session.turn` logged resume `False`; summary `session_resumed: False`) |
| `MemoryBundle` (`load_bundle`, `export_bundle`, `save_bundle`, `import_bundle`) | Persists weekly digest counts across sessions and recalls prior run metadata | [`src/quorum/agent.py#L490-L499`](src/quorum/agent.py#L490-L499), [`src/quorum/agent.py#L805-L821`](src/quorum/agent.py#L805-L821) | test only |
| Diagnostics & Error Contracts (`ProviderError`, `TurnTimeoutError`, `doctor --check-turn --json`) | Bounds router outages (`FALLBACK`) and turn timeouts (`TIMEOUT`), backed by committed `openminion doctor` output (`27` checks) | [`src/quorum/cortensor_adapter.py#L383-L455`](src/quorum/cortensor_adapter.py#L383-L455) · [evidence/doctor_check_turn.json](evidence/doctor_check_turn.json) | test only (doctor output: [evidence/doctor_check_turn.json](evidence/doctor_check_turn.json)) |

---

## Upstream issues filed in openminion/openminion (6)

| Issue | Building block | SDK `file:line` (0.1.26) | Repro (offline) | Fix | State |
|---|---|---|---|---|---|
| [#1131](https://github.com/openminion/openminion/issues/1131) `@tool` on an instance method never binds `self` | `@tool` decorator | `tools/decorator.py:10`, `:210` | `pytest -k test_issue_1131` | none yet | open; confirmed by maintainer ([comment](https://github.com/openminion/openminion/issues/1131#issuecomment-7669316822)): missing `self` confirmed, the method contract needs a design decision |
| [#1132](https://github.com/openminion/openminion/issues/1132) `import_bundle()` returns a summary, stores nothing, accepts any version | `MemoryBundle` | `memory/portability/bundle.py:54` | `pytest -k test_issue_1132` | [issue-1132.diff](docs/patches/upstream/issue-1132.diff) | open; confirmed by maintainer ([comment](https://github.com/openminion/openminion/issues/1132#issuecomment-7669317246)): behaviour verified, framed as an API/doc clarity report, not data loss (label `documentation`) |
| [#1133](https://github.com/openminion/openminion/issues/1133) default Cortensor `session_id=1` passes the doctor probe | Diagnostics / `doctor` | `base/config/providers.py:109`, `parser/providers.py:135`, `services/health/probes.py:164` | `pytest -k test_finding_cortensor_default_session_id_1_false_passes_probe` | [issue-1133.diff](docs/patches/upstream/issue-1133.diff) | open; confirmed by maintainer ([comment](https://github.com/openminion/openminion/issues/1133#issuecomment-7669317644)): default and probe output confirmed; changing the default is a behaviour change, not approved |
| [#1134](https://github.com/openminion/openminion/issues/1134) `APIRuntime` has `close()` but no `with` support | `APIRuntime` | `api/runtime.py:171` | `pytest -k test_finding_api_runtime_lacks_context_manager_protocol` | hunk in [openminion-0.1.26-fixes.patch](docs/patches/openminion-0.1.26-fixes.patch) | open; confirmed by maintainer ([comment](https://github.com/openminion/openminion/issues/1134#issuecomment-7669317998)): treated as an additive lifecycle proposal (label `enhancement`) |
| [#1137](https://github.com/openminion/openminion/issues/1137) ToolSpec execution: (A) watch-target denial raises out of `execute_calls`, the sibling call never runs; (B) a failed `ToolExecutionResult` is reported as ok | `ToolRegistry` | `modules/tool/runtime/registry_toolspec.py:287` (A), `:192` (B) | `pytest -k test_issue_1137` | [issue-1137.diff](docs/patches/upstream/issue-1137.diff) | open; confirmed by maintainer ([comment](https://github.com/openminion/openminion/issues/1137#issuecomment-7669316424)): both confirmed; A is not an authorization bypass (the denial holds); B passthrough not approved |
| [#1138](https://github.com/openminion/openminion/issues/1138) (A) supersede import leaves both versions active; (B) full export with `scopes=[]` drops candidates | `MemoryBundle` / memory portability | `memory/portability/merger.py`, `service.py:112` | `pytest -k test_issue_1138` | [issue-1138.diff](docs/patches/upstream/issue-1138.diff) | open; confirmed by maintainer ([comment](https://github.com/openminion/openminion/issues/1138#issuecomment-7669316031)): both cases confirmed, given priority; our patch and tests welcome as proposal evidence |

**6/6 issues independently reproduced by an openminion maintainer at dev 8744a8a (2026-12-13); fixes are proposals, not merged.** All six are still open with label `status:maintainer-investigation`; none is accepted for merge.

Two older findings are confirmations of existing issues, not new filings: the `/api/v2` URL prefix (same function as [#967](https://github.com/openminion/openminion/issues/967), `pytest -k test_finding_cortensor_openai_chat_url_retains_api_v2_prefix`) and `RuntimeTurnHandle.stream()` ignoring `timeout_s` (confirms [#872](https://github.com/openminion/openminion/issues/872), `pytest -k test_finding_runtime_turn_handle_stream_ignores_default_timeout_s`). Our old finding 1 is withdrawn: the behaviour is by design ([PR #971](https://github.com/openminion/openminion/pull/971)). Details and the dedup search: [BUILDING_BLOCKS_TESTED.md](BUILDING_BLOCKS_TESTED.md); diffs: [docs/patches/upstream/](docs/patches/upstream/README.md).

The film (recorded before the re-audit) says five bugs; the filed set is the six issues above.

---

## Quick Start (One Command Setup & Offline Replay, Zero API Keys)

```bash
./scripts/verify.sh
```
That single command creates `.venv` (`Python >= 3.11`, pinned `openminion==0.1.26`), installs editable dev dependencies, runs **`pytest -q` (`92 passed`, 2026-12-13T09:00Z)**, and replays recorded Call #7 offline (`quorum replay evidence/run.jsonl --call 7`). Open [docs/index.html](docs/index.html) (or [evidence/workbench.html](evidence/workbench.html)) to inspect the interactive workbench.

The film says 'twenty-two tests': that is the 22-check Cortensor router stub contract ([evidence/cortensor_stub_run.txt](evidence/cortensor_stub_run.txt)); the full suite is now 92 tests.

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

Quorum can send each miner slot to the [Cortensor Portal](https://api.cortensor.app) OpenAI-compatible API instead of the router. Each claim gets one chat call per slot, on 3 different Portal models (`oss-20b`, `qwen`, `gemma4`). Each vote records the Portal `gw-…` request id from the `x-request-id` header. A slot that times out (`CORTENSOR_PORTAL_TIMEOUT_S`, default 90 s; the recorded run used 180 s) or hits a 429 quota falls back to the local mlx miner for that slot. It is labelled `FALLBACK` in the digest and the workbench, and is never shown as Portal output.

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

`--backend portal` (or `QUORUM_BACKEND=portal`) also writes `evidence/portal_calls.jsonl`, one line per slot attempt with model, latency, request id, outcome and token usage. The recorded run (2026-12-13, 10 claims) is in [evidence/portal_calls.jsonl](evidence/portal_calls.jsonl) and [evidence/run.jsonl](evidence/run.jsonl). It used `CORTENSOR_PORTAL_MODELS=oss-20b,gemma4,oss-20b CORTENSOR_PORTAL_TIMEOUT_S=180`, because that night `qwen` timed out even at 300 s and `oss-120b` returned `router_error`. The Portal was overloaded: `gemma4` answered 10 of its 12 slot attempts, retries included (19-85 s, 6130 tokens), `oss-20b` timed out twice and its breaker then skipped it, so the other slots used the local fallback. Result: 8 calls `FALLBACK`, 2 `UNVERIFIED` (call 7 injected split, retried, denied; call 10 a real label split between Portal gemma4 and the local miner, denied), 0 `VERIFIED`. Fallback votes never count as verified; the threshold stays 0.67. The router route above stays the default (`--backend router`). `scripts/verify.sh` needs no key, because the tests use a fake Portal.

---

## Security & Hackathon Disclosures

- **OWASP LLM01 / LLM02 / LLM06:** Issue bodies truncated (`600` chars) inside fixed Pydantic schemas; read-only tools separated from `PolicyCtl`-gated `write_issue_digest`; zero secrets or API keys committed; security findings handled privately per `openminion/openminion` [SECURITY.md](https://github.com/openminion/openminion/blob/main/SECURITY.md).
- **Sponsor Attribution & Rules:** Plain-text references to "Cortensor" and "OpenMinion" imply no official endorsement; OpenMinion has no official token or staking program; DoraHacks submission only (no dedicated Hackathon #5 PR repository); acknowledges Cortensor Hackathon #5 `$COR` 50% liquid / 50% 1-month stake & KYC/OFAC terms.
- **Licenses:** Quorum code is **MIT** ([LICENSE](LICENSE)); `openminion==0.1.26` is **Apache-2.0** ([NOTICE](NOTICE)); `Space Grotesk`, `Inter`, `JetBrains Mono` are SIL OFL 1.1.

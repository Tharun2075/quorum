<p align="left">
  <img src="docs/quorum-mark.svg" width="96" height="96" alt="Quorum three-circle consensus mark" />
</p>

# Quorum: consensus-gated agent, 3 models must agree or the claim ships UNVERIFIED

**Film (2:43):** [youtu.be/dbUpDB7L1NA](https://youtu.be/dbUpDB7L1NA)

**Bugs found in OpenMinion: ten.** 9 public issues, all confirmed by the maintainer and still open, and 1 private security report. One docs PR is merged ([#1156](https://github.com/openminion/openminion/pull/1156)); docs PR [#1155](https://github.com/openminion/openminion/pull/1155) is accepted in review, not merged. The code fix plans were revised after review and are still proposals.

## Call 7: split -> retry -> deny -> UNVERIFIED

From the recorded local run `quorum-708e2f73cc` on 2026-12-14 ([evidence/run.jsonl](evidence/run.jsonl), [evidence/sdk_events.json](evidence/sdk_events.json), [evidence/digest.md](evidence/digest.md)): 3 local miners on 3 different model families, issues fetched live from the GitHub API (`openminion/openminion`, 30 issues, fetched `2026-12-14T19:24:56Z`), 10 claims, `9` VERIFIED, `1` UNVERIFIED, `0` FALLBACK, `0` TIMEOUT. Call 7 (`cluster-memory_and_runtime-2`) is the injected test split (`--inject-split-call 7`).

<!-- gen:split -->

| Step | What happened | Evidence |
|---|---|---|
| 1. Ask 3 miners | `mlx-community/Qwen2.5-VL-7B-Instruct-8bit` labels the claim `memory_and_runtime`; `mlx-community/gemma-4-e4b-it-8bit` labels the claim `ci_and_release`; `mlx-community/Qwen3-8B-4bit` labels the claim `tools_and_security` | `run.jsonl` call 7 `miners` |
| 2. Split | `miner decision split (score=0.20 < threshold=0.67; majority label=memory_and_runtime; dissenting=local-m2-injected=ci_and_release, local-m3-injected=tools_and_security)` | `disagreement_reason` |
| 3. Retry once | asked all 3 miners again; still below threshold | `retried: true`, `retry_miners` |
| 4. Deny | OpenMinion PolicyCtl says `REQUIRE_CONFIRM`; operator answer `deny`; this claim is held in [held_claims.md](evidence/held_claims.md) and kept out of `gated_verified_digest.md`, while the VERIFIED rows are still written there | `approval_decision: deny`, `approval_id: apr-cluster-memory_and_runtime-2-365a33` |
| 5. UNVERIFIED | claim listed in `digest.md` stamped `UNVERIFIED` with all 3 miner outputs attached; never shown as settled | `status: UNVERIFIED`, [evidence/digest.md](evidence/digest.md) |

<!-- /gen:split -->

Only a claim whose status is `VERIFIED` may open the gated digest write; `TIMEOUT`, `FALLBACK`, errors and unknown statuses count as unverified. The claim summary itself runs through an OpenMinion `Agent(output_type=IssueClusterSummary, approval_callback=...)`: the SDK validates the structured output, and malformed output is rejected. The miner Decision now also carries two **voted** fields: `priority` (a priority-only dissent does not hold the claim; it marks it "priority disputed") and `next_action` (weight 0.15), so a maintainer sees `P2 3/3` or `P3 2/3` next to every claim.

### Per-call table for the local run (`quorum-708e2f73cc`)

<!-- gen:calls -->

| Call | Claim | Status | Score | Priority (votes) | Retried | Approval |
|---:|---|---|---:|---|---|---|
| 1 | `cluster-providers_and_llm` | VERIFIED | 0.79 | P2 (2/3) | no | `not_needed` |
| 2 | `cluster-providers_and_llm-2` | VERIFIED | 1.00 | P2 (3/3) | no | `not_needed` |
| 3 | `cluster-cli_and_doctor` | VERIFIED | 0.98 | P3 (2/3), disputed | no | `not_needed` |
| 4 | `cluster-config_and_storage` | VERIFIED | 0.97 | P2 (3/3) | no | `not_needed` |
| 5 | `cluster-tools_and_security` | VERIFIED | 0.96 | P2 (2/3), disputed | no | `not_needed` |
| 6 | `cluster-memory_and_runtime` | VERIFIED | 0.96 | P2 (2/3), disputed | no | `not_needed` |
| 7 | `cluster-memory_and_runtime-2` | UNVERIFIED | 0.20 | P2 (1/3) | yes | `deny` |
| 8 | `cluster-memory_and_runtime-3` | VERIFIED | 0.98 | P2 (3/3) | no | `not_needed` |
| 9 | `cluster-memory_and_runtime-4` | VERIFIED | 0.99 | P2 (3/3) | no | `not_needed` |
| 10 | `cluster-docs_and_dx` | VERIFIED | 0.98 | P2 (3/3) | no | `not_needed` |

<!-- /gen:calls -->

Scores are rounded from `evidence/run.jsonl`; the threshold is `0.67`. The Maintainer Triage Matrix in [evidence/digest.md](evidence/digest.md) follows each cluster's own claim: a VERIFIED cluster is `TRIAGED`, and a split issue inside it is listed as "held for review" instead of turning the whole cluster to HOLD.

### The gate, per claim (live local runs)

- **Per claim:** Per-claim gate, headline run (`quorum-708e2f73cc`): `9` VERIFIED/OVERRIDDEN rows written to [gated_verified_digest.md](evidence/gated_verified_digest.md), `1` split claim(s) held for review in [held_claims.md](evidence/held_claims.md). Split claims are never dropped and never shown as settled; with no writable row, the gated write is refused.
- **Allowed:** [evidence/live-local-gated-write/](evidence/live-local-gated-write/) (4 claims, `4/4` VERIFIED, `--stop-after 4 --skip-sdk-turn`): event `tool.approval_allowed_and_written`, grant `bcf075cb-44fd-4a06-b270-b70f771d2ea0`, file [evidence/live-local-gated-write/gated_verified_digest.md](evidence/live-local-gated-write/gated_verified_digest.md), `gated_write_permitted: true`.

### Resume, live

[evidence/live-local-resume/](evidence/live-local-resume/) (session `quorum-b912d10d9d`): the digest was paused after 5 claims (`--stop-after 5`), then `quorum resume quorum-b912d10d9d --sdk-turn` finished it: `10` claims, `0` duplicate `claim_id`s, `6` VERIFIED, `4` UNVERIFIED, `sdk_events.json` summary `session_resumed: true`, 2 parent turns.

### Handoff: `4` dispatched by the parent model

The parent `Agent` (local `Qwen3-8B-4bit`, native tool calls) called the `delegate_cluster_summary` tool itself: `4` `handoff.dispatched` events in [evidence/sdk_events.json](evidence/sdk_events.json), each with the parent run id and the child run id (first one: parent `2757c6525af34a3fbb7db5f5d4f62e67`, child `460731311f114bd2bf643d494d7a8d9b`), and `2` `handoff.parent_direct`. The `Handoff` is gated: an `approval_callback` allows only `delegate_cluster_summary`; every other tool the parent tries is refused.

**Demo workload: weekly triage of `openminion/openminion` issues** (OpenMinion 0.1 + Cortensor).

> **Three independent models must agree before the agent believes itself.**  
> **Workflow replaced:** Replaces manual weekly GitHub issue triage and summary review for OpenMinion and Cortensor maintainers with a severity-ranked Maintainer Triage Matrix and consensus-gated, offline-replayable digest ([evidence/digest.md](evidence/digest.md)).  
> **Transparency Notice:** Outputs produced by Quorum are **AI-generated** and **not professional advice** (not legal, security, or financial advice).

---

## Earlier hosted Portal run (Session `quorum-cce24d766e`, archived in `evidence/portal-cce24d766e/`)

The headline run above is local. This section keeps the **earlier hosted Portal run** (2026-12-13, session `quorum-cce24d766e`, files in [evidence/portal-cce24d766e/](evidence/portal-cce24d766e/)) unchanged, with its own numbers. Per official Cortensor Hackathon #5 rules: ***"Portal is optional for qualification while access and capacity are limited ... Participants without access will not be penalized."*** Quorum implements the full Cortensor `/delegate` + `/validate` multi-miner consensus contract (`tests/test_quorum.py`), can send each miner slot to the Cortensor Portal (see [Run on Cortensor Portal](#run-on-cortensor-portal)), and ships tested outage resilience as a first-class feature:

- **Router outage ([evidence/probe-history.jsonl](evidence/probe-history.jsonl)):** across nine scheduled probes on 2026-12-12 (10:55Z-11:34Z) the public router endpoints (`router1-t0` `/api/v1/*` and `/mcp`, `router1-t1a` ping) returned `HTTP 502` in 9/9 rows (`router1-t0` `/api/v3/delegate`: 404), so the earlier hosted Portal run used the Portal API plus local stand-in.
- **Portal votes:** in the earlier hosted Portal run, `7` final votes came from Cortensor Portal `gemma4` (each with its `gw-…` request id from `x-request-id`). Portal `oss-20b` timed out after 180 s, so its slots ran on local open models; two `gemma4` calls also timed out (Calls 1 and 4). Every stand-in vote is stamped `FALLBACK` ([evidence/portal_calls.jsonl](evidence/portal_calls.jsonl)).
- **Local miners (three distinct models, not repeated samples):** `mlx-qwen2.5-vl-7b-instruct-8bit`, `mlx-community/gemma-4-e4b-it-8bit`, `mlx-community/Qwen3-8B-4bit`.
- **Result:** `10` claims, `0` VERIFIED, `8` FALLBACK (all three votes agreed, but a stand-in vote means never `VERIFIED`), `2` UNVERIFIED (Call 7 injected split, Call 10 natural split; both retried once, denied at the approval gate, so the gated digest was not written; both claims are stamped `UNVERIFIED` in `digest.md`). Mean agreement `0.840`. Run files: [evidence/portal-cce24d766e/run.jsonl](evidence/portal-cce24d766e/run.jsonl) and [evidence/portal_calls.jsonl](evidence/portal_calls.jsonl) (the Portal slot log, which stays at the `evidence/` top level).

---

## Per-Call Miner Disagreement Table (earlier hosted Portal run, `quorum-cce24d766e`)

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

Full artifacts of the earlier hosted Portal run: [evidence/portal-cce24d766e/digest.md](evidence/portal-cce24d766e/digest.md) · [evidence/portal-cce24d766e/disagreement_table.md](evidence/portal-cce24d766e/disagreement_table.md) · [evidence/portal-cce24d766e/sdk_events.json](evidence/portal-cce24d766e/sdk_events.json) · [evidence/portal-cce24d766e/workbench.html](evidence/portal-cce24d766e/workbench.html). Headline local run: [evidence/digest.md](evidence/digest.md) (with **Maintainer Triage Matrix**) · [evidence/disagreement_table.md](evidence/disagreement_table.md) · [evidence/sdk_events.json](evidence/sdk_events.json) · [evidence/workbench.html](evidence/workbench.html) / [docs/index.html](docs/index.html)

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

<!-- gen:sdk -->

| OpenMinion 0.1 Building Block | How It Drives the Digest Workflow | Exact Call-Site `file:line` & Evidence | Live event ([evidence/sdk_events.json](evidence/sdk_events.json), session `quorum-708e2f73cc`) |
|---|---|---|---|
| `APIRuntime` & `runtime_posture` | Boots SQLite, `PolicyCtl`, and 106-tool inventory (`runtime_mode: "brain"`) | [`src/quorum/agent.py#L1423-L1446`](src/quorum/agent.py#L1423-L1446) · [evidence/sdk_events.json](evidence/sdk_events.json) | `apiruntime.booted` at 2026-12-14T19:24:58Z (no run id on this event) |
| `subagent` & `Handoff` execution | Executes `worker_subagent.run()` inside isolated `SubagentRunContext` to produce typed `IssueClusterSummary` embedded in `digest.md` | [`src/quorum/agent.py#L1470-L1514`](src/quorum/agent.py#L1470-L1514) · [evidence/digest.md](evidence/digest.md) | `4` `handoff.dispatched` (parent + child run ids), `2` `handoff.parent_direct` |
| `ToolRegistry.execute_calls` (`READ_ONLY`) | Drives `fetch_openminion_issues` + all 10 `quorum_consensus_call` calls (`tools_executed_count: 12`) through OpenMinion's `ToolRegistry` | [`src/quorum/tools.py#L38-L91`](src/quorum/tools.py#L38-L91), [`src/quorum/agent.py#L1530-L1541`](src/quorum/agent.py#L1530-L1541) | `tool.executed` (11 events) |
| `PolicyCtl` approval gate, per claim (`WRITE_SAFE + dangerous`) | Checks `write_issue_digest`; the gated file gets only VERIFIED rows (OVERRIDDEN rows marked as operator overrides); split claims are held in `held_claims.md`, never dropped and never shown as settled; with no writable row the write is refused | [`src/quorum/tools.py#L93-L104`](src/quorum/tools.py#L93-L104), [`src/quorum/agent.py#L682-L828`](src/quorum/agent.py#L682-L828) | Per-claim gate, headline run (`quorum-708e2f73cc`): `9` VERIFIED/OVERRIDDEN rows written to [gated_verified_digest.md](evidence/gated_verified_digest.md), `1` split claim(s) held for review in [held_claims.md](evidence/held_claims.md); event `claims.held_for_review` (1) |
| `PolicyCtl` approval gate, allowed | Same check with 4/4 VERIFIED claims: `REQUIRE_CONFIRM` becomes `ALLOW` and the gated file is written | same call sites | [evidence/live-local-gated-write/](evidence/live-local-gated-write/): event `tool.approval_allowed_and_written`, grant `bcf075cb…`, [gated_verified_digest.md](evidence/live-local-gated-write/gated_verified_digest.md), `gated_write_permitted: true` |
| Durable Sessions & `quorum resume` | Restores `APIRuntime`, `plan.json`, `run.jsonl`, and `MemoryBundle`, then finishes claims `k+1..N` via `ToolRegistry.execute_calls` without duplication | [`src/quorum/agent.py#L1751-L1790`](src/quorum/agent.py#L1751-L1790) | **Live:** [evidence/live-local-resume/](evidence/live-local-resume/), session `quorum-b912d10d9d`, paused after 5 claims then `quorum resume --sdk-turn`: `session_resumed: true`, 10 claims, `0` duplicate `claim_id`s |
| `MemoryBundle` (`load_bundle`, `export_bundle`, `save_bundle`, `import_bundle`) | Persists weekly digest counts across sessions and recalls prior run metadata | [`src/quorum/agent.py#L1327-L1329`](src/quorum/agent.py#L1327-L1329), [`src/quorum/agent.py#L1701-L1719`](src/quorum/agent.py#L1701-L1719) | **Local run** (three distinct local open models, not the live router): [evidence/live-local-tworun/](evidence/live-local-tworun/), run 1 `memory.saved`, run 2 session `quorum-7dc9f2ce8f` `memory.loaded` (run 1's 10 claim statuses) then `memory.saved`; its 1 split claims replayed with `allow_once` are `OVERRIDDEN`, and its digest lists 1 cluster(s) whose status changed |
| Diagnostics & Error Contracts (`ProviderError`, `TurnTimeoutError`, `doctor --check-turn --json`) | Bounds router outages (`FALLBACK`) and turn timeouts (`TIMEOUT`), backed by committed `openminion doctor` output (`27` checks) | [`src/quorum/cortensor_adapter.py#L460-L552`](src/quorum/cortensor_adapter.py#L460-L552) · [evidence/doctor_check_turn.json](evidence/doctor_check_turn.json) | **Local run:** `diagnostics.probe` `runtime.bootstrap` = `ok` in both runs of [evidence/live-local-tworun/](evidence/live-local-tworun/); doctor output: [evidence/doctor_check_turn.json](evidence/doctor_check_turn.json) |

<!-- /gen:sdk -->

---

## Upstream issues filed in openminion/openminion (9)

| Issue | Building block | State |
|---|---|---|
| [#1131](https://github.com/openminion/openminion/issues/1131) `@tool` on an instance method never binds `self` | `@tool` decorator | open; confirmed by maintainer ([comment](https://github.com/openminion/openminion/issues/1131#issuecomment-7669316822)): missing `self` confirmed, the method contract needs a design decision. The maintainer asked for a comparison of refusing against explicit binding, so we offer both as proposals (`issue-1131-refuse.diff`, `issue-1131-bind.diff`); our revised proposal awaits the maintainer, the name-based refusal is withdrawn and nothing is accepted |
| [#1132](https://github.com/openminion/openminion/issues/1132) `import_bundle()` returns a summary, stores nothing, accepts any version | `MemoryBundle` | open; confirmed by maintainer ([comment](https://github.com/openminion/openminion/issues/1132#issuecomment-7669317246)): behaviour verified, framed as an API/doc clarity report, not data loss (label `documentation`). Our docs PR [#1155](https://github.com/openminion/openminion/pull/1155) was accepted in review as a source/doc correction ([review](https://github.com/openminion/openminion/pull/1155#pullrequestreview-6328331595)); it is **not merged** (open, mergeable, waiting for the maintainer's final checks and merge). |
| [#1133](https://github.com/openminion/openminion/issues/1133) default Cortensor `session_id=1` passes the doctor probe | Diagnostics / `doctor` | open; confirmed by maintainer ([comment](https://github.com/openminion/openminion/issues/1133#issuecomment-7669317644)): default and probe output confirmed; changing the default is a behaviour change, not approved, so our code proposal keeps the default and only records whether it was set. Our docs PR [#1156](https://github.com/openminion/openminion/pull/1156) was **merged** into `dev` on 2026-12-14 ([maintainer note](https://github.com/openminion/openminion/issues/1133#issuecomment-7699026135)); the issue stays open with label `status:awaiting-release`. |
| [#1134](https://github.com/openminion/openminion/issues/1134) `APIRuntime` has `close()` but no `with` support | `APIRuntime` | open; confirmed by maintainer ([comment](https://github.com/openminion/openminion/issues/1134#issuecomment-7669317998)): treated as an additive lifecycle proposal (label `enhancement`); the context-manager API is a scope proposal, not authorized. Our diff is offered in that proposal-first shape (`issue-1134.diff`), awaiting the maintainer |
| [#1137](https://github.com/openminion/openminion/issues/1137) ToolSpec execution: (A) watch-target denial raises out of `execute_calls`, the sibling call never runs; (B) a failed `ToolExecutionResult` is reported as ok | `ToolRegistry` | open; confirmed by maintainer ([comment](https://github.com/openminion/openminion/issues/1137#issuecomment-7669316424)): both confirmed; A is not an authorization bypass (the denial holds); B passthrough not approved. The maintainer asked for two behaviour decisions, not a cleanup, so the proposal is split into `issue-1137a.diff` and `issue-1137b.diff`, awaiting the maintainer |
| [#1138](https://github.com/openminion/openminion/issues/1138) (A) supersede import leaves both versions active; (B) full export with `scopes=[]` drops candidates | `MemoryBundle` / memory portability | open; confirmed by maintainer ([comment](https://github.com/openminion/openminion/issues/1138#issuecomment-7669316031)): both cases confirmed, given priority; our patch and tests welcome as proposal evidence. Our revised proposals (`issue-1138a.diff`, `issue-1138b.diff`; the maintainer asked for two bounded proposals) are posted and await the maintainer; nothing is merged |
| [#1150](https://github.com/openminion/openminion/issues/1150) ToolSpec handler that raises is run a second time with (ctx, args) swapped | ToolSpec execution | open; confirmed by maintainer ([comment](https://github.com/openminion/openminion/issues/1150#issuecomment-7686223007)); the corrected caller map was found useful, our revised proposal awaits the maintainer |
| [#1151](https://github.com/openminion/openminion/issues/1151) `subagent(deadline_iso=...)` is checked once at build time; later runs ignore the deadline | `subagent` deadline | open; confirmed by maintainer ([comment](https://github.com/openminion/openminion/issues/1151#issuecomment-7686279912)); the revised table that separates grant expiry from timeout awaits the maintainer |
| [#1152](https://github.com/openminion/openminion/issues/1152) judge phase hint filter drops `available_memory_refs`, so a cited memory ref can never validate | `brain(closure)` judge phase | open; confirmed by maintainer ([comment](https://github.com/openminion/openminion/issues/1152#issuecomment-7690941770)) |

One row per anchor; `file:line`, fix status and test for every issue come only from this generated table:

<!-- gen:anchors -->

| Issue | Symbol | `file:line` in openminion 0.1.26 | Fix status | Maintainer-acceptable as is | Test that pins the bug |
|---|---|---|---|---|---|
| [#1131](https://github.com/openminion/openminion/issues/1131) | `def tool(` | `src/openminion/tools/decorator.py:276` | fixed in `quorum-fixes.patch` hunk `-272,6`: binds `self` for methods; `issue-1131-bind.diff`, `issue-1131-refuse.diff`; open upstream, proposal only (not merged, not approved) | no: The `quorum-fixes.patch` descriptor hunk is our local fix only and is not proposed upstream; the maintainer asked to compare a refusal with explicit binding, which `issue-1131-refuse.diff` and `issue-1131-bind.diff` do (see the per-issue table). | `tests/test_upstream_issues.py::test_issue_1131_tool_decorator_on_instance_method_never_binds_self` |
| [#1131](https://github.com/openminion/openminion/issues/1131) | `def _wrap(` | `src/openminion/tools/decorator.py:340` | fixed in `quorum-fixes.patch` hunk `-337,16`: binds `self` for methods; `issue-1131-bind.diff`, `issue-1131-refuse.diff`; open upstream, proposal only (not merged, not approved) | no: The `quorum-fixes.patch` descriptor hunk is our local fix only and is not proposed upstream; the maintainer asked to compare a refusal with explicit binding, which `issue-1131-refuse.diff` and `issue-1131-bind.diff` do (see the per-issue table). | `tests/test_upstream_issues.py::test_issue_1131_tool_decorator_on_instance_method_never_binds_self` |
| [#1132](https://github.com/openminion/openminion/issues/1132) | `trust_mode: str = "direct",` | `src/openminion/modules/memory/portability/bundle.py:57` | fixed in `quorum-fixes.patch` hunk `-56,6`: docstring only: says it never applies and points to `MemoryService.import_bundle_snapshot`; `issue-1132.diff`; open upstream, proposal only (not merged, not approved) | yes: The proposal shape matches the maintainer's request (wireindevice, 2026-12-13: "Please frame the proposal around making the planning-versus-applying boundary clear and pointing to the existing MemoryService snapshot import path"): the diff is docstring-only, with no new result field and no version check. Proposal review only, not merged. | `tests/test_upstream_issues.py::test_issue_1132_import_bundle_reports_items_but_stores_nothing` |
| [#1133](https://github.com/openminion/openminion/issues/1133) | `session_id: int = 1` | `src/openminion/base/config/providers.py:109` | fixed in `quorum-fixes.patch` hunk `-107,6`: default `session_id` stays 1; records whether it was set explicitly; `issue-1133.diff`; open upstream, proposal only (not merged, not approved) | no: The `quorum-fixes.patch` hunk is our local fix only; the upstream proposal is `issue-1133.diff`, which keeps the default 1 (see the per-issue table). | `tests/test_sdk_findings.py::test_finding_cortensor_default_session_id_1_false_passes_probe` |
| [#1133](https://github.com/openminion/openminion/issues/1133) | `def _resolve_cortensor_session_candidates(` | `src/openminion/services/health/probes.py:318` | fixed in `quorum-fixes.patch` hunk `-318,8`: probe reports a defaulted session as not configured; `issue-1133.diff`; open upstream, proposal only (not merged, not approved) | no: The `quorum-fixes.patch` hunk is our local fix only; the upstream proposal is `issue-1133.diff`, which keeps the default 1 (see the per-issue table). | `tests/test_sdk_findings.py::test_finding_cortensor_default_session_id_1_false_passes_probe` |
| [#1134](https://github.com/openminion/openminion/issues/1134) | `class RuntimeBootstrapMixin` | `src/openminion/api/core/bootstrap.py:197` | fixed in `quorum-fixes.patch` hunk `-195,6`: adds `__enter__`/`__exit__` to the bootstrap mixin; `issue-1134.diff`; open upstream, proposal only (not merged, not approved) | no: The `quorum-fixes.patch` mixin hunk is our local fix only; the upstream proposal is `issue-1134.diff` on `APIRuntime` itself (see the per-issue table). | `tests/test_sdk_findings.py::test_finding_api_runtime_lacks_context_manager_protocol` |
| [#1137](https://github.com/openminion/openminion/issues/1137) | `def _tool_result_from_payload(` | `src/openminion/modules/tool/runtime/registry_toolspec.py:192` | fixed in `quorum-fixes.patch` hunk `-190,6`: (B) rejects a handler's `ToolExecutionResult` return; `issue-1137a.diff`, `issue-1137b.diff`; open upstream, proposal only (not merged, not approved) | no: The `quorum-fixes.patch` hunks are our local fix only; the upstream proposal is split into `issue-1137a.diff` and `issue-1137b.diff` (see the per-issue table). | `tests/test_upstream_issues.py::test_issue_1137b_failed_tool_execution_result_reported_as_ok` |
| [#1137](https://github.com/openminion/openminion/issues/1137) | `enforce_watch_target_binding(` | `src/openminion/modules/tool/runtime/registry_toolspec.py:287` | fixed in `quorum-fixes.patch` hunk `-284,7`: (A) binding mismatch returns the existing denial before effects; `issue-1137a.diff`, `issue-1137b.diff`; open upstream, proposal only (not merged, not approved) | no: The `quorum-fixes.patch` hunks are our local fix only; the upstream proposal is split into `issue-1137a.diff` and `issue-1137b.diff` (see the per-issue table). | `tests/test_upstream_issues.py::test_issue_1137a_watch_target_mismatch_raises_out_of_execute_calls` |
| [#1138 part A](https://github.com/openminion/openminion/issues/1138) | `"normalized_key_conflict"` | `src/openminion/modules/memory/portability/merger.py:374` | fixed in `quorum-fixes.patch` hunk `-365,14`: (A) supersede only on an exact-id conflict; error/skip/dry-run unchanged; `issue-1138a.diff`; open upstream, proposal only (not merged, not approved) | yes: The proposal shape matches the maintainer's request (wireindevice, 2026-12-13: "Please provide two bounded existing-owner proposals"; "We have not accepted unconditional `supersede_by_contradiction` or a backend-wide query change"): part A alone, supersede only on an exact-id conflict in preserve mode, error/skip/dry-run, identical re-import and the normalized-key path unchanged. Proposal review only, not merged. | `tests/test_upstream_issues.py::test_issue_1138a_supersede_import_leaves_both_versions_active` |
| [#1138 part A](https://github.com/openminion/openminion/issues/1138) | `supersede_by_contradiction(` | `src/openminion/modules/memory/portability/merger.py:395` | fixed in `quorum-fixes.patch` hunk `-389,19`: (A) supersede only on an exact-id conflict; error/skip/dry-run unchanged; `issue-1138a.diff`; open upstream, proposal only (not merged, not approved) | yes: The proposal shape matches the maintainer's request (wireindevice, 2026-12-13: "Please provide two bounded existing-owner proposals"; "We have not accepted unconditional `supersede_by_contradiction` or a backend-wide query change"): part A alone, supersede only on an exact-id conflict in preserve mode, error/skip/dry-run, identical re-import and the normalized-key path unchanged. Proposal review only, not merged. | `tests/test_upstream_issues.py::test_issue_1138a_supersede_import_leaves_both_versions_active` |
| [#1138 part B](https://github.com/openminion/openminion/issues/1138) | `if not include_candidates:` | `src/openminion/modules/memory/portability/service.py:118` | fixed in `quorum-fixes.patch` hunk `-117,6`: (B) `scopes=[]` lists candidates through the existing `candidate_list`; `issue-1138b.diff`; open upstream, proposal only (not merged, not approved) | yes: The proposal shape matches the maintainer's request (wireindevice, 2026-12-13: "Please provide two bounded existing-owner proposals"; "We have not accepted unconditional `supersede_by_contradiction` or a backend-wide query change"; "preserve candidate status/scope filtering and include_candidates=False, and identify the existing all-scope store API"): part B alone, uses the existing `candidate_list` API with no scope filter (implemented by the sqlite, memory, remote and builtin backends; the none backend returns []), no backend change, include_candidates=False still returns []. Proposal review only, not merged. | `tests/test_upstream_issues.py::test_issue_1138b_full_export_empty_scopes_drops_candidates` |
| [#1150](https://github.com/openminion/openminion/issues/1150) | `return handler(runtime_ctx, arguments)` | `src/openminion/modules/tool/runtime/registry_toolspec.py:384` | fixed in `quorum-fixes.patch` hunk `-377,13`: calls an unresolved-order handler once as `handler(arguments, runtime_ctx)`; no swapped retry; `issue-1150.diff`; open upstream, proposal only (not merged, not approved) | no: Proposal only (not merged, not approved): the issue is labelled status:maintainer-investigation, with implementation approval and delivery ETA held under the standing core decision. The diff covers the swapped-argument retry only. | `tests/test_upstream_issues.py::test_issue_1150_ambiguous_handler_that_raises_is_invoked_twice` |
| [#1151](https://github.com/openminion/openminion/issues/1151) | `+ timedelta(seconds=template.timeout_seconds or 900)` | `src/openminion/api/handoff.py:342` | fixed in `quorum-fixes.patch` hunk `-337,10`: caps the delegated-memory grant expiry at the absolute deadline (grant only; the frozen payload timeout is not covered); `issue-1151.diff`; open upstream, proposal only (not merged, not approved) | no: Proposal only (not merged, not approved): the issue is labelled status:maintainer-investigation, with implementation approval and delivery ETA held under the standing core decision. The diff covers the grant expiry only. | `tests/test_upstream_issues.py::test_issue_1151_delegated_memory_grant_outlives_the_absolute_deadline` |
| [#1152](https://github.com/openminion/openminion/issues/1152) | `"applied_turn_steering",` | `src/openminion/modules/brain/runtime/context.py:104` | fixed in `quorum-fixes.patch` hunk `-102,6`: adds `available_memory_refs` to the judge phase hint allowlist; `issue-1152.diff`; open upstream, proposal only (not merged, not approved) | no: Proposal only (not merged, not approved): the issue is labelled status:maintainer-investigation, with implementation approval and delivery ETA held under the standing core decision. The diff covers the judge phase hint only. | `tests/test_upstream_issues.py::test_issue_1152_judge_phase_hint_filter_drops_available_memory_refs` |
| Finding 2 (confirms [#967](https://github.com/openminion/openminion/issues/967)) | `return f"{normalized}/chat/completions"` | `src/openminion/modules/llm/providers/cortensor/adapter.py:839` | fixed in `quorum-fixes.patch` hunk `-836,6`: drops the `/api/v2` prefix; no per-issue diff; not filed | n/a (not filed upstream) | `tests/test_sdk_findings.py::test_finding_cortensor_openai_chat_url_retains_api_v2_prefix` |
| Finding 3 (confirms [#872](https://github.com/openminion/openminion/issues/872)) | `def stream(` | `src/openminion/services/runtime/ingress/types.py:94` | fixed in `quorum-fixes.patch` hunk `-92,7`: passes the default `timeout_s`; no per-issue diff; not filed | n/a (not filed upstream) | `tests/test_sdk_findings.py::test_finding_runtime_turn_handle_stream_ignores_default_timeout_s` |

Generated by `scripts/gen_docs.py` from the hunk headers of `docs/patches/upstream/quorum-fixes.patch` (each fix text is checked against a token in the patch's added lines) and `docs/patches/upstream/acceptability.json` (our reading of each maintainer comment); `tests/test_w8_anchor_table.py` checks each line holds its symbol in the installed 0.1.26.

<!-- /gen:anchors -->

**9/9 public issues independently confirmed by an openminion maintainer (6 at dev 8744a8a on 2026-12-13, then #1150, #1151, #1152).** All nine are still open. One docs PR is merged ([#1156](https://github.com/openminion/openminion/pull/1156), for #1133, now `status:awaiting-release`); docs PR [#1155](https://github.com/openminion/openminion/pull/1155) (for #1132) is accepted in review but not merged. The code fixes stay proposals: the fix plans were revised after maintainer review and none is approved or merged. One more finding went to the maintainer as a private security report (count only).

**One bundle:** [docs/patches/upstream/quorum-fixes.patch](docs/patches/upstream/quorum-fixes.patch) holds every fix above plus findings 2 and 3; `git apply --check` is clean on `openminion==0.1.26` (`tests/test_w7_patch_bundle.py` checks it every run). Apply from an openminion 0.1.26 source checkout: `git apply --check quorum-fixes.patch && git apply quorum-fixes.patch`. Table of issue, file:line and test: [docs/patches/upstream/README.md](docs/patches/upstream/README.md).

Two older findings are confirmations of existing issues, not new filings: the `/api/v2` URL prefix (same function as [#967](https://github.com/openminion/openminion/issues/967), `pytest -k test_finding_cortensor_openai_chat_url_retains_api_v2_prefix`) and `RuntimeTurnHandle.stream()` ignoring `timeout_s` (confirms [#872](https://github.com/openminion/openminion/issues/872), `pytest -k test_finding_runtime_turn_handle_stream_ignores_default_timeout_s`). Our old finding 1 is withdrawn: the behaviour is by design ([PR #971](https://github.com/openminion/openminion/pull/971)). Details and the dedup search: [BUILDING_BLOCKS_TESTED.md](BUILDING_BLOCKS_TESTED.md); diffs: [docs/patches/upstream/](docs/patches/upstream/README.md).

The film says ten bugs: nine public issues (all in the table above) and one private security report. The anchor table lists the first six, which our patch covers.

---

## Quick Start (One Command Setup & Offline Replay, Zero API Keys)

```bash
./scripts/verify.sh
```
That single command creates `.venv` (`Python >= 3.11`, pinned `openminion==0.1.26`), installs editable dev dependencies, runs **`pytest -q` (`204 passed`, 2026-12-14)**, and replays recorded Call #7 offline (`quorum replay evidence/run.jsonl --call 7`). Open [docs/index.html](docs/index.html) (or [evidence/workbench.html](evidence/workbench.html)) to inspect the interactive workbench.

Clean-clone timing: `./scripts/verify.sh` took 106.52 s wall time on a fresh clone with Python 3.11.17, exit 0 ([evidence/clean-clone-timing.txt](evidence/clean-clone-timing.txt)); that is the offline router/local path. `--backend portal` was not timed on a clean clone.

The film says 'twenty-two tests': that is the 22-check Cortensor router stub contract ([evidence/cortensor_stub_run.txt](evidence/cortensor_stub_run.txt)); the full suite is now 204 tests.

### Run Live With 3 Distinct Local Open Models (Ollama or MLX) or Cortensor Portal Key
M1 (MLX, port `8082`) is Hugging Face `mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, the id `.openminion/agents.json` uses. Download it once with `huggingface-cli download mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, then either use that id or point `QUORUM_M1_MODEL` at a local copy (the launcher default is that same Hugging Face id). M2/M3 are `mlx-community/gemma-4-e4b-it-8bit` and `mlx-community/Qwen3-8B-4bit`; the Ollama path pulls `qwen2.5:7b`, `gemma3:4b`, `qwen3:8b`.
The MLX path also starts the OpenMinion closure judge when `llama-server` is installed (`brew install llama.cpp`): llama-server on `8093` serves `unsloth/Qwen3-30B-A3B-Instruct-2507-GGUF:Q4_K_M` (Apache-2.0, ~18.6 GB, set `QUORUM_JUDGE_GGUF` to a local file) as model `quorum-judge`, and `quorum.judge_router` on `8094` becomes `QUORUM_LOCAL_BASE_URL`. The launcher exports `OPENMINION_BRAIN_REFLECT_MODEL=quorum-judge`; because OpenMinion's provider bridge still sends that call under the agent model, the router spots the judge by its forced ClosureJudgment schema (`satisfied` + `next_action`), so the judge's `submit_output` call is answered with grammar-constrained JSON (`memory_use_refs` kept empty) while every other agent call goes unchanged to m3 on `8092`. Without llama-server the judge stays on m3.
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
quorum digest --repo openminion/openminion --miners 3 --min-claims 10 --inject-split-call 7 --approval-mode deny
# add --offline-issues to read the bundled issue fixture instead of live GitHub
```


### Prove the Cortensor Route Offline (Local Stub of the Router Contract)
The public Cortensor routers answered HTTP 502/404 during the hackathon window ([evidence/probe-history.jsonl](evidence/probe-history.jsonl)), so this checks offline that the adapter keeps to the request shapes it was written against (taken from the adapter and Quorum's NOTICE, not from a published field-level Cortensor spec; the public docs name the endpoints and the v3 `consensus` block only, and each field in [scripts/cortensor_router_stub.py](scripts/cortensor_router_stub.py) is marked documented or "not in public docs"):
```bash
python scripts/prove_cortensor_route.py
```
It starts [scripts/cortensor_router_stub.py](scripts/cortensor_router_stub.py) on a free local port and points the real adapter (`src/quorum/cortensor_adapter.py`) at it. The stub serves `/api/v3/delegate` + `/api/v3/validate` (and the `/api/v1/*` pair), answers with three miners (agree or split), and rejects any request body with a missing, unknown or wrong-typed field with HTTP 400 + a message. The script runs an agree case (3 delegates -> validate `VALID` -> `VERIFIED`), a split case (retry -> `UNVERIFIED`), a validator `RETRY`, the v3-404 -> v1 fallback, the full 10-claim digest with call 7 split, and the 400 schema guard: **22/22 PASS**, exit 0 ([evidence/cortensor_stub_run.txt](evidence/cortensor_stub_run.txt)); `tests/test_cortensor_stub.py` runs the same checks under `pytest`.

**Plainly: this is a stub of the contract, not the live Cortensor network.** Endpoint paths come from [NOTICE](NOTICE) section 2; the v1 and v3 field shapes are the ones the adapter sends (its four v1 delegate fields `session_id`, `prompt`, `max_tokens`, `temperature` are a subset of what the openminion Cortensor provider sends to `/api/v2/completions`); which fields are required, and their types, are inferred from the adapter and could not be confirmed against a live router.

---

## Run on Cortensor Portal

Quorum can send each miner slot to the [Cortensor Portal](https://api.cortensor.app) OpenAI-compatible API instead of the router. Each claim gets one chat call per slot, on 3 different Portal models (`oss-20b`, `qwen`, `gemma4`). Each vote records the Portal `gw-…` request id from the `x-request-id` header. A slot that times out (`CORTENSOR_PORTAL_TIMEOUT_S`, default 90 s; the earlier hosted Portal run used 180 s) or hits a 429 quota falls back to the local mlx miner for that slot. It is labelled `FALLBACK` in the digest and the workbench, and is never shown as Portal output.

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

`--backend portal` (or `QUORUM_BACKEND=portal`) also writes `evidence/portal_calls.jsonl`, one line per slot attempt with model, latency, request id, outcome and token usage. The earlier hosted Portal run (2026-12-13, 10 claims, session `quorum-cce24d766e`) is in [evidence/portal_calls.jsonl](evidence/portal_calls.jsonl) and [evidence/portal-cce24d766e/run.jsonl](evidence/portal-cce24d766e/run.jsonl) (all its files: [evidence/portal-cce24d766e/](evidence/portal-cce24d766e/)). It used `CORTENSOR_PORTAL_MODELS=oss-20b,gemma4,oss-20b CORTENSOR_PORTAL_TIMEOUT_S=180`, because that night `qwen` timed out even at 300 s and `oss-120b` returned `router_error`. The Portal was overloaded: `gemma4` answered 10 of its 12 slot attempts, retries included (19-85 s, 6130 tokens), `oss-20b` timed out twice and its breaker then skipped it, so the other slots used the local stand-in. Result: 8 calls `FALLBACK`, 2 `UNVERIFIED` (call 7 injected split, retried, denied; call 10 a real label split between Portal gemma4 and the local miner, denied), 0 `VERIFIED`. Fallback votes never count as verified; the threshold stays 0.67. The router route above stays the default (`--backend router`). `scripts/verify.sh` needs no key, because the tests use a fake Portal.

---

## Security & Hackathon Disclosures

- **OWASP LLM01 / LLM02 / LLM06:** Issue bodies truncated (`4000` chars) inside fixed Pydantic schemas; read-only tools separated from `PolicyCtl`-gated `write_issue_digest`; zero secrets or API keys committed; security findings handled privately per `openminion/openminion` [SECURITY.md](https://github.com/openminion/openminion/blob/main/SECURITY.md).
- **Sponsor Attribution & Rules:** Plain-text references to "Cortensor" and "OpenMinion" imply no official endorsement; OpenMinion has no official token or staking program; DoraHacks submission only (no dedicated Hackathon #5 PR repository); acknowledges Cortensor Hackathon #5 `$COR` 50% liquid / 50% 1-month stake & KYC/OFAC terms.
- **Licenses:** Quorum code is **MIT** ([LICENSE](LICENSE)); `openminion==0.1.26` is **Apache-2.0** ([NOTICE](NOTICE)); `Space Grotesk`, `Inter`, `JetBrains Mono` are SIL OFL 1.1.

# Building Blocks Tested (`openminion==0.1.26`)

Tested on **Python 3.11.13** with **`openminion==0.1.26`** (PyPI release installed cleanly via `./scripts/verify.sh`), against Cortensor public routes (`router1-t0.cortensor.app`, `router1-t1a.cortensor.app`, `rpool.cortensor.app`, `api.cortensor.app`, `portal.cortensor.network`) and three distinct local MLX open models (`mlx-qwen2.5-vl-7b-instruct-8bit` on `:8082`, `mlx-community/gemma-4-e4b-it-8bit` on `:8091`, and `mlx-community/Qwen3-8B-4bit` on `:8092`).

## Upstream issues filed in openminion/openminion (6)

| Issue | Building block | State |
|---|---|---|
| [#1131](https://github.com/openminion/openminion/issues/1131) `@tool` on an instance method never binds `self` | `@tool` decorator | open; confirmed by maintainer ([comment](https://github.com/openminion/openminion/issues/1131#issuecomment-7669316822)): missing `self` confirmed, the method contract needs a design decision |
| [#1132](https://github.com/openminion/openminion/issues/1132) `import_bundle()` returns a summary, stores nothing, accepts any version | `MemoryBundle` | open; confirmed by maintainer ([comment](https://github.com/openminion/openminion/issues/1132#issuecomment-7669317246)): behaviour verified, framed as an API/doc clarity report, not data loss (label `documentation`) |
| [#1133](https://github.com/openminion/openminion/issues/1133) default Cortensor `session_id=1` passes the doctor probe | Diagnostics / `doctor` | open; confirmed by maintainer ([comment](https://github.com/openminion/openminion/issues/1133#issuecomment-7669317644)): default and probe output confirmed; changing the default is a behaviour change, not approved |
| [#1134](https://github.com/openminion/openminion/issues/1134) `APIRuntime` has `close()` but no `with` support | `APIRuntime` | open; confirmed by maintainer ([comment](https://github.com/openminion/openminion/issues/1134#issuecomment-7669317998)): treated as an additive lifecycle proposal (label `enhancement`) |
| [#1137](https://github.com/openminion/openminion/issues/1137) ToolSpec execution: (A) watch-target denial raises out of `execute_calls`, the sibling call never runs; (B) a failed `ToolExecutionResult` is reported as ok | `ToolRegistry` | open; confirmed by maintainer ([comment](https://github.com/openminion/openminion/issues/1137#issuecomment-7669316424)): both confirmed; A is not an authorization bypass (the denial holds); B passthrough not approved |
| [#1138](https://github.com/openminion/openminion/issues/1138) (A) supersede import leaves both versions active; (B) full export with `scopes=[]` drops candidates | `MemoryBundle` / memory portability | open; confirmed by maintainer ([comment](https://github.com/openminion/openminion/issues/1138#issuecomment-7669316031)): both cases confirmed, given priority; our patch and tests welcome as proposal evidence |

One row per anchor; `file:line`, fix status and test for every issue come only from this generated table:

<!-- gen:anchors -->

| Issue | Symbol | `file:line` in openminion 0.1.26 | Fix status | Test that pins the bug |
|---|---|---|---|---|
| [#1131](https://github.com/openminion/openminion/issues/1131) | `def tool(` | `src/openminion/tools/decorator.py:276` | fixed in `quorum-fixes.patch` hunk `-272,6`: binds `self` for methods; `issue-1131.diff`; open upstream, fix not merged | `tests/test_upstream_issues.py::test_issue_1131_tool_decorator_on_instance_method_never_binds_self` |
| [#1131](https://github.com/openminion/openminion/issues/1131) | `def _wrap(` | `src/openminion/tools/decorator.py:340` | fixed in `quorum-fixes.patch` hunk `-337,16`: binds `self` for methods; `issue-1131.diff`; open upstream, fix not merged | `tests/test_upstream_issues.py::test_issue_1131_tool_decorator_on_instance_method_never_binds_self` |
| [#1132](https://github.com/openminion/openminion/issues/1132) | `bundle.version` | `src/openminion/modules/memory/portability/bundle.py:66` | fixed in `quorum-fixes.patch` hunk `-56,12`: `imported: False`, rejects unknown version; `issue-1132.diff`; open upstream, fix not merged | `tests/test_upstream_issues.py::test_issue_1132_import_bundle_reports_items_but_stores_nothing` |
| [#1133](https://github.com/openminion/openminion/issues/1133) | `session_id: int = 1` | `src/openminion/base/config/providers.py:109` | fixed in `quorum-fixes.patch` hunk `-106,7`: default `session_id` 1 -> 0; `issue-1133.diff`; open upstream, fix not merged | `tests/test_sdk_findings.py::test_finding_cortensor_default_session_id_1_false_passes_probe` |
| [#1133](https://github.com/openminion/openminion/issues/1133) | `"session_id": (_KIND_INT, 1)` | `src/openminion/base/config/parser/providers.py:135` | fixed in `quorum-fixes.patch` hunk `-132,7`: default `session_id` 1 -> 0; `issue-1133.diff`; open upstream, fix not merged | `tests/test_sdk_findings.py::test_finding_cortensor_default_session_id_1_false_passes_probe` |
| [#1134](https://github.com/openminion/openminion/issues/1134) | `def llm(` | `src/openminion/api/runtime.py:48` | fixed in `quorum-fixes.patch` hunk `-44,6`: adds `__enter__`/`__exit__` above this line; hunk in `openminion-0.1.26-fixes.patch`; open upstream, fix not merged | `tests/test_sdk_findings.py::test_finding_api_runtime_lacks_context_manager_protocol` |
| [#1137](https://github.com/openminion/openminion/issues/1137) | `def _tool_result_from_payload(` | `src/openminion/modules/tool/runtime/registry_toolspec.py:192` | fixed in `quorum-fixes.patch` hunk `-190,6`: (B) keeps a handler's failed result; `issue-1137.diff`; open upstream, fix not merged | `tests/test_upstream_issues.py::test_issue_1137b_failed_tool_execution_result_reported_as_ok` |
| [#1137](https://github.com/openminion/openminion/issues/1137) | `enforce_watch_target_binding(` | `src/openminion/modules/tool/runtime/registry_toolspec.py:287` | fixed in `quorum-fixes.patch` hunk `-284,7`: (A) denial becomes an `ok=False` result; `issue-1137.diff`; open upstream, fix not merged | `tests/test_upstream_issues.py::test_issue_1137a_watch_target_mismatch_raises_out_of_execute_calls` |
| [#1138](https://github.com/openminion/openminion/issues/1138) | `"normalized_key_conflict"` | `src/openminion/modules/memory/portability/merger.py:374` | fixed in `quorum-fixes.patch` hunk `-373,6`: (A) exact-id conflict supersedes; `issue-1138.diff`; open upstream, fix not merged | `tests/test_upstream_issues.py::test_issue_1138a_supersede_import_leaves_both_versions_active` |
| [#1138](https://github.com/openminion/openminion/issues/1138) | `supersede_by_contradiction(` | `src/openminion/modules/memory/portability/merger.py:395` | fixed in `quorum-fixes.patch` hunk `-391,7`: (A) exact-id conflict supersedes; `issue-1138.diff`; open upstream, fix not merged | `tests/test_upstream_issues.py::test_issue_1138a_supersede_import_leaves_both_versions_active` |
| [#1138](https://github.com/openminion/openminion/issues/1138) | `if not include_candidates:` | `src/openminion/modules/memory/portability/service.py:118` | fixed in `quorum-fixes.patch` hunk `-117,6`: (B) `scopes=[]` exports all candidates; `issue-1138.diff`; open upstream, fix not merged | `tests/test_upstream_issues.py::test_issue_1138b_full_export_empty_scopes_drops_candidates` |
| Finding 2 (confirms [#967](https://github.com/openminion/openminion/issues/967)) | `return f"{normalized}/chat/completions"` | `src/openminion/modules/llm/providers/cortensor/adapter.py:839` | fixed in `quorum-fixes.patch` hunk `-836,6`: drops the `/api/v2` prefix; no per-issue diff; not filed | `tests/test_sdk_findings.py::test_finding_cortensor_openai_chat_url_retains_api_v2_prefix` |
| Finding 3 (confirms [#872](https://github.com/openminion/openminion/issues/872)) | `def stream(` | `src/openminion/services/runtime/ingress/types.py:94` | fixed in `quorum-fixes.patch` hunk `-92,7`: passes the default `timeout_s`; no per-issue diff; not filed | `tests/test_sdk_findings.py::test_finding_runtime_turn_handle_stream_ignores_default_timeout_s` |

Generated by `scripts/gen_docs.py` from the hunk headers of `docs/patches/upstream/quorum-fixes.patch`; `tests/test_w8_anchor_table.py` checks each line holds its symbol in the installed 0.1.26.

<!-- /gen:anchors -->

**6/6 issues independently reproduced by an openminion maintainer at dev 8744a8a (2026-12-13); fixes are proposals, not merged.** All six are still open with label `status:maintainer-investigation`; none is accepted for merge.

Findings 2 and 3 below are confirmations of existing [#967](https://github.com/openminion/openminion/issues/967) and [#872](https://github.com/openminion/openminion/issues/872), not new filings. Old Finding 1 is withdrawn (by design, PR #971).

Fix diffs are offered on the issues as diff files in [docs/patches/upstream](docs/patches/upstream/), each with its test. We opened no pull requests because the maintainer said no PRs yet.

## Dated Upstream Deduplication Table (`2026-12-12`)

First audited against open `openminion/openminion` issues & PRs on `2026-12-12`; re-audited against **all open and closed issues and PRs** (1,130 items) on `2026-12-13`, per-finding search below. Existing upstream bugs/PRs are classified **Cross-reference only** and excluded from Quorum's own findings (the 6 filed issues above and Findings 2-5 below):

| Upstream Issue / PR | Topic Covered Upstream | Quorum Classification |
|---|---|---|
| `openminion#1009`, `#1012` / `PR #1013` | `APIRuntime.submit_turn()` omitted `session_id` / `deliver=False` replay | **Cross-reference only** (excluded) |
| `openminion#1010` / `PR #1014` | `CortensorProvider` top-level `message` w/ `choices` & `_resolve_max_tokens()` 4096 floor | **Cross-reference only** (excluded) |
| `openminion#1011` / `PR #1015` | `_build_default_plugin_registry()` ignoring `home_root` | **Cross-reference only** (excluded) |
| `openminion#1028` / `PR #1033` | `probe_provider_session()` ignoring `CORTENSOR_SESSION_ID` / `CORTENSOR_API_MODE` env overrides | **Cross-reference only** (excluded) |

### Why each finding is new: full-tracker search (`2026-12-13`)

Every search ran read-only as `gh api -X GET search/issues -f q="repo:openminion/openminion <terms>"`, which covers **open and closed issues and PRs**. "Hits" is the `total_count`; every hit was read by title and the closest ones by body.

| Finding | Search terms run (hits) | Nearest non-duplicate | Why ours is different |
|---|---|---|---|
| **2** `openai_chat` URL keeps `/api/v2` | `"_resolve_openai_chat_url"` (3: `#967`, `#971`, `#1069`) · `"/api/v2/chat/completions"` (3) · `chat/completions cortensor` (13) · `openai_chat url` (9) | `#967` / PRs `#971`, `#1069` | **Same function as `#967`** (`_resolve_openai_chat_url`). They fix a base URL that already ends in `/chat/completions` (doubled `/chat`). None covers a `/api/v2/completions` base in `openai_chat` mode producing `/api/v2/chat/completions` instead of `/v1/chat/completions`. |
| **3** `stream()` drops default timeout | `RuntimeTurnHandle stream` (5) · `RuntimeTurnHandle timeout_s` (3) · `stream timeout_s` (4) · `stream timeout` (39) | `#872` (open) | **Independently confirms `openminion#872`** (same stream-timeout gap). `#872` is one layer down: `TurnHandle._iter_chunks` ignores the `wait()` result, so an explicit `stream(timeout_s=...)` never fires. Ours is the wrapper: `RuntimeTurnHandle.stream()` never passes its own `self.timeout_s`. Both fixes are needed for a stream timeout to work. |
| **4** `session_id` defaults to `1` | `"session_id: int = 1"` (1, unrelated `#1`) · `probe_provider_session` (4: `#1028`, `#1033`, `#1030`, `#739`) · `"session_id=1"` (27) · `default session cortensor` (24) · `session_id default` (76) | `#1028` / `#1030` | Those are about env overrides being ignored by the probe. Ours is the default value itself: an unconfigured `OpenMinionConfig()` passes the probe with a session the user never created. Filed as [#1133](https://github.com/openminion/openminion/issues/1133). |
| **5** `APIRuntime` not a context manager | `__enter__` (3) · `APIRuntime __exit__` (5) · `APIRuntime context manager` (22) · `"with APIRuntime"` (61) · `APIRuntime close` (100) | `#902`; docs PR `#1079` (closed, refs `#1054`) | `#902` is `Agent` reopening a runtime after `close()`; `#1079` documents runtime ownership. None asks for `with APIRuntime(...)` support. Filed as [#1134](https://github.com/openminion/openminion/issues/1134). |

**One command proves the patch for Findings 2-5:** `python scripts/apply_patches.py` copies the installed `openminion==0.1.26` into a temp dir, applies [docs/patches/openminion-0.1.26-fixes.patch](docs/patches/openminion-0.1.26-fixes.patch), and prints `PASS F2` … `PASS F5` (exit 0). It is also run by `pytest -q tests/test_b_patches.py`. The unpatched bugs are shown by `pytest -q tests/test_sdk_findings.py`.

## Summary Matrix

| OpenMinion 0.1.26 Building Block | Status | What Worked | What Broke / Rough Edges | Repro / Evidence |
|---|---|---|---|---|
| `APIRuntime` (`from_config_path`, `runtime_posture`, `tool_inventory_report`) | **Partial** | Boots SQLite, policy, and 106-tool inventory; `runtime_posture()` returns `runtime_mode: "brain"` | **[#1134](https://github.com/openminion/openminion/issues/1134) (was Finding 5):** lacks `__enter__`/`__exit__` despite `close()`; `storage.path` resolves relative to `.openminion/` | `pytest -q tests/test_sdk_findings.py -k api_runtime` · [src/quorum/agent.py](src/quorum/agent.py) |
| `Agent` & `Agent.run` | **Worked (heavy prefill)** | Context manager (`with Agent(...)`) + typed turn works cleanly on local MLX | Default system prompt is ~45 KB (`openminion#1074`), causing 25–35s local prefill and `TurnTimeoutError` if `timeout_seconds <= 35` | [evidence/sdk_events.json](evidence/sdk_events.json) |
| `subagent` & `Handoff` | **Proven (`5` `handoff.dispatched`)** | The local parent calls `delegate_cluster_summary`; the child runs in an isolated `SubagentRunContext`, enforces `timeout_seconds`, coerces typed `IssueClusterSummary`. Run `quorum-5d609e7797`: `5` `handoff.dispatched` with parent and child run ids, `0` `handoff.parent_direct` ([evidence/sdk_events.json](evidence/sdk_events.json)). |
| `ToolRegistry.execute_calls` (`READ_ONLY` vs `WRITE_SAFE + dangerous`) | **Worked (1 issue filed)** | Drives `fetch_openminion_issues` + all 10 `quorum_consensus_call` claims cleanly (`tools_executed_count: 11`) | Calling `rt.tools.add(spec)` directly fails with `tool is not active in the current exposure profile` unless `Agent._register_tools_for_run` registers exposure profiles; [#1137](https://github.com/openminion/openminion/issues/1137): a watch-target denial raises out of `execute_calls` (the sibling call never runs) and a failed `ToolExecutionResult` is reported as ok | `pytest -q tests/test_quorum.py -k tool_scopes` · `pytest -q tests/test_upstream_issues.py -k test_issue_1137` · [src/quorum/tools.py](src/quorum/tools.py) |
| `PolicyCtl` (`check`, `create_grant_from_confirmation`, `confirm=False/True`) | **Worked (refused and allowed, live)** | Returns `REQUIRE_CONFIRM` on `write_issue_digest`, blocks the gated `gated_verified_digest.md` write with `Denied by policy` when `deny` (`digest.md` is still written, those claims stamped `UNVERIFIED`), grants and writes on `allow_once`. Refused live: `6` claims, `4` VERIFIED, `2` UNVERIFIED -> `gated_write_permitted: false`, no `gated_verified_digest.md`. Allowed live: `4/4` VERIFIED -> event `tool.approval_allowed_and_written`, grant `bcf075cb-44fd-4a06-b270-b70f771d2ea0`, `gated_write_permitted: true` | Synchronous tools mid-flight cannot be aborted on cancellation (`API_COMPATIBILITY.md`) | `pytest -q tests/test_quorum.py -k test_t2` · [evidence/live-local-gated/](evidence/live-local-gated/) · [evidence/live-local-gated-write/](evidence/live-local-gated-write/) · [gated_verified_digest.md](evidence/live-local-gated-write/gated_verified_digest.md) · [evidence/sdk_events.json](evidence/sdk_events.json) |
| `RuntimeTurnHandle` (`result()` vs `stream()`) | **Bug Found** | `result()` applies `self.timeout_s` when `timeout_s=None` | **Finding 3 (confirms [#872](https://github.com/openminion/openminion/issues/872)):** `RuntimeTurnHandle.stream(timeout_s=None)` forwards `None` instead of `self.timeout_s` | `pytest -q tests/test_sdk_findings.py -k runtime_turn_handle_stream` |
| `MemoryBundle` (`load_bundle`, `export_bundle`, `save_bundle`, `import_bundle`) | **Worked offline (2 issues filed)** | Clean JSON portability across initial runs and `quorum resume` sessions without Postgres setup | [#1132](https://github.com/openminion/openminion/issues/1132): `import_bundle()` returns a summary and stores nothing, any version accepted; [#1138](https://github.com/openminion/openminion/issues/1138): supersede import leaves both versions active, full export with `scopes=[]` drops candidates | `pytest -q tests/test_quorum.py -k memory_bundle` · `pytest -q tests/test_upstream_issues.py -k "1132 or 1138"` |
| `openminion doctor --check-turn --json` | **Partial** | Passed `27` checks (`ok=True, fail=0, warn=3`) with live model HTTP 200 turn | **[#1133](https://github.com/openminion/openminion/issues/1133) (was Finding 4):** default `session_id=1` causes unconfigured configs to false-pass (`#1028`/`#1033` tracks env override ignores) | `pytest -q tests/test_sdk_findings.py -k default_session_id` · [evidence/doctor_check_turn.json](evidence/doctor_check_turn.json) |
| `CortensorProvider` (`modules/llm/providers/cortensor/adapter.py`) | **Gaps Found** | Supports `cortensor_completion` + URN retry polling (`#1010`/`#1014` tracks `max_output_tokens` + `message`) | Missing `/delegate` & `/validate`; **Finding 2 (same function as [#967](https://github.com/openminion/openminion/issues/967)):** `_resolve_openai_chat_url()` emits `/api/v2/chat/completions`. The `/api/v1` -> `/api/v2` rewrite (old Finding 1) is by design (PR #971), withdrawn | `pytest -q tests/test_sdk_findings.py -k openai_chat_url` |
| `@tool` decorator (`openminion.tools.decorator`) | **Bug Found** | Accepted by `Agent(tools=[...])` at registration | [#1131](https://github.com/openminion/openminion/issues/1131): on an instance method `self` is hidden from the schema but never bound; the call raises `TypeError` | `pytest -q tests/test_upstream_issues.py -k test_issue_1131` |
| `ProviderError` & `TurnTimeoutError` | **Worked** | Cleanly isolate router `502` outages (`FALLBACK`) and turn timeouts (`TIMEOUT`) | None | `pytest -q tests/test_quorum.py -k "test_t3 or test_t4"` |
| Sessions & `quorum resume` | **Worked (live)** | Digest paused after 5 claims (`--stop-after 5`), then `quorum resume quorum-b912d10d9d --sdk-turn` restored `APIRuntime` + `MemoryBundle` and finished all `10` claims with `0` duplicate `claim_id`s (`6` VERIFIED, `4` UNVERIFIED); `sdk_events.json` summary `session_resumed: true`, 2 parent turns. Also tested offline | Requires caller-owned `plan.json` + `run.jsonl` checkpointing for multi-miner claim loops | [evidence/live-local-resume/](evidence/live-local-resume/) · `pytest -q tests/test_quorum.py -k test_t5` |

---

## Earlier SDK Findings 2-5 (`openminion==0.1.26`): 2 confirmations, 2 filed

Numbering keeps the original IDs. The earlier Finding 1 (the `/api/v1` → `/api/v2` base-URL rewrite) was withdrawn: the rewrite is by design, see openminion PR #971.

Findings 2 and 3 confirm [#967](https://github.com/openminion/openminion/issues/967) and [#872](https://github.com/openminion/openminion/issues/872); Finding 4 is filed as [#1133](https://github.com/openminion/openminion/issues/1133) and Finding 5 as [#1134](https://github.com/openminion/openminion/issues/1134). Each has exact SDK `file:line`, an offline repro command, expected vs actual behavior, and a concrete patch in [docs/UPSTREAM_ISSUE_AND_FIX.md](docs/UPSTREAM_ISSUE_AND_FIX.md) and [docs/patches/openminion-0.1.26-fixes.patch](docs/patches/openminion-0.1.26-fixes.patch):

### Finding 2 — `CortensorProvider._resolve_openai_chat_url()` emits `/api/v2/chat/completions` on default base URL (same function as #967)
- **SDK Version:** `openminion==0.1.26`
- **SDK File & Line:** see row F2 of the generated anchor table
- **Repro Command:** `pytest -q tests/test_sdk_findings.py -k test_finding_cortensor_openai_chat_url_retains_api_v2_prefix`
- **Expected:** Normalizing `/api/v2/completions` in `openai_chat` mode should yield `/v1/chat/completions` (matching `api.cortensor.app/v1/chat/completions`).
- **Actual:** Returns `"http://127.0.0.1:8080/api/v2/chat/completions"`.
- **Suggested Fix:** Replace trailing `/api/v1` / `/api/v2` with `/v1` when resolving `openai_chat`.

### Finding 3 — `RuntimeTurnHandle.stream()` ignores `self.timeout_s` when `timeout_s=None` (independently confirms openminion#872)
- **SDK Version:** `openminion==0.1.26`
- **SDK File & Line:** see row F3 of the generated anchor table
- **Repro Command:** `pytest -q tests/test_sdk_findings.py -k test_finding_runtime_turn_handle_stream_ignores_default_timeout_s`
- **Expected:** `RuntimeTurnHandle.stream()` should enforce `self.timeout_s` consistently with `RuntimeTurnHandle.result()`.
- **Actual:** `stream()` forwards `timeout_s=None` directly to `self.handle.stream(timeout_s=None)`.
- **Suggested Fix:** Resolve `effective_timeout = self.timeout_s if timeout_s is None else timeout_s` inside `stream()`.

### Finding 4 — `CortensorProviderConfig.session_id` defaults to `1`, false-passing unconfigured session probes
- **SDK Version:** `openminion==0.1.26`
- **SDK File & Line:** see row #1133 of the generated anchor table
- **Repro Command:** `pytest -q tests/test_sdk_findings.py -k test_finding_cortensor_default_session_id_1_false_passes_probe`
- **Expected:** An unconfigured `OpenMinionConfig()` with no Cortensor session created by the user should report missing session ID in `probe_provider_session()`.
- **Actual:** `CortensorProviderConfig.session_id` defaults to `1`, so `probe_provider_session(OpenMinionConfig(), "cortensor")` returns `status="ok"`.
- **Suggested Fix:** Default `CortensorProviderConfig.session_id` to `0`.

### Finding 5 — `APIRuntime` defines `close()` without `__enter__` / `__exit__` context manager protocol
- **SDK Version:** `openminion==0.1.26`
- **SDK File & Line:** see row #1134 of the generated anchor table
- **Repro Command:** `pytest -q tests/test_sdk_findings.py -k test_finding_api_runtime_lacks_context_manager_protocol`
- **Expected:** `with APIRuntime.from_config_path(...) as runtime:` manages runtime lifecycle cleanly just like `with Agent(...)`.
- **Actual:** `APIRuntime` defines `close()` without `__enter__`/`__exit__`, raising `TypeError` in `with` statements.
- **Suggested Fix:** Add `__enter__` and `__exit__` delegating to `self.close()` on `APIRuntime`.

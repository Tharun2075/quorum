# Building Blocks Tested (`openminion==0.1.26`)

Tested on **Python 3.11.13** with **`openminion==0.1.26`** (PyPI release installed cleanly via `./scripts/verify.sh`), against Cortensor public routes (`router1-t0.cortensor.app`, `router1-t1a.cortensor.app`, `rpool.cortensor.app`, `api.cortensor.app`, `portal.cortensor.network`) and three distinct local MLX open models (`mlx-qwen2.5-vl-7b-instruct-8bit` on `:8082`, `mlx-community/gemma-4-e4b-it-8bit` on `:8091`, and `mlx-community/Qwen3-8B-4bit` on `:8092`).

## Dated Upstream Deduplication Table (`2026-12-12`)

First audited against open `openminion/openminion` issues & PRs on `2026-12-12`; re-audited against **all open and closed issues and PRs** (1,130 items) on `2026-12-13`, per-finding search below. Existing upstream bugs/PRs are classified **Cross-reference only** and strictly excluded from Quorum's **5 novel non-duplicative findings**:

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
| **1** base URL `/api/v1` → `/api/v2` | `"_normalize_cortensor_base_url"` (0) · `api/v1 api/v2 rewrite` (1) · `"api/v1/delegate"` (0) · `cortensor base url v1` (22) | PR `#971` (open, refs `#967`) | `#971` fixes `/chat/chat/completions` and says it *keeps* the v1→v2 normalization on purpose. Nobody reports that an explicit caller path such as `/api/v1/delegate` is silently rewritten. Our patch disagrees with that design choice, so this is filed as a design question, not a crash. |
| **2** `openai_chat` URL keeps `/api/v2` | `"_resolve_openai_chat_url"` (3: `#967`, `#971`, `#1069`) · `"/api/v2/chat/completions"` (3) · `chat/completions cortensor` (13) · `openai_chat url` (9) | `#967` / PRs `#971`, `#1069` | They fix a base URL that already ends in `/chat/completions` (doubled `/chat`). None covers a `/api/v2/completions` base in `openai_chat` mode producing `/api/v2/chat/completions` instead of `/v1/chat/completions`. |
| **3** `stream()` drops default timeout | `RuntimeTurnHandle stream` (5) · `RuntimeTurnHandle timeout_s` (3) · `stream timeout_s` (4) · `stream timeout` (39) | `#872` (open) | `#872` is one layer down: `TurnHandle._iter_chunks` ignores the `wait()` result, so an explicit `stream(timeout_s=...)` never fires. Ours is the wrapper: `RuntimeTurnHandle.stream()` never passes its own `self.timeout_s`. Both fixes are needed for a stream timeout to work. |
| **4** `session_id` defaults to `1` | `"session_id: int = 1"` (1, unrelated `#1`) · `probe_provider_session` (4: `#1028`, `#1033`, `#1030`, `#739`) · `"session_id=1"` (27) · `default session cortensor` (24) · `session_id default` (76) | `#1028` / `#1030` | Those are about env overrides being ignored by the probe. Ours is the default value itself: an unconfigured `OpenMinionConfig()` passes the probe with a session the user never created. |
| **5** `APIRuntime` not a context manager | `__enter__` (3) · `APIRuntime __exit__` (5) · `APIRuntime context manager` (22) · `"with APIRuntime"` (61) · `APIRuntime close` (100) | `#902`; docs PR `#1079` (closed, refs `#1054`) | `#902` is `Agent` reopening a runtime after `close()`; `#1079` documents runtime ownership. None asks for `with APIRuntime(...)` support. |

**One command proves the patch for all five:** `python scripts/apply_patches.py` copies the installed `openminion==0.1.26` into a temp dir, applies [docs/patches/openminion-0.1.26-fixes.patch](docs/patches/openminion-0.1.26-fixes.patch), and prints `PASS F1` … `PASS F5` (exit 0). It is also run by `pytest -q tests/test_b_patches.py`. The unpatched bugs are shown by `pytest -q tests/test_sdk_findings.py`.

## Summary Matrix

| OpenMinion 0.1.26 Building Block | Status | What Worked | What Broke / Rough Edges | Repro / Evidence |
|---|---|---|---|---|
| `APIRuntime` (`from_config_path`, `runtime_posture`, `tool_inventory_report`) | **Partial** | Boots SQLite, policy, and 106-tool inventory; `runtime_posture()` returns `runtime_mode: "brain"` | **Novel Finding #5:** lacks `__enter__`/`__exit__` despite `close()`; `storage.path` resolves relative to `.openminion/` | `pytest -q tests/test_sdk_findings.py -k api_runtime` · [src/quorum/agent.py](src/quorum/agent.py) |
| `Agent` & `Agent.run` | **Worked (heavy prefill)** | Context manager (`with Agent(...)`) + typed turn works cleanly on local MLX | Default system prompt is ~45 KB (`openminion#1074`), causing 25–35s local prefill and `TurnTimeoutError` if `timeout_seconds <= 35` | [evidence/sdk_events.json](evidence/sdk_events.json) |
| `subagent` & `Handoff` | **Worked** | Executes isolated `SubagentRunContext`, enforces `timeout_seconds`, coerces typed `IssueClusterSummary` | Requires parent runtime materialized; child `tools=[...]` on 7B local fallback can trip `[act] closure judgement failed` unless structured JSON-only synthesis is used | [src/quorum/agent.py](src/quorum/agent.py) · [evidence/digest.md](evidence/digest.md) |
| `ToolRegistry.execute_calls` (`READ_ONLY` vs `WRITE_SAFE + dangerous`) | **Worked** | Drives `fetch_openminion_issues` + all 10 `quorum_consensus_call` claims cleanly (`tools_executed_count: 11`) | Calling `rt.tools.add(spec)` directly fails with `tool is not active in the current exposure profile` unless `Agent._register_tools_for_run` registers exposure profiles | `pytest -q tests/test_quorum.py -k tool_scopes` · [src/quorum/tools.py](src/quorum/tools.py) |
| `PolicyCtl` (`check`, `create_grant_from_confirmation`, `confirm=False/True`) | **Worked** | Cleanly returns `REQUIRE_CONFIRM` on `write_issue_digest`, blocks writes with `Denied by policy` when `deny`, grants & writes on `allow_once` | Synchronous tools mid-flight cannot be aborted on cancellation (`API_COMPATIBILITY.md`) | `pytest -q tests/test_quorum.py -k test_t2` · [evidence/sdk_events.json](evidence/sdk_events.json) |
| `RuntimeTurnHandle` (`result()` vs `stream()`) | **Bug Found** | `result()` applies `self.timeout_s` when `timeout_s=None` | **Novel Finding #3:** `RuntimeTurnHandle.stream(timeout_s=None)` forwards `None` instead of `self.timeout_s` | `pytest -q tests/test_sdk_findings.py -k runtime_turn_handle_stream` |
| `MemoryBundle` (`load_bundle`, `export_bundle`, `save_bundle`, `import_bundle`) | **Worked** | Clean JSON portability across initial runs and `quorum resume` sessions without Postgres setup | None in single-process bundle persistence | `pytest -q tests/test_quorum.py -k memory_bundle` |
| `openminion doctor --check-turn --json` | **Partial** | Passed `27` checks (`ok=True, fail=0, warn=3`) with live model HTTP 200 turn | **Novel Finding #4:** default `session_id=1` causes unconfigured configs to false-pass (`#1028`/`#1033` tracks env override ignores) | `pytest -q tests/test_sdk_findings.py -k default_session_id` · [evidence/doctor_check_turn.json](evidence/doctor_check_turn.json) |
| `CortensorProvider` (`modules/llm/providers/cortensor/adapter.py`) | **Gaps Found** | Supports `cortensor_completion` + URN retry polling (`#1010`/`#1014` tracks `max_output_tokens` + `message`) | Missing `/delegate` & `/validate`; **Novel Findings #1 & #2:** `_normalize_cortensor_base_url()` rewrites `/api/v1` -> `/api/v2`, `_resolve_openai_chat_url()` emits `/api/v2/chat/completions` | `pytest -q tests/test_sdk_findings.py -k "base_url_forces or openai_chat_url"` |
| `ProviderError` & `TurnTimeoutError` | **Worked** | Cleanly isolate router `502` outages (`FALLBACK`) and turn timeouts (`TIMEOUT`) | None | `pytest -q tests/test_quorum.py -k "test_t3 or test_t4"` |
| Sessions & `quorum resume` | **Worked** | Pause after 5 claims + `quorum resume` restores `APIRuntime` + `MemoryBundle` and completes claims 6–10 with 0 duplicates | Requires caller-owned `plan.json` + `run.jsonl` checkpointing for multi-miner claim loops | `pytest -q tests/test_quorum.py -k test_t5` |

---

## Five Novel Non-Duplicative SDK Findings (`openminion==0.1.26`)

Each of the **5 novel findings** below has exact SDK `file:line`, an offline repro command, expected vs actual behavior, and a concrete patch in [docs/UPSTREAM_ISSUE_AND_FIX.md](docs/UPSTREAM_ISSUE_AND_FIX.md) and [docs/patches/openminion-0.1.26-fixes.patch](docs/patches/openminion-0.1.26-fixes.patch):

### Finding 1 — `CortensorProvider._normalize_cortensor_base_url()` unconditionally rewrites `/api/v1` to `/api/v2`
- **SDK Version:** `openminion==0.1.26`
- **SDK File & Line:** `openminion/modules/llm/providers/cortensor/adapter.py:847-870`
- **Repro Command:** `pytest -q tests/test_sdk_findings.py -k test_finding_cortensor_base_url_forces_v1_to_v2_rewrite`
- **Expected:** Preserve explicit `/api/v1/delegate` router URLs unless left empty or on legacy `/completions` default.
- **Actual:** `CortensorProvider()._normalize_cortensor_base_url("https://router.example.org/api/v1/delegate")` returns `"https://router.example.org/api/v2/delegate"`.
- **Suggested Fix:** Preserve explicit `/api/v1/` paths when supplied by the caller.

### Finding 2 — `CortensorProvider._resolve_openai_chat_url()` emits `/api/v2/chat/completions` on default base URL
- **SDK Version:** `openminion==0.1.26`
- **SDK File & Line:** `openminion/modules/llm/providers/cortensor/adapter.py:833-839` & `openminion/base/config/providers.py:91`
- **Repro Command:** `pytest -q tests/test_sdk_findings.py -k test_finding_cortensor_openai_chat_url_retains_api_v2_prefix`
- **Expected:** Normalizing `/api/v2/completions` in `openai_chat` mode should yield `/v1/chat/completions` (matching `api.cortensor.app/v1/chat/completions`).
- **Actual:** Returns `"http://127.0.0.1:8080/api/v2/chat/completions"`.
- **Suggested Fix:** Replace trailing `/api/v1` / `/api/v2` with `/v1` when resolving `openai_chat`.

### Finding 3 — `RuntimeTurnHandle.stream()` ignores `self.timeout_s` when `timeout_s=None`
- **SDK Version:** `openminion==0.1.26`
- **SDK File & Line:** `openminion/services/runtime/ingress/types.py:90-95`
- **Repro Command:** `pytest -q tests/test_sdk_findings.py -k test_finding_runtime_turn_handle_stream_ignores_default_timeout_s`
- **Expected:** `RuntimeTurnHandle.stream()` should enforce `self.timeout_s` consistently with `RuntimeTurnHandle.result()`.
- **Actual:** `stream()` forwards `timeout_s=None` directly to `self.handle.stream(timeout_s=None)`.
- **Suggested Fix:** Resolve `effective_timeout = self.timeout_s if timeout_s is None else timeout_s` inside `stream()`.

### Finding 4 — `CortensorProviderConfig.session_id` defaults to `1`, false-passing unconfigured session probes
- **SDK Version:** `openminion==0.1.26`
- **SDK File & Line:** `openminion/base/config/providers.py:91, 109` (distinct from `#1028`/`#1033` env override wiring)
- **Repro Command:** `pytest -q tests/test_sdk_findings.py -k test_finding_cortensor_default_session_id_1_false_passes_probe`
- **Expected:** An unconfigured `OpenMinionConfig()` with no Cortensor session created by the user should report missing session ID in `probe_provider_session()`.
- **Actual:** `CortensorProviderConfig.session_id` defaults to `1`, so `probe_provider_session(OpenMinionConfig(), "cortensor")` returns `status="ok"`.
- **Suggested Fix:** Default `CortensorProviderConfig.session_id` to `0`.

### Finding 5 — `APIRuntime` defines `close()` without `__enter__` / `__exit__` context manager protocol
- **SDK Version:** `openminion==0.1.26`
- **SDK File & Line:** `openminion/api/runtime.py:34-46, 171-182`
- **Repro Command:** `pytest -q tests/test_sdk_findings.py -k test_finding_api_runtime_lacks_context_manager_protocol`
- **Expected:** `with APIRuntime.from_config_path(...) as runtime:` manages runtime lifecycle cleanly just like `with Agent(...)`.
- **Actual:** `APIRuntime` defines `close()` without `__enter__`/`__exit__`, raising `TypeError` in `with` statements.
- **Suggested Fix:** Add `__enter__` and `__exit__` delegating to `self.close()` on `APIRuntime`.

# Upstream `openminion/openminion` Issues & Fix Patches (`0.1.26`)

> Nine public issues filed on `github.com/openminion/openminion` (#1131-#1134, #1137, #1138, #1150-#1152) plus 1 private report (count only), plus two findings not filed. Source fixes are written for the first six issues and findings 2 and 3.
> Verified against PyPI **`openminion==0.1.26`** and audited on **`2026-12-12`** against open issues & PRs and re-audited on **`2026-12-13`** against all open and closed issues & PRs and each finding names its nearest upstream issue.  
> One ready-to-apply bundle with every fix (the first six of the nine filed issues + findings 2 and 3): [docs/patches/upstream/quorum-fixes.patch](patches/upstream/quorum-fixes.patch). `git apply --check` is clean on `openminion==0.1.26` and `tests/test_w7_patch_bundle.py` checks that on every test run; the table of issue, file:line, test and apply command is in [docs/patches/upstream/README.md](patches/upstream/README.md). The older four-finding bundle [docs/patches/openminion-0.1.26-fixes.patch](patches/openminion-0.1.26-fixes.patch) stays for `scripts/apply_patches.py`.

## Issues filed upstream (`openminion/openminion`, state read via `gh` on 2026-12-13)

| # | Title | URL | State |
|---|---|---|---|
| 1131 | `@tool` on an instance method fails on every call: self is never bound | https://github.com/openminion/openminion/issues/1131 | open |
| 1132 | memory import_bundle() returns a success-shaped result but stores nothing, and accepts any bundle version | https://github.com/openminion/openminion/issues/1132 | open |
| 1133 | Cortensor provider: default session_id=1 makes the doctor session probe pass on an unconfigured config | https://github.com/openminion/openminion/issues/1133 | open |
| 1134 | APIRuntime has close() but does not support "with" (Agent does) | https://github.com/openminion/openminion/issues/1134 | open |
| 1137 | tools: ToolSpec execution loses two failure paths (watch-target denial raises out of execute_calls; a handler's failed ToolExecutionResult is reported as ok) | https://github.com/openminion/openminion/issues/1137 | open |
| 1138 | memory(portability): bundle import with conflict_mode="supersede" leaves both versions active, and a full export (scopes=[]) drops all candidates | https://github.com/openminion/openminion/issues/1138 | open |

One row per anchor; `file:line`, fix status and test for every issue come only from this generated table:

<!-- gen:anchors -->

| Issue | Symbol | `file:line` in openminion 0.1.26 | Fix status | Ready to apply as is (our view, not maintainer approval) | Test that pins the bug |
|---|---|---|---|---|---|
| [#1131](https://github.com/openminion/openminion/issues/1131) | `def tool(` | `src/openminion/tools/decorator.py:276` | local patch proposal in `quorum-fixes.patch` hunk `-272,6`: binds `self` for methods; `issue-1131-bind.diff`, `issue-1131-refuse.diff`; open upstream, proposal only (not merged, not approved) | no: The `quorum-fixes.patch` descriptor hunk is our local fix only and is not proposed upstream. The maintainer asked to compare a refusal with explicit binding; we withdrew the name-based refusal (`issue-1131-refuse.diff`, kept for the record) and `issue-1131-bind.diff` is the remaining proposal; the maintainer treats the guard as a proposal, not the agreed remedy, and holds the core (7696964889). | `tests/test_upstream_issues.py::test_issue_1131_tool_decorator_on_instance_method_never_binds_self` |
| [#1131](https://github.com/openminion/openminion/issues/1131) | `def _wrap(` | `src/openminion/tools/decorator.py:340` | local patch proposal in `quorum-fixes.patch` hunk `-337,16`: binds `self` for methods; `issue-1131-bind.diff`, `issue-1131-refuse.diff`; open upstream, proposal only (not merged, not approved) | no: The `quorum-fixes.patch` descriptor hunk is our local fix only and is not proposed upstream. The maintainer asked to compare a refusal with explicit binding; we withdrew the name-based refusal (`issue-1131-refuse.diff`, kept for the record) and `issue-1131-bind.diff` is the remaining proposal; the maintainer treats the guard as a proposal, not the agreed remedy, and holds the core (7696964889). | `tests/test_upstream_issues.py::test_issue_1131_tool_decorator_on_instance_method_never_binds_self` |
| [#1132](https://github.com/openminion/openminion/issues/1132) | `trust_mode: str = "direct",` | `src/openminion/modules/memory/portability/bundle.py:57` | local patch proposal in `quorum-fixes.patch` hunk `-56,6`: docstring only: says it never applies and points to `MemoryService.import_bundle_snapshot`; `issue-1132.diff`; open upstream, proposal only (not merged, not approved) | yes: The proposal shape matches the maintainer's request (wireindevice, 2026-12-13: "Please frame the proposal around making the planning-versus-applying boundary clear and pointing to the existing MemoryService snapshot import path"): the diff is docstring-only, with no new result field and no version check. Proposal review only, not merged. | `tests/test_upstream_issues.py::test_issue_1132_import_bundle_reports_items_but_stores_nothing` |
| [#1133](https://github.com/openminion/openminion/issues/1133) | `session_id: int = 1` | `src/openminion/base/config/providers.py:109` | local patch proposal in `quorum-fixes.patch` hunk `-107,6`: default `session_id` stays 1; records whether it was set explicitly; `issue-1133.diff`; open upstream, proposal only (not merged, not approved) | no: The `quorum-fixes.patch` hunk is our local fix only; the upstream proposal is `issue-1133.diff`, which keeps the default 1 (see the per-issue table). Docs for #1133 landed via PR #1156 (merged, docs only); the issue stays open with `status:awaiting-release`. | `tests/test_sdk_findings.py::test_finding_cortensor_default_session_id_1_false_passes_probe` |
| [#1133](https://github.com/openminion/openminion/issues/1133) | `def _resolve_cortensor_session_candidates(` | `src/openminion/services/health/probes.py:318` | local patch proposal in `quorum-fixes.patch` hunk `-318,8`: probe reports a defaulted session as not configured; `issue-1133.diff`; open upstream, proposal only (not merged, not approved) | no: The `quorum-fixes.patch` hunk is our local fix only; the upstream proposal is `issue-1133.diff`, which keeps the default 1 (see the per-issue table). Docs for #1133 landed via PR #1156 (merged, docs only); the issue stays open with `status:awaiting-release`. | `tests/test_sdk_findings.py::test_finding_cortensor_default_session_id_1_false_passes_probe` |
| [#1134](https://github.com/openminion/openminion/issues/1134) | `class RuntimeBootstrapMixin` | `src/openminion/api/core/bootstrap.py:197` | local patch proposal in `quorum-fixes.patch` hunk `-195,6`: adds `__enter__`/`__exit__` to the bootstrap mixin; `issue-1134.diff`; open upstream, proposal only (not merged, not approved) | no: The `quorum-fixes.patch` mixin hunk is our local fix only; the upstream proposal is `issue-1134.diff` on `APIRuntime` itself (see the per-issue table). | `tests/test_sdk_findings.py::test_finding_api_runtime_lacks_context_manager_protocol` |
| [#1137](https://github.com/openminion/openminion/issues/1137) | `def _tool_result_from_payload(` | `src/openminion/modules/tool/runtime/registry_toolspec.py:192` | local patch proposal in `quorum-fixes.patch` hunk `-190,6`: (B) rejects a handler's `ToolExecutionResult` return; `issue-1137a.diff`, `issue-1137b.diff`; open upstream, proposal only (not merged, not approved) | no: The `quorum-fixes.patch` hunks are our local fix only; the upstream proposal is split into `issue-1137a.diff` and `issue-1137b.diff` (see the per-issue table). | `tests/test_upstream_issues.py::test_issue_1137b_failed_tool_execution_result_reported_as_ok` |
| [#1137](https://github.com/openminion/openminion/issues/1137) | `enforce_watch_target_binding(` | `src/openminion/modules/tool/runtime/registry_toolspec.py:287` | local patch proposal in `quorum-fixes.patch` hunk `-284,7`: (A) binding mismatch returns the existing denial before effects; `issue-1137a.diff`, `issue-1137b.diff`; open upstream, proposal only (not merged, not approved) | no: The `quorum-fixes.patch` hunks are our local fix only; the upstream proposal is split into `issue-1137a.diff` and `issue-1137b.diff` (see the per-issue table). | `tests/test_upstream_issues.py::test_issue_1137a_watch_target_mismatch_raises_out_of_execute_calls` |
| [#1138 part A](https://github.com/openminion/openminion/issues/1138) | `"normalized_key_conflict"` | `src/openminion/modules/memory/portability/merger.py:374` | local patch proposal in `quorum-fixes.patch` hunk `-365,14`: (A) supersede only on an exact-id conflict; error/skip/dry-run unchanged; `issue-1138a.diff`; open upstream, proposal only (not merged, not approved) | no: Latest review (7742082961, 2026-12-15): cross-scope skip/supersede reads are covered but the proposal "does not establish a safe complete import contract"; open gaps: error mode, the unsupported-read fallback, the applied=True partial result, dry-run parity on a scope-rewrite collision, 2 SQLite supersede failures under --runxfail; "No implementation or merge approval." Earlier shape guidance: The proposal shape matches the maintainer's request (wireindevice, 2026-12-13: "Please provide two bounded existing-owner proposals"; "We have not accepted unconditional `supersede_by_contradiction` or a backend-wide query change"): part A alone, supersede only on an exact-id conflict in preserve mode, error/skip/dry-run, identical re-import and the normalized-key path unchanged. Proposal review only, not merged. | `tests/test_upstream_issues.py::test_issue_1138a_supersede_import_leaves_both_versions_active` |
| [#1138 part A](https://github.com/openminion/openminion/issues/1138) | `supersede_by_contradiction(` | `src/openminion/modules/memory/portability/merger.py:395` | local patch proposal in `quorum-fixes.patch` hunk `-389,19`: (A) supersede only on an exact-id conflict; error/skip/dry-run unchanged; `issue-1138a.diff`; open upstream, proposal only (not merged, not approved) | no: Latest review (7742082961, 2026-12-15): cross-scope skip/supersede reads are covered but the proposal "does not establish a safe complete import contract"; open gaps: error mode, the unsupported-read fallback, the applied=True partial result, dry-run parity on a scope-rewrite collision, 2 SQLite supersede failures under --runxfail; "No implementation or merge approval." Earlier shape guidance: The proposal shape matches the maintainer's request (wireindevice, 2026-12-13: "Please provide two bounded existing-owner proposals"; "We have not accepted unconditional `supersede_by_contradiction` or a backend-wide query change"): part A alone, supersede only on an exact-id conflict in preserve mode, error/skip/dry-run, identical re-import and the normalized-key path unchanged. Proposal review only, not merged. | `tests/test_upstream_issues.py::test_issue_1138a_supersede_import_leaves_both_versions_active` |
| [#1138 part B](https://github.com/openminion/openminion/issues/1138) | `if not include_candidates:` | `src/openminion/modules/memory/portability/service.py:118` | local patch proposal in `quorum-fixes.patch` hunk `-117,6`: (B) `scopes=[]` lists candidates through the existing `candidate_list`; `issue-1138b.diff`; open upstream, proposal only (not merged, not approved) | no: Latest review (7742082961, 2026-12-15): cross-scope skip/supersede reads are covered but the proposal "does not establish a safe complete import contract"; open gaps: error mode, the unsupported-read fallback, the applied=True partial result, dry-run parity on a scope-rewrite collision, 2 SQLite supersede failures under --runxfail; "No implementation or merge approval." Earlier shape guidance: The proposal shape matches the maintainer's request (wireindevice, 2026-12-13: "Please provide two bounded existing-owner proposals"; "We have not accepted unconditional `supersede_by_contradiction` or a backend-wide query change"; "preserve candidate status/scope filtering and include_candidates=False, and identify the existing all-scope store API"): part B alone, uses the existing `candidate_list` API with no scope filter (implemented by the sqlite, memory, remote and builtin backends; the none backend returns []), no backend change, include_candidates=False still returns []. Proposal review only, not merged. | `tests/test_upstream_issues.py::test_issue_1138b_full_export_empty_scopes_drops_candidates` |
| [#1150](https://github.com/openminion/openminion/issues/1150) | `return handler(runtime_ctx, arguments)` | `src/openminion/modules/tool/runtime/registry_toolspec.py:384` | local patch proposal in `quorum-fixes.patch` hunk `-377,13`: calls an unresolved-order handler once as `handler(arguments, runtime_ctx)`; no swapped retry; `issue-1150.diff`; open upstream, proposal only (not merged, not approved) | no: Proposal only (not merged, not approved): the issue is labelled status:maintainer-investigation. The diff covers the swapped-argument retry only. | `tests/test_upstream_issues.py::test_issue_1150_ambiguous_handler_that_raises_is_invoked_twice` |
| [#1151](https://github.com/openminion/openminion/issues/1151) | `+ timedelta(seconds=template.timeout_seconds or 900)` | `src/openminion/api/handoff.py:342` | local patch proposal in `quorum-fixes.patch` hunk `-337,10`: caps the delegated-memory grant expiry at the absolute deadline (grant only; recomputing the per-run timeout and rejecting post-deadline runs is a follow-up beyond the posted proposal); `issue-1151.diff`; open upstream, proposal only (not merged, not approved) | no: Proposal only (not merged, not approved): the issue is labelled status:maintainer-investigation. The diff covers the grant expiry only; recomputing the per-run timeout and rejecting post-deadline runs is a follow-up beyond the posted proposal. | `tests/test_upstream_issues.py::test_issue_1151_delegated_memory_grant_outlives_the_absolute_deadline` |
| [#1152](https://github.com/openminion/openminion/issues/1152) | `"applied_turn_steering",` | `src/openminion/modules/brain/runtime/context.py:104` | local patch proposal in `quorum-fixes.patch` hunk `-102,6`: adds `available_memory_refs` to the judge phase hint allowlist; `issue-1152.diff`; open upstream, proposal only (not merged, not approved) | no: Proposal only (not merged, not approved): the issue is labelled status:maintainer-investigation. The diff covers the judge phase hint only. | `tests/test_upstream_issues.py::test_issue_1152_judge_phase_hint_filter_drops_available_memory_refs` |
| Finding 2 (confirms [#967](https://github.com/openminion/openminion/issues/967)) | `return f"{normalized}/chat/completions"` | `src/openminion/modules/llm/providers/cortensor/adapter.py:839` | local patch proposal in `quorum-fixes.patch` hunk `-836,6`: drops the `/api/v2` prefix; no per-issue diff; not filed | n/a (not filed upstream) | `tests/test_sdk_findings.py::test_finding_cortensor_openai_chat_url_retains_api_v2_prefix` |
| Finding 3 (confirms [#872](https://github.com/openminion/openminion/issues/872)) | `def stream(` | `src/openminion/services/runtime/ingress/types.py:94` | local patch proposal in `quorum-fixes.patch` hunk `-92,7`: passes the default `timeout_s`; no per-issue diff; not filed | n/a (not filed upstream) | `tests/test_sdk_findings.py::test_finding_runtime_turn_handle_stream_ignores_default_timeout_s` |

Generated by `scripts/gen_docs.py` from the hunk headers of `docs/patches/upstream/quorum-fixes.patch` (each fix text is checked against a token in the patch's added lines) and `docs/patches/upstream/acceptability.json` (our reading of each maintainer comment); `tests/test_w8_anchor_table.py` checks each line holds its symbol in the installed 0.1.26.

<!-- /gen:anchors -->

Maintainer responses and per-issue repro commands are in [BUILDING_BLOCKS_TESTED.md](../BUILDING_BLOCKS_TESTED.md).

## Upstream Deduplication Table (`2026-12-12`)

| Existing Issue / PR | Topic Covered Upstream | Classification in Quorum |
|---|---|---|
| `openminion#1009`, `#1012` / `PR #1013` | `APIRuntime.submit_turn()` omitted `session_id` / `deliver=False` replay | **Cross-reference only** (excluded from Quorum's findings) |
| `openminion#1010` / `PR #1014` | `CortensorProvider` top-level `message` w/ `choices` & `_resolve_max_tokens()` 4096 floor | **Cross-reference only** (excluded from Quorum's findings & patch) |
| `openminion#1011` / `PR #1015` | `_build_default_plugin_registry()` ignoring `home_root` | **Cross-reference only** (excluded from Quorum's findings) |
| `openminion#1028` / `PR #1033` | `probe_provider_session()` ignoring `CORTENSOR_SESSION_ID` / `CORTENSOR_API_MODE` env overrides | **Cross-reference only** (excluded from Quorum's findings & patch) |

Finding numbers here match [BUILDING_BLOCKS_TESTED.md](../BUILDING_BLOCKS_TESTED.md), which also lists the search terms, hit counts and nearest non-duplicate issue for each finding.

---

## Patched Findings (`openminion==0.1.26`)

### Finding 2: `CortensorProvider._resolve_openai_chat_url()` emits `/api/v2/chat/completions` on default base URL (same function as #967)
- **SDK Version:** `openminion==0.1.26`
- **Location:** see row F2 of the generated anchor table
- **Repro command:** `pytest -q tests/test_sdk_findings.py -k openai_chat_url`
- **Expected:** Normalize default `/api/v2/completions` -> `/v1/chat/completions` when targeting OpenAI chat mode (matching Portal `api.cortensor.app/v1/chat/completions`).
- **Actual:** Emits `http://127.0.0.1:8080/api/v2/chat/completions`.
- **Proof the patch fixes it:** `python scripts/apply_patches.py` prints `PASS F2`.
- **Unified patch:**
```diff
--- a/src/openminion/modules/llm/providers/cortensor/adapter.py
+++ b/src/openminion/modules/llm/providers/cortensor/adapter.py
@@ -836,6 +836,10 @@
             normalized = normalized[: -len("/completions")]
         if normalized.lower().endswith("/chat/completions"):
             return normalized
+        if normalized.lower().endswith("/api/v2"):
+            normalized = normalized[: -len("/api/v2")] + "/v1"
+        elif normalized.lower().endswith("/api/v1"):
+            normalized = normalized[: -len("/api/v1")] + "/v1"
         return f"{normalized}/chat/completions"
 
     def _resolve_completion_url(self, base_url: str) -> str:
```

### Finding 3: `RuntimeTurnHandle.stream()` drops `self.timeout_s` when `timeout_s=None` (independently confirms openminion#872)
- **SDK Version:** `openminion==0.1.26`
- **Location:** see row F3 of the generated anchor table
- **Repro command:** `pytest -q tests/test_sdk_findings.py -k runtime_turn_handle_stream`
- **Expected:** `stream()` applies `effective_timeout = self.timeout_s if timeout_s is None else timeout_s` identically to `result()`.
- **Actual:** `RuntimeTurnHandle.stream(timeout_s=None)` forwards `timeout_s=None` directly to `self.handle.stream(timeout_s=timeout_s)`, silently discarding `self.timeout_s`.
- **Proof the patch fixes it:** `python scripts/apply_patches.py` prints `PASS F3`.
- **Unified patch:**
```diff
--- a/src/openminion/services/runtime/ingress/types.py
+++ b/src/openminion/services/runtime/ingress/types.py
@@ -92,7 +92,8 @@
         return self.handle.result(timeout_s=effective_timeout)
 
     def stream(self, timeout_s: float | None = None) -> Iterator[TurnChunk]:
-        return cast(Iterator[TurnChunk], self.handle.stream(timeout_s=timeout_s))
+        effective_timeout = self.timeout_s if timeout_s is None else timeout_s
+        return cast(Iterator[TurnChunk], self.handle.stream(timeout_s=effective_timeout))
 
     def cancel(self) -> bool:
         return bool(self.handle.cancel())
```

### Finding 4: `CortensorProviderConfig.session_id` defaults to `1`, false-passing unconfigured session probes
- **SDK Version:** `openminion==0.1.26`
- **Location:** see row #1133 of the generated anchor table
- **Repro command:** `pytest -q tests/test_sdk_findings.py -k default_session_id`
- **Expected:** An unconfigured `OpenMinionConfig()` with no Cortensor session created by the user reports missing session ID in `probe_provider_session()`.
- **Actual:** `session_id` defaults to `1`, so `probe_provider_session(OpenMinionConfig(), "cortensor")` returns `status="ok"`.
- **Proof the patch fixes it:** `python scripts/apply_patches.py` prints `PASS F4`.
- **Unified patch** (default stays `1`; the parser records an explicit `session_id` and the probe reports a defaulted `1` as "not configured"):
```diff
--- a/src/openminion/base/config/parser/providers.py
+++ b/src/openminion/base/config/parser/providers.py
@@ -190,6 +190,9 @@ def _build_providers_config(
             for field_name, (kind, default) in field_specs.items()
         }
         configs[name] = provider_cls(**kwargs)
+    configs["cortensor"].session_id_explicit = (
+        provider_payloads.get("cortensor", {}).get("session_id") is not None
+    )
     return ProvidersConfig(**configs)
 
 
--- a/src/openminion/base/config/providers.py
+++ b/src/openminion/base/config/providers.py
@@ -107,6 +107,7 @@ class CortensorProviderConfig:
     tool_call_strategy: str = "hybrid"
     api_mode: str = "auto"
     session_id: int = 1
+    session_id_explicit: bool = field(default=False, compare=False, repr=False)
     session_ids: list[int] = field(default_factory=list)
     session_pool: str = "auto"
     dedicated_session_ids: list[int] = field(default_factory=list)
--- a/src/openminion/services/health/probes.py
+++ b/src/openminion/services/health/probes.py
@@ -175,10 +175,9 @@ def probe_provider_session(config: Any, provider_name: str) -> ProbeResult | Non
             id="provider.cortensor.session_id",
             status="fail",
             message=(
-                "Cortensor completion mode requires at least one valid session id "
-                "(`providers.cortensor.session_id`, `providers.cortensor.session_ids`, "
-                "`providers.cortensor.dedicated_session_ids`, or "
-                "`providers.cortensor.ephemeral_session_ids`)."
+                "Cortensor completion session id is not configured (built-in default "
+                "1 is not operator config); set `providers.cortensor.session_id`, "
+                "`session_ids`, `dedicated_session_ids` or `ephemeral_session_ids`."
             ),
             remediation=(
                 "Set one or more Cortensor session lists "
@@ -318,8 +317,9 @@ def _resolve_key_source(config_key: str, env_name: str, default_env: str) -> str
 def _resolve_cortensor_session_candidates(config: Any) -> list[int]:
     seen: set[int] = set()
     results: list[int] = []
+    explicit = getattr(config.providers.cortensor, "session_id_explicit", False)
     for raw_value in [
-        config.providers.cortensor.session_id,
+        *[s for s in [config.providers.cortensor.session_id] if explicit or s != 1],
         *list(config.providers.cortensor.session_ids),
         *list(config.providers.cortensor.dedicated_session_ids),
         *list(config.providers.cortensor.ephemeral_session_ids),
```

This local fix keeps the default 1, as the maintainer asked. The upstream proposal for [#1133](https://github.com/openminion/openminion/issues/1133) is smaller: it adds no explicit-flag field (the maintainer asked for no second configuration owner) and only makes the probe warn when the session is the built-in default: [issue-1133.diff](patches/upstream/issue-1133.diff). Local fix: [quorum-fixes.patch](patches/upstream/quorum-fixes.patch).

### Finding 5: `APIRuntime` defines `close()` without `__enter__` / `__exit__` context manager protocol
- **SDK Version:** `openminion==0.1.26`
- **Location:** see row #1134 of the generated anchor table
- **Repro command:** `pytest -q tests/test_sdk_findings.py -k api_runtime_lacks_context_manager`
- **Expected:** `with APIRuntime.from_config_path(...) as runtime:` cleans up resources just like `with Agent(...)`.
- **Actual:** `APIRuntime` raises `TypeError` in `with` blocks.
- **Proof the patch fixes it:** `python scripts/apply_patches.py` prints `PASS F5`.
- **Unified patch:**
```diff
--- a/src/openminion/api/runtime.py
+++ b/src/openminion/api/runtime.py
@@ -44,6 +44,12 @@
             tool_exposure_event_sink=self._emit_tool_exposure_event,
         )
 
+    def __enter__(self) -> "APIRuntime":
+        return self
+
+    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
+        self.close()
+
     @property
     def llm(self) -> RuntimeLLMHandle:
         return self.llm_runtime
```

One command applies the whole patch to a temp copy of the installed SDK and checks the four original findings: `python scripts/apply_patches.py` ([scripts/apply_patches.py](../scripts/apply_patches.py)). Companion regression tests for the unpatched bugs live in [tests/test_sdk_findings.py](../tests/test_sdk_findings.py).

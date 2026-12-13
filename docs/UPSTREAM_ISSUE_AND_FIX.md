# Upstream `openminion/openminion` Draft Issue Reports & Fix Patches (`0.1.26`)

> Draft issue reports and fix patches for `github.com/openminion/openminion`, prepared for maintainers to review before filing.
> Verified against PyPI **`openminion==0.1.26`** and audited on **`2026-12-12`** against open issues & PRs and re-audited on **`2026-12-13`** against all open and closed issues & PRs so **zero overlaps are claimed as novel**.  
> Downloadable unified patch bundle covering all 5 novel findings: [docs/patches/openminion-0.1.26-fixes.patch](patches/openminion-0.1.26-fixes.patch).

## Upstream Deduplication Table (`2026-12-12`)

| Existing Issue / PR | Topic Covered Upstream | Classification in Quorum |
|---|---|---|
| `openminion#1009`, `#1012` / `PR #1013` | `APIRuntime.submit_turn()` omitted `session_id` / `deliver=False` replay | **Cross-reference only** (excluded from Quorum's 5 novel findings) |
| `openminion#1010` / `PR #1014` | `CortensorProvider` top-level `message` w/ `choices` & `_resolve_max_tokens()` 4096 floor | **Cross-reference only** (excluded from Quorum's 5 novel findings & patch) |
| `openminion#1011` / `PR #1015` | `_build_default_plugin_registry()` ignoring `home_root` | **Cross-reference only** (excluded from Quorum's 5 novel findings) |
| `openminion#1028` / `PR #1033` | `probe_provider_session()` ignoring `CORTENSOR_SESSION_ID` / `CORTENSOR_API_MODE` env overrides | **Cross-reference only** (excluded from Quorum's 5 novel findings & patch) |

Finding numbers here match [BUILDING_BLOCKS_TESTED.md](../BUILDING_BLOCKS_TESTED.md), which also lists the search terms, hit counts and nearest non-duplicate issue for each finding. Note on Finding 1: PR `#971` keeps the `/api/v1` → `/api/v2` normalization on purpose, so Finding 1 is a design question for maintainers, not a crash.

---

## Five Novel Non-Duplicative Patched Findings (`openminion==0.1.26`)

### Finding 1: `CortensorProvider._normalize_cortensor_base_url()` unconditionally rewrites `/api/v1` to `/api/v2`
- **SDK Version:** `openminion==0.1.26`
- **Location:** `openminion/modules/llm/providers/cortensor/adapter.py:847-870`
- **Repro command:** `pytest -q tests/test_sdk_findings.py -k base_url_forces_v1_to_v2`
- **Expected:** Preserve explicit caller-provided `/api/v1/*` paths unless left empty or on legacy `/completions` default.
- **Actual:** `CortensorProvider()._normalize_cortensor_base_url("https://router.example.org/api/v1/delegate")` rewrites to `https://router.example.org/api/v2/delegate`.
- **Proof the patch fixes it:** `python scripts/apply_patches.py` prints `PASS F1`.
- **Unified patch:**
```diff
--- a/src/openminion/modules/llm/providers/cortensor/adapter.py
+++ b/src/openminion/modules/llm/providers/cortensor/adapter.py
@@ -849,25 +853,8 @@
         if not normalized:
             return self._DEFAULT_BASE_URL
 
-        parsed = urlparse(normalized)
-        path = parsed.path or ""
-        lowered_path = path.lower()
-        replacement_path: str | None = None
-        marker = "/api/v1/"
-        marker_length = len(marker)
-
-        marker_index = lowered_path.find(marker)
-        if marker_index >= 0:
-            replacement_path = (
-                f"{path[:marker_index]}/api/v2/{path[marker_index + marker_length :]}"
-            )
-        elif lowered_path.endswith("/api/v1"):
-            replacement_path = f"{path[: -len('/api/v1')]}/api/v2"
-
-        if replacement_path is None:
-            return normalized
-
-        return urlunparse(parsed._replace(path=replacement_path))
+        # Preserve explicit caller-configured /api/v1* paths.
+        return normalized
 
     def _resolve_positive_int(self, raw_value: Any, *, default_value: int) -> int:
         try:
```

### Finding 2: `CortensorProvider._resolve_openai_chat_url()` emits `/api/v2/chat/completions` on default base URL
- **SDK Version:** `openminion==0.1.26`
- **Location:** `openminion/modules/llm/providers/cortensor/adapter.py:833-839` & `openminion/base/config/providers.py:91`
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

### Finding 3: `RuntimeTurnHandle.stream()` drops `self.timeout_s` when `timeout_s=None`
- **SDK Version:** `openminion==0.1.26`
- **Location:** `openminion/services/runtime/ingress/types.py:90-95`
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
- **Location:** `openminion/base/config/providers.py:109` (distinct from `#1028`/`#1033` env override wiring)
- **Repro command:** `pytest -q tests/test_sdk_findings.py -k default_session_id`
- **Expected:** An unconfigured `OpenMinionConfig()` with no Cortensor session created by the user reports missing session ID in `probe_provider_session()`.
- **Actual:** `session_id` defaults to `1`, so `probe_provider_session(OpenMinionConfig(), "cortensor")` returns `status="ok"`.
- **Proof the patch fixes it:** `python scripts/apply_patches.py` prints `PASS F4`.
- **Unified patch:**
```diff
--- a/src/openminion/base/config/providers.py
+++ b/src/openminion/base/config/providers.py
@@ -106,7 +106,7 @@
     api_key_env: str = "CORTENSOR_API_KEY"
     tool_call_strategy: str = "hybrid"
     api_mode: str = "auto"
-    session_id: int = 1
+    session_id: int = 0
     session_ids: list[int] = field(default_factory=list)
     session_pool: str = "auto"
     dedicated_session_ids: list[int] = field(default_factory=list)
```

### Finding 5: `APIRuntime` defines `close()` without `__enter__` / `__exit__` context manager protocol
- **SDK Version:** `openminion==0.1.26`
- **Location:** `openminion/api/runtime.py:34-46, 171-182`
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

One command applies the whole patch to a temp copy of the installed SDK and checks all five: `python scripts/apply_patches.py` ([scripts/apply_patches.py](../scripts/apply_patches.py)). Companion regression tests for the unpatched bugs live in [tests/test_sdk_findings.py](../tests/test_sdk_findings.py).

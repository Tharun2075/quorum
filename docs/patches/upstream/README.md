# Tested fixes for our filed openminion issues

## One bundle: [quorum-fixes.patch](quorum-fixes.patch)

Every source fix below in one patch, made against the pinned SDK (`openminion==0.1.26`, the version Quorum installs).
It applies with a single `git apply` and is checked on every test run by `tests/test_w7_patch_bundle.py`:
the test copies the installed 0.1.26 package to a temp dir, runs `git apply --check`, applies the bundle,
then runs `tests/test_upstream_issues.py` against the patched copy. Those tests pin each bug as it is on 0.1.26,
so with the bundle all of them must fail (they do: 6 of 6). `scripts/apply_patches.py` does the same for the four SDK findings.
The bundle carries source changes only; the upstream test files are in the per-issue diffs below (they target `dev`, not the 0.1.26 wheel).
Still no PRs: the maintainer asked for issues, not PRs.

Apply to a 0.1.26 source tree (files under `src/openminion/`):

```bash
git apply --check docs/patches/upstream/quorum-fixes.patch && git apply docs/patches/upstream/quorum-fixes.patch
```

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

#1133 appears once: the 0.1.26 patch and the issue diff change the same default, so the bundle holds that line once.

## Per-issue diffs against openminion `dev`

Each diff is `git diff base-dev..<branch>` from a local clone of openminion `dev` @ `8744a8a06923`.
They modify Apache-2.0 OpenMinion code (see [NOTICE](../../../NOTICE)).
None of them is pushed or opened as a PR yet. A maintainer reproduced all 6 issues at dev 8744a8a on 2026-12-13; the fixes are proposals, not merged.
Test results are from our local run on 2026-12-13. Not run: `make ci-check`, hosted CI, live providers.
The upstream suite is flaky on clean dev (34-46 failures run to run); "none new" means no failure that is not also on dev.

| Diff | Issue | What it changes | Test result |
|---|---|---|---|
| [issue-1132.diff](issue-1132.diff) | [#1132](https://github.com/openminion/openminion/issues/1132) `import_bundle()` stores nothing | `bundle.py`: result gets `"imported": False`, docstring points to `MemoryService.import_bundle_snapshot`, unknown `bundle.version` raises `InvalidArgumentError`; 3 tests | dev 3 failed 6 passed -> 9 passed; suite none new except 2 known load flakes (pass 3/3 alone) |
| [issue-1131.diff](issue-1131.diff) | [#1131](https://github.com/openminion/openminion/issues/1131) `@tool` on an instance method never binds `self` | `decorator.py`: a `_ToolMethod` descriptor binds `self` when the decorated function is reached through an instance; plain functions are unchanged | new `test_tool_on_instance_method_binds_self` fails on dev, passes with the diff; `tests/tools` + `tests/api` agent suites: 2 failed / 2724 passed on dev, 2 failed / 2725 passed with the diff (the same 2 tests fail before and after) |
| [issue-1133.diff](issue-1133.diff) | [#1133](https://github.com/openminion/openminion/issues/1133) default `session_id=1` passes the doctor probe | `session_id` default 1 -> 0 in the dataclass and the parser, so the probe reports "not configured"; 2 existing key-only tests now set `session_id=1` explicitly | dev 1 failed 3 passed -> 4 passed; Cortensor/session files 14 fails vs 16 on dev, none new. Behaviour change: configs that rely on an implicit session 1 must set it |
| [issue-1137.diff](issue-1137.diff) | [#1137](https://github.com/openminion/openminion/issues/1137) ToolSpec execution loses two failure paths | `registry_toolspec.py`: watch-target mismatch returns an `ok=False` `POLICY_DENIED` result; a handler's `ToolExecutionResult` passes through unchanged | 2 new tests fail on dev -> 20 passed in file; suite none new |
| [issue-1138.diff](issue-1138.diff) | [#1138](https://github.com/openminion/openminion/issues/1138) supersede import and empty-scope export | `merger.py`: exact-id conflict in preserve mode supersedes the old record; `service.py`: `scopes=[]` exports all candidates | dev 2 failed 1 passed -> 8 passed; suite none new except the same 2 load flakes |

#1134 (`APIRuntime` has no `with`): the fix is the `__enter__`/`__exit__` hunk in [../openminion-0.1.26-fixes.patch](../openminion-0.1.26-fixes.patch).

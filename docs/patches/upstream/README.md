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

| Issue | File:line (0.1.26) | Test that shows the bug (passes on 0.1.26, fails with the bundle) | Apply |
|---|---|---|---|
| [#1131](https://github.com/openminion/openminion/issues/1131) | `src/openminion/tools/decorator.py:275`, `:340` | `pytest -q tests/test_upstream_issues.py -k 1131` | bundle |
| [#1132](https://github.com/openminion/openminion/issues/1132) | `src/openminion/modules/memory/portability/bundle.py:59` | `pytest -q tests/test_upstream_issues.py -k 1132` | bundle |
| [#1133](https://github.com/openminion/openminion/issues/1133) | `src/openminion/base/config/providers.py:109`, `base/config/parser/providers.py:135` | `pytest -q tests/test_sdk_findings.py -k default_session_id` | bundle |
| [#1134](https://github.com/openminion/openminion/issues/1134) | `src/openminion/api/runtime.py:47` | `pytest -q tests/test_sdk_findings.py -k context_manager` | bundle |
| [#1137](https://github.com/openminion/openminion/issues/1137) | `src/openminion/modules/tool/runtime/registry_toolspec.py:193`, `:287` | `pytest -q tests/test_upstream_issues.py -k 1137` | bundle |
| [#1138](https://github.com/openminion/openminion/issues/1138) | `src/openminion/modules/memory/portability/merger.py:376`, `:394`, `service.py:120` | `pytest -q tests/test_upstream_issues.py -k 1138` | bundle |
| Finding 2, not filed | `src/openminion/modules/llm/providers/cortensor/adapter.py:839` | `python scripts/apply_patches.py` (F2) | bundle |
| Finding 3, not filed | `src/openminion/services/runtime/ingress/types.py:95` | `python scripts/apply_patches.py` (F3) | bundle |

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

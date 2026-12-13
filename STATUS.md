# STATUS — Quorum (`v0.1.0`)

Last verified: `2026-12-13T09:02Z`  
OpenMinion SDK: `openminion==0.1.26` on Python `3.11.13` · Submission target: **DoraHacks Hackathon #5 (`2418`)** (+ 6 upstream issues filed in `openminion/openminion`, all open)

## What Runs Today (Empirically Verified)
- **Automated Test Suite (`T1–T9`, SDK findings, 6 upstream-issue repros & Brand Check):** `.venv/bin/pytest -q` -> **92 passed** (`2026-12-13T09:00Z`) (`0` failures, `0` skipped), generating [evidence/brand_palette_check.json](evidence/brand_palette_check.json); regenerate it from `BRAND.lock` with `python scripts/check_project_branding.py` (also covers `video/cards/title-card-v6.html`).
- **One-Command Verification (`./scripts/verify.sh`):** Cleanly runs venv setup, editable install, `pytest -q`, and offline `quorum replay evidence/run.jsonl --call 7`.
- **OpenMinion Diagnostics (`doctor`):** `export QUORUM_LOCAL_API_KEY=local` (any non-empty value; local MLX/Ollama servers ignore it, but without it `doctor` exits `1` with "OpenAI provider is configured but API key is missing") then `openminion --dir "$PWD" --config .openminion/agents.json doctor --check-turn --json` -> exited `0` (`ok=True`, `fail=0`, `warn=3`, `27` checks, real local model `HTTP 200 OK` turn in [evidence/doctor_check_turn.json](evidence/doctor_check_turn.json)).
- **OpenMinion Runtime Execution (`evidence/sdk_events.json`):**
  - `APIRuntime` booted (`106` tools, `runtime_mode: "brain"`).
  - `subagent.run()` executed cleanly inside isolated `SubagentRunContext` returning typed `IssueClusterSummary` embedded in [evidence/digest.md](evidence/digest.md).
  - `ToolRegistry.execute_calls()` executed `fetch_openminion_issues` + all `10` `quorum_consensus_call` claims (`tools_executed_count: 11`).
  - `PolicyCtl` enforced `REQUIRE_CONFIRM` on `WRITE_SAFE + dangerous=True` `write_issue_digest`: `deny` blocked disk write (live run: `approval_records` entry `decision: rejected`, `file_written: false`), while `tests/test_quorum.py` proves `allow_once` grants and executes the write.
  - `resume_digest()` restores `APIRuntime`, `plan.json`, `run.jsonl`, and `MemoryBundle`, then executes remaining claims `6–10` with `0` duplicates. Tested offline only (`pytest -k "resume"`: `tests/test_a_sdk.py::test_a_resume_goes_through_sdk_session`, `tests/test_quorum.py::test_t5_and_t6_session_resume_and_offline_replay`); the recorded live run did not resume (`session_resumed: false`).
- **Cortensor Route Probes ([evidence/probe-history.jsonl](evidence/probe-history.jsonl)):**
  - Probed `9` times from `2026-12-12T10:55:24Z` through `2026-12-12T11:34:32Z`:
    - `https://router1-t0.cortensor.app` -> `HTTP 502` on `/api/v1/ping`, `/mcp`, `/api/v1/delegate`, `/api/v1/validate`; `HTTP 404` on `/api/v3/delegate`.
    - `https://router1-t1a.cortensor.app/api/v1/ping` -> `HTTP 502`.
    - `https://rpool.cortensor.app/api/v1/ping` -> `HTTP 403` (`router pool is private; use the API gateway`).
    - `https://api.cortensor.app/health` -> `HTTP 200`; `/v1/models` -> `HTTP 401 missing_api_key` (**Portal optional per Hackathon #5 rules**: `"Portal is optional for qualification while access and capacity are limited ... Participants without access will not be penalized."`).
  - **Three distinct healthy local MLX models (`HTTP 200`):** `:8082` (`mlx-qwen2.5-vl-7b-instruct-8bit`), `:8091` (`mlx-community/gemma-4-e4b-it-8bit`), `:8092` (`mlx-community/Qwen3-8B-4bit`).
- **Full 10-Claim Multi-Model Digest (`quorum-cce24d766e`, Cortensor Portal run 2026-12-13):**
  - Completed `10/10` claims across Portal `gemma4` (7 final votes with `gw-…` request ids) and 3 local model families as `FALLBACK` (`mean score = 0.840`; `8` agreed `FALLBACK` claims + Call #7 injected split and Call #10 natural split, each retried -> denied -> **`UNVERIFIED`** with all 3 outputs attached) + issue-derived **Maintainer Triage Matrix** in [evidence/digest.md](evidence/digest.md).
- **Clean-Clone README Test (`/tmp/quorum-fresh-test`):**
  - `python3.11 -m venv .venv && pip install -e ".[dev]"`: `17.49s` | `pytest -q`: `11.27s` | `replay --call 7`: `1.85s` | `probe`: `5.92s` | live 10-claim `digest`: `45.99s` (total `82.52s`).
- **Visual Consistency & Workbench Screenshots:** Exported [evidence/workbench.html](evidence/workbench.html), [docs/index.html](docs/index.html), [docs/quorum-mark.svg](docs/quorum-mark.svg), and Light/Dark Workbench + Title/Closing Card screenshots in [docs/screenshots/](docs/screenshots/) matching [BRAND.lock](BRAND.lock) with `0` violations ([evidence/brand_palette_check.json](evidence/brand_palette_check.json)).

## Upstream Issues Filed in `openminion/openminion` (6)
| Issue | Building block | SDK `file:line` (0.1.26) | Repro (offline) | Fix | State |
|---|---|---|---|---|---|
| [#1131](https://github.com/openminion/openminion/issues/1131) `@tool` on an instance method never binds `self` | `@tool` decorator | `tools/decorator.py:10`, `:210` | `pytest -k test_issue_1131` | none yet | open; confirmed by maintainer ([comment](https://github.com/openminion/openminion/issues/1131#issuecomment-7669316822)): missing `self` confirmed, the method contract needs a design decision |
| [#1132](https://github.com/openminion/openminion/issues/1132) `import_bundle()` returns a summary, stores nothing, accepts any version | `MemoryBundle` | `memory/portability/bundle.py:54` | `pytest -k test_issue_1132` | [issue-1132.diff](docs/patches/upstream/issue-1132.diff) | open; confirmed by maintainer ([comment](https://github.com/openminion/openminion/issues/1132#issuecomment-7669317246)): behaviour verified, framed as an API/doc clarity report, not data loss (label `documentation`) |
| [#1133](https://github.com/openminion/openminion/issues/1133) default Cortensor `session_id=1` passes the doctor probe | Diagnostics / `doctor` | `base/config/providers.py:109`, `parser/providers.py:135`, `services/health/probes.py:164` | `pytest -k test_finding_cortensor_default_session_id_1_false_passes_probe` | [issue-1133.diff](docs/patches/upstream/issue-1133.diff) | open; confirmed by maintainer ([comment](https://github.com/openminion/openminion/issues/1133#issuecomment-7669317644)): default and probe output confirmed; changing the default is a behaviour change, not approved |
| [#1134](https://github.com/openminion/openminion/issues/1134) `APIRuntime` has `close()` but no `with` support | `APIRuntime` | `api/runtime.py:171` | `pytest -k test_finding_api_runtime_lacks_context_manager_protocol` | hunk in [openminion-0.1.26-fixes.patch](docs/patches/openminion-0.1.26-fixes.patch) | open; confirmed by maintainer ([comment](https://github.com/openminion/openminion/issues/1134#issuecomment-7669317998)): treated as an additive lifecycle proposal (label `enhancement`) |
| [#1137](https://github.com/openminion/openminion/issues/1137) ToolSpec execution: (A) watch-target denial raises out of `execute_calls`, the sibling call never runs; (B) a failed `ToolExecutionResult` is reported as ok | `ToolRegistry` | `modules/tool/runtime/registry_toolspec.py:287` (A), `:192` (B) | `pytest -k test_issue_1137` | [issue-1137.diff](docs/patches/upstream/issue-1137.diff) | open; confirmed by maintainer ([comment](https://github.com/openminion/openminion/issues/1137#issuecomment-7669316424)): both confirmed; A is not an authorization bypass (the denial holds); B passthrough not approved |
| [#1138](https://github.com/openminion/openminion/issues/1138) (A) supersede import leaves both versions active; (B) full export with `scopes=[]` drops candidates | `MemoryBundle` / memory portability | `memory/portability/merger.py`, `service.py:112` | `pytest -k test_issue_1138` | [issue-1138.diff](docs/patches/upstream/issue-1138.diff) | open; confirmed by maintainer ([comment](https://github.com/openminion/openminion/issues/1138#issuecomment-7669316031)): both cases confirmed, given priority; our patch and tests welcome as proposal evidence |

**6/6 issues independently reproduced by an openminion maintainer at dev 8744a8a (2026-12-13); fixes are proposals, not merged.** All six are still open with label `status:maintainer-investigation`; none is accepted for merge.

- Two older findings are confirmations, not new filings: Finding 2 (same function as [#967](https://github.com/openminion/openminion/issues/967)) and Finding 3 (confirms [#872](https://github.com/openminion/openminion/issues/872)). Finding 1 is withdrawn (fixed upstream by PR #971).
- `https://dorahacks.io/hackathon/2418/detail` is gated behind an AWS WAF human verification challenge (not bypassed).

## Waiting On
1. Maintainer decisions on the 6 issues above (confirmed, not merged).
2. Portal `oss-120b` / `qwen` capacity, for a run with 3 Portal models (run `quorum-cce24d766e` used Portal `gemma4` plus 3 local models).

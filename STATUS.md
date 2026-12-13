# STATUS — Quorum (`v0.1.0`)

Last verified: `2026-12-12T17:47Z`  
OpenMinion SDK: `openminion==0.1.26` on Python `3.11.13` · Submission target: **DoraHacks Hackathon #5 (`2418`)** (+ draft upstream `openminion/openminion` issues/PR)

## What Runs Today (Empirically Verified)
- **Automated Test Suite (`T1–T9`, 4 SDK Findings & Brand Check):** `.venv/bin/pytest -q` -> **45 passed** (`0` failures, `0` skipped), generating [evidence/brand_palette_check.json](evidence/brand_palette_check.json); regenerate it from `BRAND.lock` with `python scripts/check_project_branding.py` (also covers `video/cards/title-card-v6.html`).
- **One-Command Verification (`./scripts/verify.sh`):** Cleanly runs venv setup, editable install, `pytest -q`, and offline `quorum replay evidence/run.jsonl --call 7`.
- **OpenMinion Diagnostics (`doctor`):** `export QUORUM_LOCAL_API_KEY=local` (any non-empty value; local MLX/Ollama servers ignore it, but without it `doctor` exits `1` with "OpenAI provider is configured but API key is missing") then `openminion --dir "$PWD" --config .openminion/agents.json doctor --check-turn --json` -> exited `0` (`ok=True`, `fail=0`, `warn=3`, `27` checks, real local model `HTTP 200 OK` turn in [evidence/doctor_check_turn.json](evidence/doctor_check_turn.json)).
- **OpenMinion Runtime Execution (`evidence/sdk_events.json`):**
  - `APIRuntime` booted (`106` tools, `runtime_mode: "brain"`).
  - `subagent.run()` executed cleanly inside isolated `SubagentRunContext` returning typed `IssueClusterSummary` embedded in [evidence/digest.md](evidence/digest.md).
  - `ToolRegistry.execute_calls()` executed `fetch_openminion_issues` + all `10` `quorum_consensus_call` claims (`tools_executed_count: 11`).
  - `PolicyCtl` enforced `REQUIRE_CONFIRM` on `WRITE_SAFE + dangerous=True` `write_issue_digest`: `deny` blocked disk write (`Denied by policy: operation requires explicit confirmation`, `file_written: false`), while `tests/test_quorum.py` proves `allow_once` grants and executes the write.
  - `resume_digest()` restores `APIRuntime`, `plan.json`, `run.jsonl`, and `MemoryBundle`, then executes remaining claims `6–10` cleanly with `0` duplicates (`sdk_session_restored: True`).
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
- **Visual Consistency & Workbench Screenshots:** Exported [evidence/workbench.html](evidence/workbench.html), [docs/index.html](docs/index.html), [docs/quorum-mark.svg](docs/quorum-mark.svg), and Light/Dark Workbench + Title/Closing Card screenshots in [docs/screenshots/](docs/screenshots/) matching `study/brand-proposal.json` with `0` violations ([evidence/brand_palette_check.json](evidence/brand_palette_check.json)).

## Discord Feed & Upstream Audit (`2026-12-12T11:31Z` Feed Check)
- **Cortensor Discord (`DISCORD-FEED.md`, `updated: 2026-12-12T11:31Z`):**
  - **Portal / Keys:** `2026-12-12T10:52:06Z` (`#build-ground` — Beddu) asked if Portal `oss-20b` keys are open for Hackathon #5; still unanswered as of `11:31Z`. Earlier team guidance stands: `"focus on sdk first righ now, portal is optional"` (`2026-10-21T23:24Z`, Ryuma) and `"asking gemma4 as optional, not oss20b"` (`2026-10-21T22:56Z`).
  - **Submission Repo:** Confirmed `"Only dorahacks right now"` (`2026-12-10T11:44Z`, Magnus) and `"you can submit via dorahack for entry and all issues/pr via github"` (`2026-12-12T02:47Z`, 0xGhost_Dev). No dedicated Hackathon #5 PR repo exists.
  - **Router `502` / Deadline:** Zero reports or maintenance notices for `router1-t0.cortensor.app` `HTTP 502` across `#announcements`, `#support`, or `#bug-report`; no deadline change announced (`2026-12-19 07:59 UTC` stands).
- **Public DoraHacks Page & `openminion/openminion` GitHub (`2026-12-12T11:34Z`):**
  - `https://dorahacks.io/hackathon/2418/detail` is gated behind an AWS WAF human verification challenge (not bypassed).
  - Latest upstream OpenMinion issue `#1119` (`2026-12-12T10:36Z`, `memory_use_refs` closure error) and `PR #1117` checked — zero overlap with Quorum's **4 SDK findings**.

## ASK IN DISCORD
1. Is `router1-t0.cortensor.app` (returning `HTTP 502` on `/api/v1/ping`, `/mcp`, `/delegate`, `/validate`) deprecated or replaced by another trial router URL for Hackathon #5?
2. Since `getwaitlist.com` ID `18917` on `cortensor.network` errors out, is signing up directly at `portal.cortensor.network/sign-up` the intended route for optional Portal testing?


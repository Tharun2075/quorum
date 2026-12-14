# What We Learned — Actionable Product Feedback (`OpenMinion 0.1.26` & Cortensor)

This note documents empirical findings from building **Quorum** on `openminion==0.1.26`, probing every public Cortensor route across multiple timestamps ([evidence/probe-history.jsonl](evidence/probe-history.jsonl)), and running real multi-model consensus across three distinct local open models (`mlx-qwen2.5-vl-7b-instruct-8bit`, `mlx-community/gemma-4-e4b-it-8bit`, `mlx-community/Qwen3-8B-4bit`). Per official Hackathon #5 rules, **Portal access is optional** while access and capacity are limited (`"Participants without access will not be penalized"`).

---

## 1. Cortensor Route Topology, Outage Handling & Waitlist Inspection

Every reachable route probed on `2026-12-12` is recorded with UTC timestamps in [evidence/probe-history.jsonl](evidence/probe-history.jsonl):

| Route Investigated | Observed HTTP Status | Root Cause / What It Means | Tested Mitigation in Quorum |
|---|---|---|---|
| `https://router1-t0.cortensor.app` (`/api/v1/ping`, `/mcp`, `/api/v1/delegate`, `/api/v1/validate`, `/api/v3/delegate`) | `502` on `/api/v1/*` and `/mcp`; `404` on `/api/v3/delegate` | Trial public router gateway unreachable upstream | Quorum treats router failure as a first-class tested path: catches `ProviderError`, routes to 3 distinct local open models, and stamps `FALLBACK` (`test_t3` + live run) |
| `https://router1-t1a.cortensor.app/api/v1/ping` | `502 Bad Gateway` (`nginx/1.18.0`) | Secondary public router origin down | Logged in `probe-history.jsonl` |
| `https://rpool.cortensor.app/api/v1/ping` | `403 Forbidden` (`router pool is private; use the API gateway`) | Internal router pool intentionally rejects direct calls | Confirmed `api.cortensor.app` is the hosted gateway |
| `https://api.cortensor.app/health` & `/v1/models` | `/health` `200` (`11` tracked sessions); `/v1/models` `401 missing_api_key` | Hosted Portal gateway is up behind auth; Portal is **optional per official rules** | Ready to accept `CORTENSOR_API_KEY` if supplied |
| `https://www.cortensor.network/` ("Portal" waitlist) & `https://portal.cortensor.network/sign-up` | `www.cortensor.network` embeds `getwaitlist.com` ID `18917` (currently returns error loading ID 18917); `portal.cortensor.network/sign-up` serves free Clerk sign-up | Portal onboarding requires human OAuth/email sign-up or waitlist access | Inspected only; form fields documented in `STATUS.md` for owner |

- **Recommendation for Cortensor Maintainers:** Expose one read-only `/api/v1/status` health endpoint alongside `/api/v1/delegate`, fix the `getwaitlist.com` ID `18917` widget error on `www.cortensor.network`, and document Portal vs open router test URLs in one canonical checklist.

---

## 2. Multi-Model Consensus Reveals Real Paraphrase & Omission Behavior

Running the 3 miners on **three genuinely distinct local models** (`mlx-qwen2.5-vl-7b-instruct-8bit` on `:8082`, `mlx-community/gemma-4-e4b-it-8bit` on `:8091`, and `mlx-community/Qwen3-8B-4bit` on `:8092`) surfaced two practical engineering lessons:
1. **Reasoning / Thinking Tokens Exhaust Small `max_tokens` Budgets:** `Qwen3-8B` and `Gemma-4-E4B` emit `<think>` reasoning tokens by default under `mlx_lm.server`, returning `message.content = None` at `max_tokens=120`. Passing `chat_template_kwargs={"enable_thinking": False}` and `max_tokens=320` yields crisp factual summaries across all three architectures.
2. **Length Asymmetry vs. Factual Drift in Consensus Scoring:** Pure set-Jaccard falsely flagged honest paraphrases between concise `Qwen3-8B` and detailed `Gemma-4-E4B` answers as splits, whereas blending Dice with Szymkiewicz-Simpson overlap (`0.55 * dice + 0.45 * overlap`) gated by `#issue-ID` Jaccard keeps multi-model agreement naturally in `0.86–0.97` while catching injected/divergent splits (`0.20` on Call #7).

---

## 3. Nine Upstream Issues Filed in `openminion==0.1.26`

We filed 9 issues in `openminion/openminion`; the first six each have an offline repro in [tests/test_upstream_issues.py](tests/test_upstream_issues.py) or [tests/test_sdk_findings.py](tests/test_sdk_findings.py):
- [#1131](https://github.com/openminion/openminion/issues/1131): `@tool` on an instance method never binds `self`.
- [#1132](https://github.com/openminion/openminion/issues/1132): `import_bundle()` returns a summary, stores nothing, and accepts any version.
- [#1133](https://github.com/openminion/openminion/issues/1133): the default Cortensor `session_id=1` passes the `doctor` probe.
- [#1134](https://github.com/openminion/openminion/issues/1134): `APIRuntime` has `close()` but no `with` support.
- [#1137](https://github.com/openminion/openminion/issues/1137): a watch-target denial raises out of `execute_calls` and the sibling call never runs; a failed `ToolExecutionResult` is reported as ok.
- [#1138](https://github.com/openminion/openminion/issues/1138): a supersede import leaves both versions active; a full export with `scopes=[]` drops candidates.
- [#1150](https://github.com/openminion/openminion/issues/1150): a ToolSpec handler that raises is run a second time with (ctx, args) swapped.
- [#1151](https://github.com/openminion/openminion/issues/1151): `subagent(deadline_iso=...)` is checked once at build time; later runs ignore the deadline.
- [#1152](https://github.com/openminion/openminion/issues/1152): the `brain(closure)` judge phase hint filter drops `available_memory_refs`, so a cited memory ref can never validate.

Finding 2 is the same function as `#967` and Finding 3 confirms `#872`; both are confirmations, not new filings. Finding 1 is withdrawn (PR #971). Proposed fixes live in [docs/patches/upstream/](docs/patches/upstream/README.md) and [docs/patches/openminion-0.1.26-fixes.patch](docs/patches/openminion-0.1.26-fixes.patch).

**9/9 public issues independently confirmed by an openminion maintainer (6 at dev 8744a8a on 2026-12-13, then #1150, #1151, #1152).** All nine are still open. One docs PR is merged ([#1156](https://github.com/openminion/openminion/pull/1156), for #1133, now `status:awaiting-release`); docs PR [#1155](https://github.com/openminion/openminion/pull/1155) (for #1132) is accepted in review but not merged. The code fixes stay proposals: the fix plans were revised after maintainer review and none is approved or merged. One more finding went to the maintainer as a private security report (count only).

---

## 4. Security & Hygiene Notes

- Verified secret-free repository and artifacts (`.env` gitignored; `.env.example` contains placeholders only; zero keys in code, JSONL logs, or HTML workbench).
- Any security-relevant findings are handled privately per [SECURITY.md](https://github.com/openminion/openminion/blob/main/SECURITY.md).

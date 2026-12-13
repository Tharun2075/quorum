# Quorum Weekly Issue Digest: `openminion/openminion`

> **AI-generated issue digest; not professional, security, or legal advice. Verify critical claims against upstream source records.**

- **Session ID:** `quorum-9b8d221339`
- **Generated:** `2026-12-13T14:26:01.166255+00:00`
- **Counts:** `10` claims | `8` VERIFIED | `2` UNVERIFIED | `0` OVERRIDDEN | `0` FALLBACK | `0` TIMEOUT
- **Miner Roster (3 distinct models):** `local-standin-m1` -> `mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local-standin-m2` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-standin-m2-injected` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-standin-m3` -> `mlx-community/Qwen3-8B-4bit`, `local-standin-m3-injected` -> `mlx-community/Qwen3-8B-4bit`

## Subagent Cluster Synthesis (parent turn -> `Handoff` `delegate_cluster_summary` -> `cluster_worker` / `IssueClusterSummary`)

### `cli_and_doctor` (issues `[1103, 1098, 1097, 1089, 1088, 1082]`, via `handoff`)
- **Headline:** Various CLI and doctor commands have issues related to storage, configuration, and output formatting
- **Key Theme:** CLI functionality and error handling
- **Recommended Action:** Investigate and address the specific issues with the CLI commands, particularly focusing on storage verification, error handling, and output formatting.

### `config_and_storage` (issues `[1075, 1066, 1055]`, via `handoff`)
- **Headline:** Configuration and storage issues related to config parsing and handling
- **Key Theme:** Configuration parsing and storage handling
- **Recommended Action:** Review and update configuration handling logic to address deprecated keys, error handling, and UTF-8 BOM issues in JSON files.

### `tools_and_security` (issues `[1116, 1105, 1104, 1086]`, via `handoff`)
- **Headline:** Tool and security issues related to argument coercion, scope validation, typo handling, and dangerous command detection
- **Key Theme:** Tool argument validation, security risk classification, and command detection improvements
- **Recommended Action:** Address the issues by improving argument coercion logic, validating scope parameters, handling typos explicitly, and enhancing the dangerous command detector to account for common variants.

### `memory_and_runtime` (issues `[1084, 1080, 1054, 1046]`, via `handoff`)
- **Headline:** Memory and runtime issues in the system
- **Key Theme:** Memory management and daemon lifecycle issues
- **Recommended Action:** Investigate and address memory retention issues, ensure proper daemon termination, and validate HTTP request handling for stability.

### `ci_and_release` (issues `[1077, 1052, 1051]`, via `handoff`)
- **Headline:** Issues related to CI/CD and release processes
- **Key Theme:** Continuous Integration and Release Management
- **Recommended Action:** Investigate and address the issues related to automatic runtime packaging, test-configs directory inclusion, and the opt-in closed run test failures.

### `docs_and_dx` (issues `[1113, 1111, 1109, 1107, 1095]`, via `handoff`)
- **Headline:** Documentation and DX issues across multiple tickets
- **Key Theme:** Documentation inaccuracies and missing information
- **Recommended Action:** Review and update documentation to reflect correct commands, parameters, and dependencies. Ensure that all examples and references are accurate and up-to-date.

## Maintainer Triage Matrix (Actionable Next Steps & Decisions)

| Cluster | Priority | Affected SDK Component | Issue Links | Concrete Next Action | Triage Disposition |
|---|---|---|---|---|---|
| `providers_and_llm` | **P1 (evidence score 5: #1068 says 'crash' +3, repro in #1081 +1, 5 reports +1, voted P2 +0; voted P2 2/3)** | `openminion/modules/llm/providers/` | [#1087](https://github.com/openminion/openminion/issues/1087), [#1081](https://github.com/openminion/openminion/issues/1081), [#1074](https://github.com/openminion/openminion/issues/1074), [#1068](https://github.com/openminion/openminion/issues/1068) | (miner vote; names `generation_defaults` from the issues) fix generation_defaults in the runtime config | TRIAGED (VERIFIED, score=0.69) — Ready for targeted fix PR. |
| `cli_and_doctor` | **P2 (evidence score 4: #1103 says 'OperationalError' +2, repro in #1103 +1, 6 reports +1, voted P2 +0; voted P2 2/3)** | `openminion/cli/ & services/health/probes.py` | [#1103](https://github.com/openminion/openminion/issues/1103), [#1098](https://github.com/openminion/openminion/issues/1098), [#1097](https://github.com/openminion/openminion/issues/1097), [#1089](https://github.com/openminion/openminion/issues/1089) | (miner vote; names `load_cli_manager` from the issues) fix load_cli_manager in src/openminion/base/config/manager.py | TRIAGED (VERIFIED, score=0.76) — Ready for targeted fix PR. |
| `config_and_storage` | **P1 (evidence score 6: #1055 says 'crash' +3, #1075 also says 'dropped' +1, repro in #1066 +1, voted P1 +1; voted P1 2/3)** | `openminion/base/config/ & storage/` | [#1075](https://github.com/openminion/openminion/issues/1075), [#1066](https://github.com/openminion/openminion/issues/1066), [#1055](https://github.com/openminion/openminion/issues/1055) | (miner vote; names `openminion/base/config/parser/payload.py` from the issues) Update the JSON parser in openminion/base/config/parser/payload.py to handle UTF-8 BOM and validate config keys for legacy provider and agent model compatibility. | TRIAGED (VERIFIED, score=0.67) — Ready for targeted fix PR. |
| `tools_and_security` | **P1 (evidence score 5: #1105 says 'security-relevant' +3, #1104 also says 'silently' +1, repro in #1105 +1, voted P2 +0; voted P2 1/3)** | `openminion/modules/tool/ & policy/` | [#1116](https://github.com/openminion/openminion/issues/1116), [#1105](https://github.com/openminion/openminion/issues/1105), [#1104](https://github.com/openminion/openminion/issues/1104), [#1086](https://github.com/openminion/openminion/issues/1086) | (retry by mlx-community/gemma-4-e4b-it-8bit; names `min_scope` from the issues) validate min_scope in @tool | HOLD — miner decision split (score=0.34 < threshold=0.67; majority label=tools_and_security; dissenting=local-standin-m1=no decision, local-standin-m3 same label, priority P1 vs P2) (`UNVERIFIED`; human review required). |
| `memory_and_runtime` | **P2 (evidence score 2: #1046 says 'drops' +1, repro in #1084 +1, voted P2 +0; voted P2 3/3)** | `openminion/modules/memory/ & runtime/` | [#1084](https://github.com/openminion/openminion/issues/1084), [#1080](https://github.com/openminion/openminion/issues/1080), [#1054](https://github.com/openminion/openminion/issues/1054), [#1046](https://github.com/openminion/openminion/issues/1046) | (miner vote; names `src/openminion/modules/a2a/transport/http_server.py` from the issues) Review and fix the HTTP boundary bugs in `src/openminion/modules/a2a/transport/http_server.py`. | TRIAGED (VERIFIED, score=0.97) — Ready for targeted fix PR. |
| `ci_and_release` | **P2 (evidence score 3: #1051 says 'AttributeError' +2, repro in #1051 +1, voted P2 +0; voted P2 2/3)** | `.github/workflows/ & packaging/` | [#1077](https://github.com/openminion/openminion/issues/1077), [#1052](https://github.com/openminion/openminion/issues/1052), [#1051](https://github.com/openminion/openminion/issues/1051) | (retry by mlx-community/Qwen3-8B-4bit; names `vars.runtime_packaging_client_id` from the issues) Add vars.RUNTIME_PACKAGING_CLIENT_ID and secrets.RUNTIME_PACKAGING_APP_PRIVATE_KEY to openminion/openminion | TRIAGED (VERIFIED, score=0.74) — Ready for targeted fix PR. |
| `docs_and_dx` | **P3 (evidence score -2: 5 reports +1, docs cluster -2, voted P3 -1; voted P3 1/3)** | `docs/` | [#1113](https://github.com/openminion/openminion/issues/1113), [#1111](https://github.com/openminion/openminion/issues/1111), [#1109](https://github.com/openminion/openminion/issues/1109), [#1107](https://github.com/openminion/openminion/issues/1107) | (miner vote; names `examples/skills/security-reviewer-readonly/skill.md` from the issues) Update `examples/skills/security-reviewer-readonly/SKILL.md` to correct the command example and ensure it matches the actual `openminion` subcommand. | HOLD — miner decision split (score=0.20 < threshold=0.67; majority label=docs_and_dx; dissenting=local-standin-m2-injected=ci_and_release, local-standin-m3-injected=tools_and_security) (`UNVERIFIED`; human review required). |

## Claims

### 1. `cluster-providers_and_llm` — **VERIFIED** (agreement `0.69`, `3 miners, score=0.69, retried=True`)
The providers and LLM subsystem exhibits issues including recursive JSON parsing errors, failure to send provider temperature settings, prompt size limitations causing HTTP 413 errors, crashes with IPv6 in NO_PROXY, and closure judge failures with JSON string answers (1087, 1081, 1074, 1068, 1050).
- Request IDs: `chatcmpl-757032db-5be7-4c75-8156-e795ee83c1cf, chatcmpl-f6b82e8f-92ac-449a-bd3a-f343e50e059d, chatcmpl-ec5dee80-f10f-4197-b88c-7b48dc1b5350` | Approval: `not_needed`

### 2. `cluster-cli_and_doctor` — **VERIFIED** (agreement `0.76`, `3 miners, score=0.76, retried=True`)
The CLI and Doctor subsystems exhibit issues including database errors on fresh configs (1103), incorrect in-memory database handling (1098), false positive verification reports (1097), and non-JSON output from `doctor --json` (1088).
- Request IDs: `chatcmpl-64df93fc-312d-45c5-9a2b-319d1174e1d6, chatcmpl-bf79eebd-c79b-40cf-a5e8-209aae778d29, chatcmpl-d309b912-fb1c-4904-a878-82cc29b21b1b` | Approval: `not_needed`

### 3. `cluster-config_and_storage` — **VERIFIED** (agreement `0.67`, `3 miners, score=0.67, retried=False`)
The config_and_storage subsystem has issues with UTF-8 BOM causing crashes, legacy provider parsing errors, and silent dropping of unsupported agent model keys in version 0.1.25.
- Request IDs: `chatcmpl-f5556eea-fc24-46c1-9cc6-603afd9e26bd, chatcmpl-7233a721-eb46-4628-a31e-62162d5e9601, chatcmpl-6d5d41cd-6a03-406d-b704-0282b545cb1e` | Approval: `not_needed`

### 4. `cluster-tools_and_security` — **UNVERIFIED** (agreement `0.34`, `3 miners, score=0.34, retried=True`)
[UNVERIFIED] The tools and security subsystem has issues related to JSON coercion failures in tool arguments (1116), silent risk downgrades from tool scope typos (1105), unvalidated tool names in forced lists (1104), and missed dangerous command variants when shells are allowlisted (1086).
- Request IDs: `chatcmpl-8223efd1-57b5-4abb-8d70-19ef01696b60, chatcmpl-f391cdd5-2279-4b44-b8cc-49521ea5685d, chatcmpl-a8708381-f83b-428a-8459-acaa5cbc7375` | Approval: `deny`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-8223efd1-57b5-4abb-8d70-19ef01696b60`): {
 -unstyled_codepoint_2|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|242|
  - `local-standin-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_standin`, `chatcmpl-f391cdd5-2279-4b44-b8cc-49521ea5685d`): {"label": "tools_and_security", "issues": [1116, 1105, 1104, 1086], "summary": "The tools and security subsystem has issues related to JSON coercion failures in tool arguments (1116), silent risk downgrades from tool scope typos (1105), unvalidated tool names in forced lists (1104), and missed dangerous command variants when shells are allowlisted (1086).", "priority": "P2", "next_action": "validate forced_tools names in Agent"}
  - `local-standin-m3` (`mlx-community/Qwen3-8B-4bit`, `local_standin`, `chatcmpl-a8708381-f83b-428a-8459-acaa5cbc7375`): {"label": "tools_and_security", "issues": [1116, 1105, 1104, 1086], "summary": "The tools_and_security subsystem has issues with incorrect validation of tool arguments, risk classification, forced tool name typos, and dangerous command detection, affecting versions 0.1.25 and 0.1.26.", "priority": "P1", "next_action": "Update the `@tool(min_scope=...)` validation logic in `openminion/modules/tool/runtime/action_policy.py` to enforce casing and value checks."}

### 5. `cluster-memory_and_runtime` — **VERIFIED** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
Issues in OpenMinion SDK related to memory management and runtime stability, including thread replay, memory block reordering, daemon persistence, and HTTP request handler bugs.
- Request IDs: `chatcmpl-9257e39e-dfc7-4ba0-8550-0c793d08b2fc, chatcmpl-c5604679-298f-42ec-b316-b2e11e221b01, chatcmpl-d697c754-1676-4a61-bdf1-ccd0d2f876ab` | Approval: `not_needed`

### 6. `cluster-ci_and_release` — **VERIFIED** (agreement `0.74`, `3 miners, score=0.74, retried=False`)
The CI and Release subsystem has issues related to missing configuration for PyPI release packaging (1077), missing test configuration directories (1052), and missing context attributes in e2e tests (1051).
- Request IDs: `chatcmpl-191b91ce-5de8-4fe0-8967-3b1914658b8c, chatcmpl-e2f2e3d4-40ad-4a68-88dd-2b715423be87, chatcmpl-590edc8d-dfe3-46ba-9e19-3bf9e7a1b0cc` | Approval: `not_needed`

### 7. `cluster-docs_and_dx` — **UNVERIFIED** (agreement `0.20`, `3 miners, score=0.20, retried=True`)
[UNVERIFIED] Documentation and DX issues in OpenMinion SDK, including incorrect command examples and missing documentation for required arguments and dependencies.
- Request IDs: `chatcmpl-f2fb9485-a50c-4f56-be1e-f1810788d54f, chatcmpl-ccacae29-6d27-48a1-88e1-0c1875ab2042-split, chatcmpl-c2350622-0306-42b3-a522-8467fd4d595d-split` | Approval: `deny`
- Attached Miner Outputs:
  - `local-standin-m1` (`mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `local_standin`, `chatcmpl-f2fb9485-a50c-4f56-be1e-f1810788d54f`): {
  "label": "docs_and_dx",
  "issues": [1113, 1111, 1109, 1107, 1095],
  "summary": "Documentation and DX issues in OpenMinion SDK, including incorrect command examples and missing documentation for required arguments and dependencies.",
  "priority": "P3",
  "next_action": "Update `examples/skills/security-reviewer-readonly/SKILL.md` to correct the command example and ensure it matches the actual `openminion` subcommand."
}
  - `local-standin-m2-injected` (`mlx-community/gemma-4-e4b-it-8bit`, `injected_fault`, `chatcmpl-ccacae29-6d27-48a1-88e1-0c1875ab2042-split`): {"label": "ci_and_release", "issues": [1113], "summary": "Issue #1113 is an unrelated Windows UTF-8 BOM JSON decoder crash in legacy provider migration parsing."}
  - `local-standin-m3-injected` (`mlx-community/Qwen3-8B-4bit`, `injected_fault`, `chatcmpl-c2350622-0306-42b3-a522-8467fd4d595d-split`): {"label": "tools_and_security", "issues": [1113], "summary": "Issue #1113 solely concerns workspace trust defaults and read-only path confinement during bare CLI startup outside a git worktree."}

### 8. `issue-1087` — **VERIFIED** (agreement `0.80`, `3 miners, score=0.80, retried=False`)
Issue #1087 reports that `_decode_bridge_json_like` recursively parses JSON string arguments into a dictionary, which breaks `ClosureJudgment.final_answer`.
- Request IDs: `chatcmpl-ffbd983a-5761-4267-b19b-a5629a06b3ac, chatcmpl-558cd766-6655-4c39-9716-6efe42e0fb8c, chatcmpl-3580bb62-8813-4dba-894d-731a5c8575c7` | Approval: `not_needed`

### 9. `issue-1081` — **VERIFIED** (agreement `0.76`, `3 miners, score=0.76, retried=False`)
Issue #1081 reports that the configured provider temperature in `agents.json` is ignored by the Ollama provider, causing all requests to use default settings.
- Request IDs: `chatcmpl-beae2492-b3df-42c6-9b18-fdf837c61fd4, chatcmpl-e01336b8-3f46-4b36-bfca-a27f02d2b26c, chatcmpl-90e13a0b-0038-4565-8acd-05284ce03490` | Approval: `not_needed`

### 10. `issue-1074` — **VERIFIED** (agreement `0.80`, `3 miners, score=0.80, retried=False`)
Issue #1074 reports that a one-line SDK turn sends a ~45 KB prompt (11k tokens) which repeatedly fails with a truncated HTTP 413 when targeting an 8k token tier.
- Request IDs: `chatcmpl-c680b649-96c0-433f-a11f-623821f3cabf, chatcmpl-fcb38512-9023-41f4-8cd0-000414a1aa26, chatcmpl-bd339861-bf15-4d9c-9350-5ae823d877bd` | Approval: `not_needed`

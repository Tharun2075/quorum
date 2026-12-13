# Quorum Weekly Issue Digest: `openminion/openminion`

> **AI-generated issue digest; not professional, security, or legal advice. Verify critical claims against upstream source records.**

- **Session ID:** `quorum-f9e8feae7c`
- **Generated:** `2026-12-12T11:29:57.832647+00:00`
- **Counts:** `10` claims | `0` VERIFIED | `1` UNVERIFIED | `9` FALLBACK | `0` TIMEOUT
- **Miner Roster (3 distinct models):** `local-fallback-m1` -> `mlx-qwen2.5-vl-7b-instruct-8bit`, `local-fallback-m2` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-fallback-m2-injected` -> `mlx-community/gemma-4-e4b-it-8bit`, `local-fallback-m3` -> `mlx-community/Qwen3-8B-4bit`, `local-fallback-m3-injected` -> `mlx-community/Qwen3-8B-4bit`
- **FALLBACK NOTICE:** Cortensor router unreachable (Cortensor router HTTP 502 at https://router1-t0.cortensor.app/api/v1/delegate: {"type":"https://developers.cloudflare.com/support/troubleshooting/http-status-codes/cloudflare-5xx-errors/error-502/","title":"Error 502: B); local open models used across miner slots and every fallback line stamped `FALLBACK`.

## Subagent Cluster Synthesis (via OpenMinion `subagent` / `IssueClusterSummary`)

- **Cluster:** `providers_and_llm` (issues `[1089, 1087, 1081, 1075, 1074]`)
- **Headline:** Issues related to providers and LLM configurations and CLI functionalities
- **Key Theme:** Configuration and CLI Enhancements
- **Recommended Action:** Address the issues by implementing the offline openminion models view, fixing the JSON parsing bug, ensuring the provider temperature is sent, updating the configuration keys, and optimizing the prompt handling.

## Maintainer Triage Matrix (Actionable Next Steps & Decisions)

| Cluster | Priority | Affected SDK Component | Issue Links | Concrete Next Action | Triage Disposition |
|---|---|---|---|---|---|
| `providers_and_llm` | **P1-High** | `openminion/modules/llm/providers/` | [#1089](https://github.com/openminion/openminion/issues/1089), [#1087](https://github.com/openminion/openminion/issues/1087), [#1081](https://github.com/openminion/openminion/issues/1081), [#1075](https://github.com/openminion/openminion/issues/1075) | Address the issues by implementing the offline openminion models view, fixing the JSON parsing bug, ensuring the provider temperature is sent, updating the configuration keys, and optimizing the prompt handling. | HOLD — miner vote split (score=0.36 < threshold=0.67; dissenting=local-fallback-m2-injected, local-fallback-m3-injected) (`UNVERIFIED`; human review required). |
| `cli_and_doctor` | **P1-High** | `openminion/cli/ & services/health/probes.py` | [#1103](https://github.com/openminion/openminion/issues/1103), [#1098](https://github.com/openminion/openminion/issues/1098), [#1097](https://github.com/openminion/openminion/issues/1097), [#1088](https://github.com/openminion/openminion/issues/1088) | Address #1103 (openminion agent list exits 1 on a fresh config: OperationalError: no such table: daemon_registry); #1098 (cli: storage verify and migrate without --sqlite use a file named ":memory:" instead of the home) with targeted unit regression tests. | TRIAGED (FALLBACK, score=0.87) — Ready for targeted fix PR. |
| `config_and_storage` | **P1-High** | `openminion/base/config/ & storage/` | [#1055](https://github.com/openminion/openminion/issues/1055), [#1052](https://github.com/openminion/openminion/issues/1052) | Address #1055 ([Bug] UTF-8 BOM in JSON config files causes JSONDecodeError crash on Windows); #1052 (test-configs directory not in repo breaks 9 tests on a clean clone) with targeted unit regression tests. | TRIAGED (FALLBACK, score=0.88) — Ready for targeted fix PR. |
| `tools_and_security` | **P1-High** | `openminion/modules/tool/ & policy/` | [#1116](https://github.com/openminion/openminion/issues/1116), [#1113](https://github.com/openminion/openminion/issues/1113), [#1105](https://github.com/openminion/openminion/issues/1105), [#1104](https://github.com/openminion/openminion/issues/1104) | Address #1116 (bug(tool): Optional/Union container & aliased @tool arguments fail stringified-JSON coercion); #1113 (docs: the security-reviewer-readonly skill tells the operator to run "openminion artifactctl view", which is not an openminion subcommand) with targeted unit regression tests. | TRIAGED (FALLBACK, score=0.88) — Ready for targeted fix PR. |
| `memory_and_runtime` | **P2-Medium** | `openminion/modules/memory/ & runtime/` | [#1080](https://github.com/openminion/openminion/issues/1080) | Address #1080 (memory: a stored post_completion_critique can push a remembered fact out of the Agent Memory block) with targeted unit regression tests. | TRIAGED (FALLBACK, score=0.97) — Ready for targeted fix PR. |
| `docs_and_dx` | **P1-High** | `docs/ & packaging/scripts` | [#1111](https://github.com/openminion/openminion/issues/1111), [#1109](https://github.com/openminion/openminion/issues/1109), [#1107](https://github.com/openminion/openminion/issues/1107), [#1077](https://github.com/openminion/openminion/issues/1077) | Address #1111 (docs: the opsctl command-plan example in system-operations.md fails with "No such option: -a"); #1109 (docs: system-operations.md shows openminion debug module <name>, but the command requires --name) with targeted unit regression tests. | TRIAGED (FALLBACK, score=0.88) — Ready for targeted fix PR. |

## Claims

### 1. `cluster-providers_and_llm` — **FALLBACK** (agreement `0.89`, `3 miners, score=0.89, retried=False`)
[FALLBACK] The providers and LLM subsystem is affected by issues #1089, #1087, #1081, #1075, and #1074.
- Request IDs: `chatcmpl-751f28a2-2a51-41ed-9036-94b7a152bf6e, chatcmpl-18d22886-1085-4b80-81c3-24ecfea3c76f, chatcmpl-278f2c84-ec2d-40c0-91a7-59df5c835c4d` | Approval: `not_needed`
- Attached Miner Outputs:
  - `local-fallback-m1` (`mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-751f28a2-2a51-41ed-9036-94b7a152bf6e`): The 'providers_and_llm' issue cluster in the OpenMinion SDK includes #1089 for a CLI feature request, #1087 for a bug in LLM decoding, #1081 for a configuration issue with provider temperature, #1075 for a configuration key issue, and #1074 for a performance and reliability issue with prompt handling.
  - `local-fallback-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-18d22886-1085-4b80-81c3-24ecfea3c76f`): The providers and LLM subsystem is affected by issues #1089, #1087, #1081, #1075, and #1074.
  - `local-fallback-m3` (`mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-278f2c84-ec2d-40c0-91a7-59df5c835c4d`): The 'providers_and_llm' issue cluster affects the LLM subsystem with issues #1081, #1087, #1075, and #1074.

### 2. `cluster-cli_and_doctor` — **FALLBACK** (agreement `0.87`, `3 miners, score=0.87, retried=False`)
[FALLBACK] The 'cli_and_doctor' issue cluster affects the CLI and doctor subsystems with the following issues: #1082, #1097, #1098, #1088, and #1103.
- Request IDs: `chatcmpl-57c71ae6-ef08-445b-9159-ec1402aa4967, chatcmpl-9e1bd96d-218a-4dae-9b7e-00d9b51de88a, chatcmpl-3b310e9f-2bae-4921-9d1c-829b79ace721` | Approval: `not_needed`
- Attached Miner Outputs:
  - `local-fallback-m1` (`mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-57c71ae6-ef08-445b-9159-ec1402aa4967`): The 'cli_and_doctor' issue cluster in the OpenMinion SDK includes #1103, #1098, #1097, #1088, and #1082, affecting the CLI and Doctor subsystems with various operational and functional bugs.
  - `local-fallback-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-9e1bd96d-218a-4dae-9b7e-00d9b51de88a`): The `cli` subsystem has issues including agent list exiting with an `OperationalError` on fresh config (#1103), incorrect storage verification behavior (#1098, #1097), non-JSON output from `openminion doctor --json` when config is missing or `--check-turn` runs (#1088), and a request to add local documentation reading capabilities (#1082).
  - `local-fallback-m3` (`mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-3b310e9f-2bae-4921-9d1c-829b79ace721`): The 'cli_and_doctor' issue cluster affects the CLI and doctor subsystems with the following issues: #1082, #1097, #1098, #1088, and #1103.

### 3. `cluster-config_and_storage` — **FALLBACK** (agreement `0.88`, `3 miners, score=0.88, retried=False`)
[FALLBACK] The 'config_and_storage' issue cluster in the OpenMinion SDK includes #1055, a bug where UTF-8 BOM in JSON config files causes a JSONDecodeError crash on Windows, and #1052, where the absence of the 'test-configs' directory in the repository breaks 9 tests on a clean clone.
- Request IDs: `chatcmpl-79d4c254-09f5-47d3-a94a-9b376eabe4ee, chatcmpl-7b6f1b75-82ac-449c-8db9-516978d4da8c, chatcmpl-ca580d5a-1cd6-4dda-8843-6ab3402f6a7c` | Approval: `not_needed`
- Attached Miner Outputs:
  - `local-fallback-m1` (`mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-79d4c254-09f5-47d3-a94a-9b376eabe4ee`): The 'config_and_storage' issue cluster in the OpenMinion SDK includes #1055, a bug where UTF-8 BOM in JSON config files causes a JSONDecodeError crash on Windows, and #1052, where the absence of the 'test-configs' directory in the repository breaks 9 tests on a clean clone.
  - `local-fallback-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-7b6f1b75-82ac-449c-8db9-516978d4da8c`): The 'config_and_storage' subsystem is affected by Issue #1055 regarding a JSONDecodeError crash on Windows due to UTF-8 BOM in JSON config files, and Issue #1052 concerning the test-configs directory not being in the repository, which breaks 9 tests on a clean clone.
  - `local-fallback-m3` (`mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-ca580d5a-1cd6-4dda-8843-6ab3402f6a7c`): The 'config_and_storage' issue cluster affects the configuration subsystem with issues #1055 and #1052.

### 4. `cluster-tools_and_security` — **FALLBACK** (agreement `0.88`, `3 miners, score=0.88, retried=False`)
[FALLBACK] The 'tools_and_security' issue cluster affects the SDK's tool handling and documentation, with issues #1095, #1104, #1105, #1113, and #1116.
- Request IDs: `chatcmpl-001bb7bc-6239-4c73-b6e5-814c1e49419b, chatcmpl-a918859c-1ecc-4c54-b24c-3437668afe45, chatcmpl-9dbacdfd-98d3-4b77-87c4-b2333d38b6f6` | Approval: `not_needed`
- Attached Miner Outputs:
  - `local-fallback-m1` (`mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-001bb7bc-6239-4c73-b6e5-814c1e49419b`): The 'tools_and_security' issue cluster in the OpenMinion SDK includes #1116, #1113, #1105, #1104, and #1095, addressing various bugs, documentation errors, and security-related issues in the tools and security subsystems.
  - `local-fallback-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-a918859c-1ecc-4c54-b24c-3437668afe45`): The tools and security subsystem has issues related to JSON coercion failures in optional/union arguments (#1116), incorrect documentation for the security-reviewer-readonly skill (#1113), silent risk reclassification due to tool argument typos (#1105), silent dropping of typos in forced_tools (#1104), and undocumented executed-tool metadata on AgentRunResult (#1095).
  - `local-fallback-m3` (`mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-9dbacdfd-98d3-4b77-87c4-b2333d38b6f6`): The 'tools_and_security' issue cluster affects the SDK's tool handling and documentation, with issues #1095, #1104, #1105, #1113, and #1116.

### 5. `cluster-memory_and_runtime` — **FALLBACK** (agreement `0.97`, `3 miners, score=0.97, retried=False`)
[FALLBACK] The 'memory_and_runtime' issue cluster in the OpenMinion SDK affects the Agent Memory subsystem, specifically issue #1080, where a stored post_completion_critique can push a remembered fact out of the Agent Memory block.
- Request IDs: `chatcmpl-d9d2e169-6ef5-4ffe-bf5d-941da90464a5, chatcmpl-81aab026-92c5-4151-89d0-5a2b261b9fc4, chatcmpl-2610647c-96d8-4cbf-9ee2-f654550274cb` | Approval: `not_needed`
- Attached Miner Outputs:
  - `local-fallback-m1` (`mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-d9d2e169-6ef5-4ffe-bf5d-941da90464a5`): The 'memory_and_runtime' issue cluster in the OpenMinion SDK affects the Agent Memory subsystem, specifically issue #1080, where a stored post_completion_critique can push a remembered fact out of the Agent Memory block.
  - `local-fallback-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-81aab026-92c5-4151-89d0-5a2b261b9fc4`): The Agent Memory subsystem is affected by issue #1080, where a stored `post_completion_critique` can push a remembered fact out of the Agent Memory block.
  - `local-fallback-m3` (`mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-2610647c-96d8-4cbf-9ee2-f654550274cb`): The memory_and_runtime cluster affects the Agent Memory subsystem with issues #1080: memory: a stored post_completion_critique can push a remembered fact out of the Agent Memory block.

### 6. `cluster-docs_and_dx` — **FALLBACK** (agreement `0.88`, `3 miners, score=0.88, retried=False`)
[FALLBACK] The 'docs_and_dx' cluster affects documentation and development tooling with issues #1111, #1109, and #1107, while other related issues include #1077 and #1054.
- Request IDs: `chatcmpl-79b0d977-37e5-4339-b9f3-0443221baabd, chatcmpl-0b7a2939-c24e-4626-a294-d9d2adc904f2, chatcmpl-be291643-bfc6-48fa-aa6f-b31b1949dd87` | Approval: `not_needed`
- Attached Miner Outputs:
  - `local-fallback-m1` (`mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-79b0d977-37e5-4339-b9f3-0443221baabd`): The 'docs_and_dx' issue cluster in the OpenMinion SDK includes #1111, #1109, and #1107, focusing on documentation and development experience issues, and #1077 and #1054, addressing runtime packaging and daemon lifecycle issues.
  - `local-fallback-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-0b7a2939-c24e-4626-a294-d9d2adc904f2`): The 'docs_and_dx' cluster affects documentation and development tooling with issues #1111, #1109, and #1107, while other related issues include #1077 and #1054.
  - `local-fallback-m3` (`mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-be291643-bfc6-48fa-aa6f-b31b1949dd87`): The 'docs_and_dx' issue cluster affects the documentation and command-line interface subsystem with issues #1111, #1109, #1107, and #1054.

### 7. `issue-1089` — **UNVERIFIED** (agreement `0.36`, `3 miners, score=0.36, retried=True`)
[UNVERIFIED] Issue #1089 in OpenMinion reports the addition of a read-only `openminion models` view to list, show, and compare configured agent and provider facts, enabling operators to quickly assess available resources without routing, enforcement, or context budgeting.
- Request IDs: `chatcmpl-86d6fe72-a1b6-4a15-9620-745ba39bdfbf, chatcmpl-9c970d27-727d-4bc5-98ed-d568f3e0096f-split, chatcmpl-f23ffe5b-c398-424e-920d-87195f127020-split` | Approval: `deny`
- Attached Miner Outputs:
  - `local-fallback-m1` (`mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-86d6fe72-a1b6-4a15-9620-745ba39bdfbf`): Issue #1089 in OpenMinion reports the addition of a read-only `openminion models` view to list, show, and compare configured agent and provider facts, enabling operators to quickly assess available resources without routing, enforcement, or context budgeting.
  - `local-fallback-m2-injected` (`mlx-community/gemma-4-e4b-it-8bit`, `injected_fault`, `chatcmpl-9c970d27-727d-4bc5-98ed-d568f3e0096f-split`): Issue #1089 is an unrelated Windows UTF-8 BOM JSON decoder crash in legacy provider migration parsing.
  - `local-fallback-m3-injected` (`mlx-community/Qwen3-8B-4bit`, `injected_fault`, `chatcmpl-f23ffe5b-c398-424e-920d-87195f127020-split`): Issue #1089 solely concerns workspace trust defaults and read-only path confinement during bare CLI startup outside a git worktree.

### 8. `issue-1087` — **FALLBACK** (agreement `0.95`, `3 miners, score=0.95, retried=False`)
[FALLBACK] OpenMinion issue #1087 reports that `_decode_bridge_json_like` recursively parses JSON string arguments into a dictionary, which breaks `ClosureJudgment.final_answer`.
- Request IDs: `chatcmpl-cc476196-f510-4a13-ad1e-94aa05af7df0, chatcmpl-053f7a7e-7311-4805-bcf3-58a3b093645c, chatcmpl-44fcee8f-9d81-4b7b-9274-a492c7fc69ff` | Approval: `not_needed`
- Attached Miner Outputs:
  - `local-fallback-m1` (`mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-cc476196-f510-4a13-ad1e-94aa05af7df0`): Issue #1087 in OpenMinion reports a bug where `_decode_bridge_json_like` recursively parses JSON string arguments into a dictionary, which breaks the `ClosureJudgment.final_answer` operation, affecting the model's ability to process certain JSON inputs correctly.
  - `local-fallback-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-053f7a7e-7311-4805-bcf3-58a3b093645c`): OpenMinion issue #1087 reports that `_decode_bridge_json_like` recursively parses JSON string arguments into a dictionary, which breaks `ClosureJudgment.final_answer`.
  - `local-fallback-m3` (`mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-44fcee8f-9d81-4b7b-9274-a492c7fc69ff`): OpenMinion issue #1087 reports that the `_decode_bridge_json_like` function recursively parses JSON string arguments into a dictionary, causing the `ClosureJudgment.final_answer` to fail, with the immediate operational impact being incorrect or broken final answers in the specified environment.

### 9. `issue-1081` — **FALLBACK** (agreement `0.88`, `3 miners, score=0.88, retried=False`)
[FALLBACK] OpenMinion issue #1081 reports that the configured `providers.<name>.temperature` in `agents.json` is ignored by the Ollama provider, resulting in every request being sent with `"options": {}` and the model running at its default temperature.
- Request IDs: `chatcmpl-d927a2bf-5bf5-4931-b802-ec89ff89a6df, chatcmpl-639efb5e-7fd2-4f99-998b-eb495bb1eb5c, chatcmpl-cdfebed6-8485-4f4a-bb7e-8124e7d045ba` | Approval: `not_needed`
- Attached Miner Outputs:
  - `local-fallback-m1` (`mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-d927a2bf-5bf5-4931-b802-ec89ff89a6df`): Issue #1081 reports that the configured provider temperature is never sent to the Ollama provider due to the `generation_defaults` missing from the runtime config, leading to the model running at its default temperature.
  - `local-fallback-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-639efb5e-7fd2-4f99-998b-eb495bb1eb5c`): OpenMinion issue #1081 reports that the configured `providers.<name>.temperature` in `agents.json` is ignored by the Ollama provider, resulting in every request being sent with `"options": {}` and the model running at its default temperature.
  - `local-fallback-m3` (`mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-cdfebed6-8485-4f4a-bb7e-8124e7d045ba`): OpenMinion issue #1081 reports that the `providers.<name>.temperature` configuration in `agents.json` is not applied when using the Ollama provider, resulting in the model defaulting to its own temperature setting instead of the configured one.

### 10. `issue-1075` — **FALLBACK** (agreement `0.89`, `3 miners, score=0.89, retried=False`)
[FALLBACK] Issue #1075 reports that a model written as `agents.<id>.model` is silently dropped by the agent parser, while the supported per-agent key is `provider_config_overrides.model`, leading to potential configuration issues.
- Request IDs: `chatcmpl-9f94702b-cec7-438b-8523-8a737cb204d7, chatcmpl-edd0a680-8a5e-46bf-8556-8898fb75bb8a, chatcmpl-f236e225-3c8d-4e07-b787-3dfa55bab0ff` | Approval: `not_needed`
- Attached Miner Outputs:
  - `local-fallback-m1` (`mlx-qwen2.5-vl-7b-instruct-8bit`, `local_fallback`, `chatcmpl-9f94702b-cec7-438b-8523-8a737cb204d7`): Issue #1075 reports that a model written as `agents.<id>.model` is silently dropped by the agent parser, while the supported per-agent key is `provider_config_overrides.model`, leading to potential configuration issues.
  - `local-fallback-m2` (`mlx-community/gemma-4-e4b-it-8bit`, `local_fallback`, `chatcmpl-edd0a680-8a5e-46bf-8556-8898fb75bb8a`): OpenMinion issue #1075 reports that the unsupported `agents.<id>.model` key is silently dropped because `AgentProfileConfig` lacks a `model` field and the agent parser does not read this key, with the supported per-agent key being `provider_config_overrides.model`.
  - `local-fallback-m3` (`mlx-community/Qwen3-8B-4bit`, `local_fallback`, `chatcmpl-f236e225-3c8d-4e07-b787-3dfa55bab0ff`): OpenMinion issue #1075 reports that the unsupported `agents.<id>.model` key is silently dropped during configuration parsing, leading to potential loss of model configuration for agents without proper error notification.

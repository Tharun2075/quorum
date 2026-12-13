# Two back-to-back local runs (2026-12-13)

Local run on our own machine with three different local open models (`--backend local`), not the live Cortensor router.
Issues come from the live read-only GitHub API (`source: github_api` in each session's plan).
Each miner slot is its own server and model: `mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `mlx-community/gemma-4-e4b-it-8bit`, `mlx-community/Qwen3-8B-4bit`.
Before each run the harness checked three distinct served models, a real load time on each, and that no call had identical outputs in all three slots.

Run 1 (`quorum-92b71d1e8f`) starts with no memory bundle and answers the per-claim gate with `deny`:
`gated_verified_digest.md` gets the 4 VERIFIED claims, and the 6 split claims go to `held_claims.md` (`claims.held_for_review`), never shown as VERIFIED. It saves a bundle (`memory.saved`).
Run 2 (`quorum-529a0a49fb`) loads it (`memory.loaded`, prior session `quorum-92b71d1e8f`) and answers with `allow_once`.
Its 10 rows are all written; its 4 split claims (`cluster-cli_and_doctor`, `cluster-docs_and_dx`, `issue-1141`, `issue-1103`) are stamped
`OVERRIDDEN: operator allow_once, not consensus-verified`, never `VERIFIED`.
Its digest.md lists the claims whose status changed since run 1 ("Changed since last run").
In both runs the claim-summary step failed on a provider error and the gate ran directly (`claim_summary.direct_gate_after_summary_failure`).
Run 1 keeps its sdk_events.json, digest.md and the two gate files; run 2 keeps the full output.
The only edit after the runs: the absolute output path was rewritten to the repo-relative path. Model text is untouched.

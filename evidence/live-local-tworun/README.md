# Two back-to-back local runs (2026-12-13)

Local run on our own machine with three different local open models (`--backend local`), not the live Cortensor router.
Each miner slot is its own server and model: `mlx-community/Qwen2.5-VL-7B-Instruct-8bit`, `mlx-community/gemma-4-e4b-it-8bit`, `mlx-community/Qwen3-8B-4bit`.
Before each run the harness checked three distinct served models, a real load time on each, and that no call had identical outputs in all three slots.

Run 1 (`quorum-ca67332d86`) starts with no memory bundle, answers the gated write with `deny` (`file_written: false`) and saves a bundle (`memory.saved`).
Run 2 (`quorum-baca20143c`) loads it (`memory.loaded`, prior session `quorum-ca67332d86`), records `diagnostics.probe`,
and answers with `allow_once`. Its three split claims (`cluster-cli_and_doctor`, `cluster-tools_and_security`, `cluster-docs_and_dx`) are stamped `OVERRIDDEN`, never `VERIFIED` or `TRIAGED`,
and the gated write of unverified claims is still refused (`gated_write_permitted: false`).
Its digest.md lists the clusters whose status changed since run 1 ("Changed since last run": UNVERIFIED -> OVERRIDDEN).
Run 1 keeps only its sdk_events.json and digest.md; run 2 keeps the full output.
The only edit after the runs: the absolute output path in `markdown_path` fields was rewritten to the repo-relative path. Model text is untouched.

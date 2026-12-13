# Two back-to-back local runs (2026-12-13)

Local run on our own machine with local open-model stand-ins, not the live Cortensor router.
Run 1 starts with no memory bundle and saves one (`memory.saved`).
Run 2 loads it (`memory.loaded`, prior session `quorum-ced4495f35`), records `diagnostics.probe`,
and its digest.md lists the clusters whose status changed since run 1 ("Changed since last run").
Run 1 keeps only its sdk_events.json and digest.md; run 2 keeps the full output.

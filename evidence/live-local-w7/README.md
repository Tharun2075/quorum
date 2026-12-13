# Local 3-model run, grounded next actions (quorum-8b935c55f9)

Real run on 2026-12-13 (12:46Z-12:53Z) with the same three local models as `evidence/live-local/`:

- m1 `mlx-community/Qwen2.5-VL-7B-Instruct-8bit`
- m2 `mlx-community/gemma-4-e4b-it-8bit`
- m3 `mlx-community/Qwen3-8B-4bit` (also the agent model)

One mlx_lm 0.32 server on one port served all three, keeping one model in memory at a time and swapping on request.

Command:

```
quorum digest --repo openminion/openminion --miners 3 --min-claims 10 --inject-split-call 7 \
  --approval-mode deny --offline-issues --timeout-s 300 --out-dir <out>
```

Exit code 0. Every file here is the run's own output. The only change is that the output folder path in `digest.json` and `workbench.html` was rewritten to this repo-relative folder.

`evidence/` top level holds a copy of this run as the headline.

# Quorum live demo

Try Quorum on your own input and watch a new consensus result happen.

- **Live demo:** https://quorum.thatched.ai/ — runs on our Mac. Three local MLX miners vote on every run.
- **Replay (always up):** https://tharun2075.github.io/quorum/ — a static page that replays recorded runs. A banner tells you whether the live runner is up.

## What you type

- **Issue tab:** type an openminion issue number (for example 1166). The text is fetched from GitHub and cached for 1 h, with a snapshot as fallback. You can also pick one of the examples.
- **Text tab:** paste your own bug report, 20–2000 characters.

## What you see

1. Queue position and a running timer. Each miner card fills in as its vote lands (label, priority, summary, next action).
2. The agreement score against the 0.67 threshold, shown on a bar.
3. The stamp:
   - **VERIFIED** when the votes agree;
   - **UNVERIFIED** when they split after one retry (the reason is shown);
   - **TIMEOUT**.
4. The agreed decision, the priority with its vote count (for example "P2 (2/3) disputed"), and the next action.
5. An optional 4th opinion from the Cortensor Portal. It is shown when it answers but never counted and never waited for.

A run usually takes 6–15 s.

## Limits (to keep it fair and safe)

- One run at a time per visitor. At most 3 runs and 12 requests per visitor per 10 minutes. The visitor is keyed on `CF-Connecting-IP`, stored hashed. The queue holds 6 runs.
- Text is limited to 2000 characters and the request body to 8 KB. Control characters are removed. Prompt-injection phrases, script tags and shell commands are refused with 422.
- The miners bind 127.0.0.1 only and have no tools and no secrets. Every response is scrubbed for key-shaped strings. The Portal key stays in server memory only.
- Pasted text has no issue number. The miners are told to give an empty issue list, and the cluster comes from the same keyword classifier used for real issues.

## Run it yourself

```bash
bash livedemo/miners.sh &                 # 3 MLX miners on 127.0.0.1:8481-8483
uv run python livedemo/server.py          # wrapper on 127.0.0.1:8480, open http://127.0.0.1:8480/
uv run --with pytest pytest livedemo/test_server.py -q
```

The Portal vote is optional. To turn it on, set `CORTENSOR_PORTAL_API_KEY` in the environment, never in a file.

## How we host it

- `livedemo/deploy.sh` copies the runtime to `~/.workflow/sites/quorum-livedemo`, because launchd may not read ~/Desktop.
- Three launchd agents run it from there:
  - `ai.thatched.quorum-livedemo-miners`
  - `ai.thatched.quorum-livedemo`
  - `ai.thatched.quorum-livedemo-tunnel`
- A named Cloudflare tunnel (`quorum-livedemo`) maps quorum.thatched.ai to 127.0.0.1:8480.
- An uptime check runs every 5 minutes and alerts after 2 misses.

Off switches:
- `~/.workflow/state/QUORUM-LIVEDEMO-OFF` pauses new runs. The page says so, and the replay stays up.
- `~/.workflow/state/QUORUM-LIVEDEMO-PORTAL-OFF` drops the 4th opinion.

Known pitfalls and how we avoid them: see `PITFALLS.md`.

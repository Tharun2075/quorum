"""Summarise a Portal digest run into evidence/portal_run.txt.

Reads the per-slot attempt log written by `quorum digest --backend portal`
(portal_calls.jsonl) and digest.json. Never reads or prints the API key.

Usage: python scripts/portal_run_summary.py --dir evidence --command "..." \
         --start <UTC> --end <UTC> [--out evidence/portal_run.txt]
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="evidence")
    ap.add_argument("--command", required=True)
    ap.add_argument("--start", required=True)
    ap.add_argument("--end", required=True)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    d = Path(a.dir)
    rows = [json.loads(x) for x in (d / "portal_calls.jsonl").read_text().splitlines() if x.strip()]
    tok = Counter()
    outcomes = Counter()
    lines = [
        "Quorum digest on Cortensor Portal (https://api.cortensor.app/v1)",
        f"command: {a.command}",
        f"start_utc: {a.start}",
        f"end_utc:   {a.end}",
        "",
        "call slot model     outcome   http latency_ms request_id",
    ]
    for r in rows:
        u = r.get("usage") or {}
        for k in ("prompt_tokens", "completion_tokens", "total_tokens"):
            tok[k] += int(u.get(k) or 0)
        outcomes[r.get("outcome", "?")] += 1
        lines.append(
            f"{r.get('call_index', ''):>4} {r.get('slot', ''):>4} {r.get('model', ''):<9} "
            f"{r.get('outcome', ''):<9} {r.get('http') or '-':>4} {r.get('latency_ms', ''):>10} "
            f"{r.get('request_id') or '-'}"
        )
    lines += ["", f"attempts: {len(rows)}  outcomes: {dict(outcomes)}",
              f"portal_tokens: prompt={tok['prompt_tokens']} completion={tok['completion_tokens']} total={tok['total_tokens']}"]
    dg = d / "digest.json"
    if dg.exists():
        data = json.loads(dg.read_text())
        claims = data.get("claims", data if isinstance(data, list) else [])
        st = Counter(str(c.get("status", "?")) for c in claims if isinstance(c, dict))
        src = Counter(
            m.get("source", "?")
            for c in claims if isinstance(c, dict)
            for m in c.get("attached_miner_outputs") or []
            if isinstance(m, dict)
        )
        lines += [f"claim_status: {dict(st)}", f"vote_sources: {dict(src)}"]
    text = "\n".join(lines) + "\n"
    Path(a.out or d / "portal_run.txt").write_text(text)
    print(text)


if __name__ == "__main__":
    main()

"""Zero-install, single-file HTML workbench for Quorum evidence & replay."""

from __future__ import annotations

import html
import json
from pathlib import Path

from quorum.models import ConsensusResult, IssueDigestReport

# Colours come only from the repo's BRAND.lock (one source of truth, no copied hex values).
_BRAND_LOCK = Path(__file__).resolve().parents[2] / "BRAND.lock"


def _brand_tokens() -> tuple[dict[str, str], dict[str, str]]:
    lock = json.loads(_BRAND_LOCK.read_text(encoding="utf-8"))
    return dict(lock["light"]), dict(lock["dark"])


def _css_vars(tokens: dict[str, str]) -> str:
    return "\n".join(f"    --{name}: {value};" for name, value in tokens.items())


def render_workbench_html(
    *,
    report: IssueDigestReport,
    records: list[ConsensusResult],
) -> str:
    """Render a self-contained single-file HTML workbench with tally rings and replay."""
    payload = {
        "report": report.model_dump(mode="json"),
        "records": [r.model_dump(mode="json") for r in records],
    }
    safe_json = json.dumps(payload, ensure_ascii=True).replace("</", "<\\/")
    standin_banner = ""
    portal_route = any(m.source == "cortensor_portal" for r in records for m in r.miners)
    if report.used_standin and portal_route:
        reason = html.escape(report.standin_reason or "Portal slot unavailable")
        standin_banner = (
            '<div class="standin-banner" role="alert">'
            f"<strong>CORTENSOR PORTAL ROUTE:</strong> miners ran on Portal models; some slots used local stand-in models ({reason}). "
            "A claim with any stand-in vote is stamped <code>FALLBACK</code> and is never shown as VERIFIED."
            "</div>"
        )
    elif report.used_standin:
        reason = html.escape(report.standin_reason or "Cortensor router unreachable")
        standin_banner = (
            '<div class="standin-banner" role="alert">'
            f"<strong>LOCAL STAND-IN MODE ACTIVE:</strong> Hosted Cortensor routes unavailable ({reason}; "
            "Portal optional per Hackathon #5 rules). Miners 1–3 ran on 3 distinct local open models and every claim below with a stand-in vote is explicitly stamped <code>FALLBACK</code>."
            "</div>"
        )

    miner_models: dict[str, str] = {}
    for rec in records:
        for mv in rec.miners:
            base_mid = mv.miner_id.removesuffix("-injected")
            miner_models.setdefault(base_mid, mv.model)
    roster_pills = "".join(
        f'<span class="roster-pill"><span class="mono">{html.escape(mid)}</span>'
        f'<span>{html.escape(mod)}</span></span>'
        for mid, mod in sorted(miner_models.items())
    ) or '<span class="mono">No miner votes recorded.</span>'

    light, dark = _brand_tokens()
    light_css, dark_css = _css_vars(light), _css_vars(dark)
    return f"""<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Quorum — {html.escape(report.repo)} Consensus Workbench</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Space+Grotesk:wght@600;700&display=swap" rel="stylesheet" />
<style>
  :root, [data-theme="light"] {{
{light_css}
  }}
  [data-theme="dark"] {{
{dark_css}
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: var(--bg);
    color: var(--ink);
    font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    line-height: 1.5;
    font-size: 14px;
  }}
  .container {{ max-width: 1180px; margin: 0 auto; padding: 24px 20px 56px; }}
  .topbar {{
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 16px;
    padding-bottom: 16px;
    border-bottom: 1px solid var(--line);
    margin-bottom: 18px;
  }}
  .brand {{ display: flex; align-items: center; gap: 12px; }}
  h1 {{
    margin: 0;
    font-family: "Space Grotesk", "Inter", sans-serif;
    font-size: 1.45rem;
    letter-spacing: -0.02em;
  }}
  .subtitle {{ margin: 2px 0 0; color: var(--muted); font-size: 0.88rem; }}
  .controls {{ display: flex; align-items: center; gap: 10px; }}
  button {{
    cursor: pointer;
    font-family: inherit;
    font-size: 0.82rem;
    font-weight: 600;
    padding: 7px 12px;
    border-radius: 6px;
    border: 1px solid var(--line);
    background: var(--surface);
    color: var(--ink);
  }}
  button:hover {{ border-color: var(--accent); }}
  button.primary {{
    background: var(--accent);
    color: var(--surface);
    border-color: var(--accent);
  }}
  .standin-banner {{
    background: var(--error);
    color: var(--bg);
    padding: 12px 16px;
    border-radius: 6px;
    margin-bottom: 16px;
    font-size: 0.88rem;
  }}
  .standin-banner code {{
    background: color-mix(in srgb, var(--bg) 18%, transparent);
    padding: 1px 5px;
    border-radius: 4px;
    font-family: "JetBrains Mono", monospace;
  }}
  .metrics {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
    gap: 12px;
    margin-bottom: 20px;
  }}
  .metric {{
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 8px;
    padding: 12px 14px;
  }}
  .metric-label {{
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--muted);
  }}
  .metric-val {{
    font-family: "Space Grotesk", "Inter", sans-serif;
    font-size: 1.35rem;
    font-weight: 700;
    margin-top: 2px;
  }}
  .layout {{
    display: grid;
    grid-template-columns: 1.35fr 1fr;
    gap: 18px;
    align-items: start;
  }}
  @media (max-width: 900px) {{
    .layout {{ grid-template-columns: 1fr; }}
  }}
  .panel {{
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 8px;
    overflow: hidden;
  }}
  .panel-head {{
    padding: 12px 16px;
    border-bottom: 1px solid var(--line);
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: var(--tint);
  }}
  .panel-head h2 {{
    margin: 0;
    font-family: "Space Grotesk", "Inter", sans-serif;
    font-size: 0.96rem;
  }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.83rem; }}
  th, td {{
    text-align: left;
    padding: 10px 12px;
    border-bottom: 1px solid var(--line);
    vertical-align: top;
  }}
  th {{
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: var(--muted);
  }}
  tr.claim-row {{ cursor: pointer; }}
  tr.claim-row:hover {{ background: var(--tint); }}
  tr.claim-row.active {{ background: var(--tint); }}
  .mono {{
    font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, monospace;
    font-size: 0.78rem;
  }}
  .badge {{
    display: inline-block;
    padding: 2px 7px;
    border-radius: 4px;
    font-size: 0.71rem;
    font-weight: 700;
    font-family: "JetBrains Mono", monospace;
    border: 1px solid currentColor;
  }}
  .badge-VERIFIED {{ color: var(--success); }}
  .badge-UNVERIFIED {{ color: var(--highlight); }}
  .badge-OVERRIDDEN {{ color: var(--highlight); }}
  .badge-FALLBACK {{ color: var(--status-fallback); }}
  .badge-TIMEOUT {{ color: var(--error); }}
  .inspector {{ padding: 16px; }}
  .inspector-block {{ margin-bottom: 14px; }}
  .inspector-label {{
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--muted);
    margin-bottom: 4px;
  }}
  pre.prompt-box {{
    margin: 0;
    padding: 10px 12px;
    background: var(--bg);
    border: 1px solid var(--line);
    border-radius: 6px;
    white-space: pre-wrap;
    font-family: "JetBrains Mono", monospace;
    font-size: 0.78rem;
  }}
  .vote-item {{
    border-top: 1px solid var(--line);
    padding: 10px 0;
  }}
  .vote-item:first-child {{ border-top: none; }}
  .vote-meta {{
    display: flex;
    justify-content: space-between;
    gap: 8px;
    font-family: "JetBrains Mono", monospace;
    font-size: 0.75rem;
    color: var(--muted);
    margin-bottom: 4px;
  }}
  .tally-wrap {{ display: inline-flex; align-items: center; gap: 6px; }}
  .roster-bar {{
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 8px;
    padding: 10px 14px;
    margin-bottom: 18px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
  }}
  .roster-label {{
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--muted);
    margin-right: 4px;
  }}
  .roster-pill {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 3px 9px;
    border-radius: 5px;
    border: 1px solid var(--line);
    background: var(--tint);
    font-size: 0.76rem;
    color: var(--ink);
  }}
  .footer {{
    margin-top: 24px;
    padding-top: 14px;
    border-top: 1px solid var(--line);
    font-size: 0.78rem;
    color: var(--muted);
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    gap: 10px;
  }}
</style>
</head>
<body>
<div class="container">
  <header class="topbar">
    <div class="brand">
      <!-- Quorum mark: three overlapping circles sharing one filled centre (accent + highlight only) -->
      <svg width="36" height="36" viewBox="0 0 36 36" aria-label="Quorum mark">
        <circle cx="15" cy="14" r="9" fill="none" stroke="var(--accent)" stroke-width="2.2" />
        <circle cx="21" cy="14" r="9" fill="none" stroke="var(--accent)" stroke-width="2.2" />
        <circle cx="18" cy="20" r="9" fill="none" stroke="var(--accent)" stroke-width="2.2" />
        <circle cx="18" cy="16" r="3.4" fill="var(--highlight)" />
      </svg>
      <div>
        <h1>Quorum — {html.escape(report.repo)} Issue Digest</h1>
        <p class="subtitle">
          Consensus-gated OpenMinion 0.1.26 agent · Session <span class="mono">{html.escape(report.session_id)}</span>
        </p>
      </div>
    </div>
    <div class="controls">
      <button type="button" id="themeBtn">Toggle Dark/Light</button>
    </div>
  </header>

  {standin_banner}

  <section class="roster-bar" aria-label="Miner Roster and Models">
    <span class="roster-label">Miner Roster ({len(set(miner_models.values()))} Distinct Models)</span>
    {roster_pills}
  </section>

  <section class="metrics" aria-label="Run summary">
    <div class="metric">
      <div class="metric-label">Claims Processed</div>
      <div class="metric-val">{report.total_claims}</div>
    </div>
    <div class="metric">
      <div class="metric-label">Verified</div>
      <div class="metric-val" style="color: var(--success);">{report.verified_count}</div>
    </div>
    <div class="metric">
      <div class="metric-label">Unverified (Split)</div>
      <div class="metric-val" style="color: var(--highlight);">{report.unverified_count}</div>
    </div>
    <div class="metric">
      <div class="metric-label">Fallback</div>
      <div class="metric-val" style="color: var(--status-fallback);">{report.fallback_count}</div>
    </div>
    <div class="metric">
      <div class="metric-label">Timeout</div>
      <div class="metric-val" style="color: var(--error);">{report.timeout_count}</div>
    </div>
  </section>

  <main class="layout">
    <section class="panel">
      <div class="panel-head">
        <h2>Digest Claims &amp; Miner Tally Rings</h2>
        <span class="mono">click any row to inspect or replay</span>
      </div>
      <table>
        <thead>
          <tr>
            <th>#</th>
            <th>Tally</th>
            <th>Claim &amp; Statement</th>
            <th>Status</th>
            <th>Score</th>
          </tr>
        </thead>
        <tbody id="claimsBody"></tbody>
      </table>
    </section>

    <aside class="panel">
      <div class="panel-head">
        <h2 id="inspectorTitle">Call Inspector</h2>
        <button type="button" class="primary" id="replayBtn">Replay Call</button>
      </div>
      <div class="inspector" id="inspectorBody"></div>
    </aside>
  </main>

  <footer class="footer">
    <span>{html.escape(report.notice)}</span>
    <span>Built on OpenMinion 0.1.26 (Apache-2.0) &amp; Cortensor /delegate + /validate (plain-text attribution; no endorsement implied).</span>
  </footer>
</div>

<script id="quorum-data" type="application/json">{safe_json}</script>
<script>
(() => {{
  const data = JSON.parse(document.getElementById("quorum-data").textContent);
  const records = data.records || [];
  let selectedIdx = records.length ? 0 : -1;

  function renderTallyRing(rec, filledCount) {{
    const total = Math.max(rec.miners.length, 3);
    const isSplit = rec.status === "UNVERIFIED" || rec.status === "OVERRIDDEN" || rec.status === "TIMEOUT";
    const r = 10;
    const c = 2 * Math.PI * r;
    const segLen = c / total;
    const gap = 3;
    let arcs = "";
    for (let i = 0; i < total; i++) {{
      const offset = -(i * segLen);
      const isFilled = !isSplit && i < filledCount;
      const stroke = isSplit
        ? "var(--highlight)"
        : (rec.status === "FALLBACK" ? "var(--status-fallback)" : "var(--accent)");
      const dash = isFilled ? `${{Math.max(1, segLen - gap)}} ${{c}}` : `0 ${{c}}`;
      arcs += `<circle cx="14" cy="14" r="${{r}}" fill="none" stroke="${{stroke}}" stroke-width="3.2" stroke-dasharray="${{dash}}" stroke-dashoffset="${{offset}}" transform="rotate(-90 14 14)" />`;
    }}
    return `<svg width="28" height="28" viewBox="0 0 28 28" aria-label="Tally ring">
      <circle cx="14" cy="14" r="${{r}}" fill="none" stroke="var(--line)" stroke-width="2.5" />
      ${{arcs}}
    </svg>`;
  }}

  function renderTable() {{
    const tbody = document.getElementById("claimsBody");
    tbody.innerHTML = "";
    records.forEach((rec, idx) => {{
      const tr = document.createElement("tr");
      tr.className = "claim-row" + (idx === selectedIdx ? " active" : "");
      const summary = rec.agreed_text || rec.disagreement_reason || "";
      tr.innerHTML = `
        <td class="mono">${{rec.call_index}}</td>
        <td><div class="tally-wrap">${{renderTallyRing(rec, rec.miners.length)}}</div></td>
        <td>
          <div class="mono" style="color: var(--muted);">${{rec.claim_id}} · ${{rec.cluster_name}}</div>
          <div>${{escapeHtml(summary.slice(0, 140))}}</div>
        </td>
        <td><span class="badge badge-${{rec.status}}">${{rec.status}}</span></td>
        <td class="mono">${{rec.agreement_score.toFixed(2)}}</td>
      `;
      tr.addEventListener("click", () => {{
        selectedIdx = idx;
        renderTable();
        renderInspector(rec, rec.miners.length);
      }});
      tbody.appendChild(tr);
    }});
  }}

  function renderInspector(rec, visibleVotes) {{
    const title = document.getElementById("inspectorTitle");
    const body = document.getElementById("inspectorBody");
    if (!rec) {{
      title.textContent = "Call Inspector";
      body.innerHTML = "<p>No calls recorded.</p>";
      return;
    }}
    title.textContent = `Call #${{rec.call_index}} · ${{rec.claim_id}}`;
    const rids = (rec.request_ids || []).map(x => `<code>${{escapeHtml(x)}}</code>`).join(", ") || "none";
    const shownVotes = rec.miners.slice(0, visibleVotes);
    const votesHtml = shownVotes.map(m => `
      <div class="vote-item">
        <div class="vote-meta">
          <span>${{escapeHtml(m.miner_id)}} · <strong>${{escapeHtml(m.model)}}</strong> (${{escapeHtml(m.source)}})</span>
          <span>${{escapeHtml(m.request_id)}} · ${{m.latency_ms}} ms</span>
        </div>
        <div>${{escapeHtml(m.output)}}</div>
      </div>
    `).join("") || "<p class='mono'>No miner outputs.</p>";

    body.innerHTML = `
      <div class="inspector-block">
        <div class="inspector-label">Tally &amp; Gate Decision</div>
        <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
          ${{renderTallyRing(rec, visibleVotes)}}
          <span class="badge badge-${{rec.status}}">${{rec.status}}</span>
          <span class="mono">score=${{rec.agreement_score.toFixed(2)}} (threshold=${{rec.threshold.toFixed(2)}})</span>
          <span class="mono">retried=${{rec.retried}} · approval=${{rec.approval_decision}}</span>
        </div>
      </div>
      <div class="inspector-block">
        <div class="inspector-label">Prompt</div>
        <pre class="prompt-box">${{escapeHtml(rec.prompt)}}</pre>
      </div>
      <div class="inspector-block">
        <div class="inspector-label">Request IDs</div>
        <div class="mono">${{rids}}</div>
      </div>
      <div class="inspector-block">
        <div class="inspector-label">Miner Votes (${{shownVotes.length}} / ${{rec.miners.length}})</div>
        ${{votesHtml}}
      </div>
    `;
  }}

  function escapeHtml(str) {{
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }}

  document.getElementById("replayBtn").addEventListener("click", () => {{
    if (selectedIdx < 0 || !records[selectedIdx]) return;
    const rec = records[selectedIdx];
    let step = 0;
    const total = Math.max(1, rec.miners.length);
    renderInspector(rec, 0);
    const timer = setInterval(() => {{
      step += 1;
      renderInspector(rec, Math.min(step, rec.miners.length));
      if (step >= total) clearInterval(timer);
    }}, 350);
  }});

  document.getElementById("themeBtn").addEventListener("click", () => {{
    const root = document.documentElement;
    root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
  }});

  const params = new URLSearchParams(window.location.search);
  if (params.get("theme") === "dark") {{
    document.documentElement.dataset.theme = "dark";
  }}
  const callParam = parseInt(params.get("call") || "", 10);
  if (!Number.isNaN(callParam)) {{
    const found = records.findIndex(r => r.call_index === callParam);
    if (found >= 0) selectedIdx = found;
  }}

  renderTable();
  if (selectedIdx >= 0) renderInspector(records[selectedIdx], records[selectedIdx].miners.length);
}})();
</script>
</body>
</html>
"""

// Quorum live demo page. Builds the DOM with textContent only (no innerHTML), talks to /api/* on this host.
"use strict";
const $ = (id) => document.getElementById(id);
let mode = "issue", poll = null, t0 = 0, tick = null;

function el(tag, cls, text) {
  const n = document.createElement(tag);
  if (cls) n.className = cls;
  if (text !== undefined && text !== null) n.textContent = String(text);
  return n;
}

function setMode(m) {
  mode = m;
  $("tab-issue").classList.toggle("on", m === "issue");
  $("tab-text").classList.toggle("on", m === "text");
  $("tab-issue").setAttribute("aria-selected", String(m === "issue"));
  $("tab-text").setAttribute("aria-selected", String(m === "text"));
  $("pane-issue").hidden = m !== "issue";
  $("pane-text").hidden = m !== "text";
}

async function loadExamples() {
  try {
    const r = await fetch("/api/examples");
    const data = await r.json();
    const box = $("examples");
    for (const it of data.issues || []) {
      const b = el("button", "chip", "#" + it.number);
      b.type = "button";
      b.title = it.title || "";
      b.addEventListener("click", () => { setMode("issue"); $("issue").value = String(it.number); });
      box.appendChild(b);
    }
  } catch (e) { /* examples are a nicety */ }
}

function voteCard(v, optional) {
  const card = el("div", "vote" + (v.error && !v.label ? " err" : "") + (optional ? " opt" : ""));
  const head = el("div", "vote-head");
  const who = optional ? (v.model || "Cortensor Portal") : "miner " + v.slot + ": " + (v.model || "");
  head.appendChild(el("span", "vote-model", who));
  const meta = el("span", "");
  if (optional) meta.appendChild(el("span", "tag opt", "optional 4th opinion, not counted"));
  else meta.appendChild(el("span", "tag", v.round));
  if (v.seconds) meta.appendChild(el("span", "muted", "  " + v.seconds + " s"));
  head.appendChild(meta);
  card.appendChild(head);
  if (v.label) {
    card.appendChild(el("span", "vote-label", v.label + (v.priority ? "  ·  " + v.priority : "")));
    if (v.summary) card.appendChild(el("p", "vote-sum", v.summary));
  } else if (v.error) {
    card.appendChild(el("p", "vote-sum muted", "No usable vote: " + v.error));
  } else if (optional && v.state === "pending") {
    card.appendChild(el("p", "vote-sum muted", "Asked the Cortensor Portal; waiting (never holds the result back)."));
  } else if (optional && v.state === "no answer") {
    card.appendChild(el("p", "vote-sum muted", "The Portal did not answer this time."));
  } else {
    card.appendChild(el("p", "vote-sum muted", "The answer had no parseable decision."));
  }
  if (v.raw) {
    const d = el("details", "raw");
    d.appendChild(el("summary", "", "raw answer"));
    d.appendChild(el("pre", "", v.raw));
    card.appendChild(d);
  }
  return card;
}

function render(job) {
  $("job-title").textContent = job.title ? "Run: " + job.title : "Run";
  let stage = job.stage || "";
  if (job.state === "queued") stage = job.position > 1 ? "Waiting in the queue: position " + job.position + "." : "Starting next.";
  if (job.state === "error") stage = "The run failed: " + (job.error || "unknown error");
  $("stage").textContent = stage;
  const votes = $("votes");
  votes.replaceChildren();
  for (const v of job.votes || []) votes.appendChild(voteCard(v, false));
  if (job.portal && job.portal.state && job.state !== "queued") votes.appendChild(voteCard(job.portal, true));
  if (job.result) showResult(job.result);
}

function showResult(r) {
  $("result").hidden = false;
  const stamp = $("stamp");
  stamp.textContent = r.status;
  stamp.className = "stamp " + r.status;
  $("score").textContent = Number(r.agreement_score).toFixed(2);
  $("threshold").textContent = Number(r.threshold).toFixed(2);
  $("fill").style.width = Math.round(Number(r.agreement_score) * 100) + "%";
  $("tick").style.left = Math.round(Number(r.threshold) * 100) + "%";
  $("retried").textContent = r.retried ? "The first vote split, so Quorum asked all three again once." : "Settled on the first vote.";
  $("agreed").textContent = r.agreed_text || "none (no 2 of 3 agreed)";
  let pr = r.priority || "none";
  if (r.priority_votes) pr += " (" + r.priority_votes + ")";
  if (r.priority_disputed) pr += ", disputed";
  $("priority").textContent = pr;
  $("next").textContent = r.next_action || "-";
  const why = r.status !== "VERIFIED" && r.disagreement_reason;
  $("why-t").hidden = !why;
  $("why").hidden = !why;
  $("why").textContent = why || "";
}

function stopTimers() {
  if (poll) clearTimeout(poll);
  if (tick) clearInterval(tick);
  poll = tick = null;
  $("run").disabled = false;
}

async function follow(id) {
  try {
    const r = await fetch("/api/job/" + encodeURIComponent(id));
    const job = await r.json();
    if (!r.ok) { $("msg").textContent = job.error || "Lost the run."; return stopTimers(); }
    render(job);
    if (job.state === "done" || job.state === "error") {
      $("timer").textContent = job.elapsed.toFixed(1) + " s";
      return stopTimers();
    }
  } catch (e) { /* keep polling through a blip */ }
  poll = setTimeout(() => follow(id), 1500);
}

async function run() {
  $("msg").textContent = "";
  let body;
  if (mode === "issue") {
    const n = $("issue").value.trim().replace(/^#/, "");
    if (!/^\d{1,5}$/.test(n)) { $("msg").textContent = "Type an issue number, for example 1171."; return; }
    body = { mode: "issue", issue: Number(n) };
  } else {
    const t = $("text").value.trim();
    if (t.length < 20) { $("msg").textContent = "Write at least 20 characters."; return; }
    body = { mode: "text", text: t };
  }
  $("run").disabled = true;
  try {
    const r = await fetch("/api/run", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    const data = await r.json();
    if (!r.ok) { $("msg").textContent = data.error || "Refused."; $("run").disabled = false; return; }
    $("result").hidden = true;
    $("progress").hidden = false;
    $("votes").replaceChildren();
    $("stage").textContent = "Queued.";
    t0 = Date.now();
    tick = setInterval(() => { $("timer").textContent = ((Date.now() - t0) / 1000).toFixed(1) + " s"; }, 200);
    follow(data.job_id);
  } catch (e) {
    $("msg").textContent = "The live runner did not answer. The recorded run is on the replay page.";
    $("run").disabled = false;
  }
}

$("tab-issue").addEventListener("click", () => setMode("issue"));
$("tab-text").addEventListener("click", () => setMode("text"));
$("text").addEventListener("input", () => { $("count").textContent = String($("text").value.length); });
$("issue").addEventListener("keydown", (e) => { if (e.key === "Enter") run(); });
$("run").addEventListener("click", run);
loadExamples();

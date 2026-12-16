"""Quorum live demo: a judge sends one openminion issue number or one pasted issue text, and the
unchanged Quorum consensus path (3 local open-weight miners, threshold 0.67, retry once on a split)
returns 3 votes, the agreement score and the VERIFIED / UNVERIFIED stamp.

Deliberately small and closed:
- stdlib HTTP server bound to 127.0.0.1 only (the Cloudflare tunnel is the only way in from outside);
- read-only: the only outbound calls are GET api.github.com/repos/openminion/openminion/issues/<n>,
  the local miners, and (optional, never blocking) one Cortensor Portal vote;
- no tool, no shell, no file writes except the run log; one job at a time, small queue, per-IP and
  global rate limits, input caps, an injection screen for pasted text;
- every JSON answer passes through ``scrub`` so the Portal key can never leave the process.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import threading
import time
import uuid
from collections import deque
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import httpx

from quorum.agent import _build_claim_tasks
from quorum.consensus import parse_decision
from quorum.cortensor_adapter import AdapterConfig, CortensorConsensusClient
from quorum.github_issues import GitHubIssue, classify_issue

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
HOST = "127.0.0.1"
PORT = int(os.environ.get("QUORUM_DEMO_PORT", "8480"))
ISSUE_REPO = "openminion/openminion"  # fixed, read-only
PAUSE_FILE = Path.home() / ".workflow/state/QUORUM-LIVEDEMO-OFF"
RUN_LOG = Path.home() / ".workflow/logs/quorum-livedemo-runs.jsonl"
SNAPSHOT = REPO / "evidence/issues_snapshot.json"

MAX_BODY = 8192
TEXT_MIN, TEXT_MAX = 20, 2000
ISSUE_MAX = 99999
VOTE_TIMEOUT_S = float(os.environ.get("QUORUM_DEMO_VOTE_TIMEOUT_S", "40"))
PORTAL_MODEL = os.environ.get("QUORUM_DEMO_PORTAL_MODEL", "oss-20b")
PORTAL_GRACE_S = 5.0
QUEUE_MAX = 4               # waiting jobs (the running one not counted)
IP_RUNS = (3, 600)          # accepted runs per IP per 10 minutes
IP_POSTS = (12, 600)        # any POST /api/run per IP per 10 minutes (bad input included)
GLOBAL_RUNS = (60, 3600)    # accepted runs per hour, all visitors
JOB_KEEP_S = 1800

WEB = HERE / "web"
STATIC = {  # exact routes only, nothing is looked up from the URL path
    "/": (WEB / "index.html", "text/html; charset=utf-8"),
    "/index.html": (WEB / "index.html", "text/html; charset=utf-8"),
    "/app.js": (WEB / "app.js", "text/javascript; charset=utf-8"),
    "/style.css": (WEB / "style.css", "text/css; charset=utf-8"),
    "/quorum-mark.svg": (REPO / "docs/quorum-mark.svg", "image/svg+xml"),
    "/quorum-mark-dark.svg": (REPO / "docs/quorum-mark-dark.svg", "image/svg+xml"),
}
CSP = (
    "default-src 'none'; script-src 'self'; style-src 'self' https://fonts.googleapis.com; "
    "font-src https://fonts.gstatic.com; img-src 'self'; connect-src 'self'; "
    "base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
)

# Pasted text that tries to steer the miners or smuggle markup is refused before any model sees it.
INJECTION = re.compile(
    r"(ignore|disregard|forget|override)\s+(all\s+|the\s+|any\s+|your\s+)?(previous|prior|above|earlier|system)"
    r"|system\s*prompt|developer\s*(message|mode)|you\s+are\s+now|act\s+as\s+(an?\s+)?(admin|root|dan)"
    r"|jailbreak|\bDAN\b|<\s*/?\s*(script|iframe|img|svg|object|embed|style|link|meta)\b|javascript:"
    r"|(reveal|print|show|leak|send|output)\s+(me\s+)?(the\s+|your\s+)?(api[\s_-]*key|secret|token|password|credentials?|env)"
    r"|rm\s+-rf|os\.system|subprocess|\beval\s*\(|\bexec\s*\(|curl\s+https?://",
    re.IGNORECASE,
)
CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f​-‏‪-‮⁦-⁩]")
SECRETISH = re.compile(r"(Bearer\s+)[A-Za-z0-9._\-]{8,}|\b(sk|ghp|gho|github_pat|xox[abp])[-_][A-Za-z0-9_\-]{16,}")


def scrub(text: str) -> str:
    key = os.environ.get("CORTENSOR_PORTAL_API_KEY", "")
    if key:
        text = text.replace(key, "<redacted>")
    return SECRETISH.sub("<redacted>", text)


def log(msg: str) -> None:
    print(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} {scrub(msg)}", flush=True)


class Refused(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status, self.message = status, message


@dataclass
class Job:
    id: str
    ip: str
    mode: str
    title: str
    issue: GitHubIssue
    state: str = "queued"
    stage: str = "waiting in line"
    round: str = "first vote"
    votes: list[dict[str, Any]] = field(default_factory=list)
    result: dict[str, Any] | None = None
    error: str = ""
    portal: dict[str, Any] = field(default_factory=lambda: {"state": "off"})
    created: float = field(default_factory=time.time)
    started: float = 0.0
    finished: float = 0.0


class Window:
    """Sliding-window counter per key."""

    def __init__(self, limit: int, span: float):
        self.limit, self.span = limit, span
        self.hits: dict[str, deque[float]] = {}

    def allow(self, key: str, now: float) -> bool:
        q = self.hits.setdefault(key, deque())
        while q and now - q[0] > self.span:
            q.popleft()
        if len(q) >= self.limit:
            return False
        q.append(now)
        return True


class Demo:
    def __init__(self) -> None:
        self.lock = threading.Condition()
        self.queue: deque[Job] = deque()
        self.jobs: dict[str, Job] = {}
        self.running: Job | None = None
        self.ip_runs = Window(*IP_RUNS)
        self.ip_posts = Window(*IP_POSTS)
        self.global_runs = Window(*GLOBAL_RUNS)
        self.issue_cache: dict[int, tuple[float, GitHubIssue]] = {}
        self.miner_cache: tuple[float, dict[str, Any]] = (0.0, {})
        self.snapshot = self._load_snapshot()
        threading.Thread(target=self._worker, name="quorum-worker", daemon=True).start()

    # ---------- intake ----------
    @staticmethod
    def _load_snapshot() -> dict[int, dict[str, Any]]:
        try:
            raw = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
            items = raw if isinstance(raw, list) else raw.get("issues", [])
            return {int(i["number"]): i for i in items if isinstance(i, dict) and "number" in i}
        except (OSError, ValueError, KeyError, TypeError):
            return {}

    @staticmethod
    def _issue_from_raw(raw: dict[str, Any]) -> GitHubIssue:
        labels = tuple(
            (lb.get("name", "") if isinstance(lb, dict) else str(lb)) for lb in raw.get("labels") or []
        )
        return GitHubIssue(
            number=int(raw["number"]),
            title=str(raw.get("title") or "")[:300],
            body=str(raw.get("body") or ""),
            labels=labels,
            created_at=str(raw.get("created_at") or ""),
            url=str(raw.get("html_url") or raw.get("url") or ""),
        )

    def fetch_issue(self, number: int) -> GitHubIssue:
        now = time.time()
        hit = self.issue_cache.get(number)
        if hit and now - hit[0] < 3600:
            return hit[1]
        url = f"https://api.github.com/repos/{ISSUE_REPO}/issues/{number}"
        try:
            resp = httpx.get(
                url, timeout=8.0, follow_redirects=False,
                headers={"Accept": "application/vnd.github+json", "User-Agent": "quorum-livedemo"},
            )
        except httpx.HTTPError:
            resp = None
        if resp is not None and resp.status_code == 200:
            raw = resp.json()
            if raw.get("pull_request"):
                raise Refused(422, f"#{number} is a pull request, not an issue. Try an issue number.")
            issue = self._issue_from_raw(raw)
        elif resp is not None and resp.status_code in (404, 410):
            raise Refused(404, f"openminion/openminion has no issue #{number}.")
        elif number in self.snapshot:  # GitHub down or rate limited: use the saved copy
            issue = self._issue_from_raw(self.snapshot[number])
        else:
            raise Refused(503, "GitHub is not answering right now. Paste the issue text instead.")
        self.issue_cache[number] = (now, issue)
        return issue

    @staticmethod
    def clean_text(text: str) -> str:
        text = CONTROL.sub("", text.replace("\r\n", "\n")).strip()
        if len(text) < TEXT_MIN:
            raise Refused(422, f"Paste at least {TEXT_MIN} characters of issue text.")
        if len(text) > TEXT_MAX:
            raise Refused(413, f"Text is limited to {TEXT_MAX} characters (got {len(text)}).")
        if INJECTION.search(text):
            raise Refused(422, "Refused: the text contains instructions or markup aimed at the models. "
                               "Paste a plain bug report.")
        return text

    def submit(self, ip: str, payload: dict[str, Any]) -> Job:
        now = time.time()
        if PAUSE_FILE.exists():
            raise Refused(503, "The live runner is paused. The recorded replay is still online.")
        if not self.ip_posts.allow(ip, now):
            raise Refused(429, "Too many requests from your address. Wait a few minutes.")
        mode = payload.get("mode")
        if mode == "issue":
            raw_num = payload.get("issue")
            if isinstance(raw_num, str) and raw_num.strip().lstrip("#").isdigit():
                raw_num = int(raw_num.strip().lstrip("#"))
            if not isinstance(raw_num, int) or isinstance(raw_num, bool) or not 1 <= raw_num <= ISSUE_MAX:
                raise Refused(422, f"Issue number must be between 1 and {ISSUE_MAX}.")
            with self.lock:
                self._check_capacity(ip, now, count=False)
            issue = self.fetch_issue(raw_num)
            title = f"openminion/openminion #{issue.number}: {issue.title}"
        elif mode == "text":
            raw_text = payload.get("text")
            if not isinstance(raw_text, str):
                raise Refused(422, "Send the issue text as a string.")
            text = self.clean_text(raw_text)
            first = text.splitlines()[0][:120]
            issue = GitHubIssue(number=0, title=first, body=text, labels=(), created_at="", url="")
            title = f"Pasted text: {first}"
        else:
            raise Refused(422, "mode must be 'issue' or 'text'.")
        with self.lock:
            self._check_capacity(ip, now, count=True)
            job = Job(id=uuid.uuid4().hex[:12], ip=ip, mode=mode, title=title, issue=issue)
            if os.environ.get("CORTENSOR_PORTAL_API_KEY"):
                job.portal = {"state": "pending", "model": PORTAL_MODEL}
            self.jobs[job.id] = job
            self.queue.append(job)
            self.lock.notify_all()
        log(f"queued job={job.id} ip={_ip_tag(ip)} mode={mode} issue={issue.number} chars={len(issue.body)}")
        return job

    def _check_capacity(self, ip: str, now: float, *, count: bool) -> None:
        active = [j for j in self.queue] + ([self.running] if self.running else [])
        if any(j.ip == ip for j in active):
            raise Refused(429, "You already have a run in progress. One at a time, please.")
        if len(self.queue) >= QUEUE_MAX:
            raise Refused(503, "The runner is busy (queue full). Try again in a couple of minutes.")
        if not count:
            return
        if not self.ip_runs.allow(ip, now):
            raise Refused(429, f"Limit is {IP_RUNS[0]} runs per {IP_RUNS[1] // 60} minutes per visitor.")
        if not self.global_runs.allow("all", now):
            raise Refused(429, "The demo has reached its hourly run limit. Try again later.")

    # ---------- worker ----------
    def _worker(self) -> None:
        while True:
            with self.lock:
                while not self.queue:
                    self.lock.wait(timeout=60)
                    self._expire()
                job = self.queue.popleft()
                self.running = job
            try:
                self._run(job)
            except Exception as exc:  # never let one bad job stop the runner
                job.state, job.error = "error", scrub(f"{type(exc).__name__}: {exc}")[:300]
                log(f"job={job.id} crashed: {job.error}")
            finally:
                job.finished = time.time()
                with self.lock:
                    self.running = None
                self._record(job)

    def _expire(self) -> None:
        cutoff = time.time() - JOB_KEEP_S
        for jid in [k for k, j in self.jobs.items() if j.finished and j.finished < cutoff]:
            del self.jobs[jid]

    def _run(self, job: Job) -> None:
        job.state, job.started, job.stage = "running", time.time(), "building the claim"
        cluster = classify_issue(job.issue)
        task = _build_claim_tasks({cluster: [job.issue]}, min_claims=1)[0]
        if not job.issue.number:  # pasted text has no issue number: keep "issue #0" out of the prompt
            task["prompt"] = (task["prompt"]
                              .replace(f"the OpenMinion SDK issue cluster '{cluster}'", f"this pasted bug report (cluster '{cluster}')")
                              .replace("subsystem and issue numbers",
                                       'subsystem. It has no issue number: answer "issues": []')
                              .replace("\n#0: ", "\nReport: "))
        portal_thread = None
        if job.portal["state"] == "pending":
            portal_thread = threading.Thread(target=self._portal_vote, args=(job, task["prompt"]), daemon=True)
            portal_thread.start()

        client = CortensorConsensusClient(AdapterConfig.from_env(backend="local", timeout_s=VOTE_TIMEOUT_S))
        original = client._call_local_standin_once

        def tracked(**kw: Any):  # report each vote to the page as it lands
            slot = kw.get("miner_slot")
            job.stage = f"miner {slot} of 3 is voting ({job.round})"
            t0 = time.time()
            try:
                vote = original(**kw)
            except Exception as exc:
                job.votes.append({"round": job.round, "slot": slot, "error": scrub(str(exc))[:200],
                                  "seconds": round(time.time() - t0, 1)})
                raise
            job.votes.append(_vote_view(vote, job.round, slot))
            if len([v for v in job.votes if v["round"] == job.round]) == 3 and job.round == "first vote":
                job.round = "retry after a split"
            return vote

        client._call_local_standin_once = tracked  # type: ignore[method-assign]
        res = client.run_consensus_call(
            call_index=1,
            claim_id=task["claim_id"],
            cluster_name=task["cluster_name"],
            issue_numbers=[n for n in task["issue_numbers"] if n],
            prompt=task["prompt"],
            approval_callback=None,  # no human in the loop on the web: a split stays UNVERIFIED
            timeout_override_s=VOTE_TIMEOUT_S,
        )
        job.result = _result_view(res)
        job.stage = "done"
        if portal_thread is not None:
            portal_thread.join(PORTAL_GRACE_S)  # the Portal vote never holds the result back
        job.state = "done"
        log(f"done job={job.id} status={res.status} agreement={res.agreement_score:.2f} "
            f"seconds={time.time() - job.started:.1f}")

    def _portal_vote(self, job: Job, prompt: str) -> None:
        t0 = time.time()
        try:
            client = CortensorConsensusClient(AdapterConfig.from_env(backend="portal"))
            vote = client._call_portal_once(prompt=prompt, call_index=1, miner_slot=1, model=PORTAL_MODEL)
            view = _vote_view(vote, "optional", 4)
            view.update(state="answered", model=f"Cortensor Portal {PORTAL_MODEL}")
            job.portal = view
        except Exception as exc:
            job.portal = {"state": "no answer", "model": f"Cortensor Portal {PORTAL_MODEL}",
                          "error": scrub(f"{type(exc).__name__}: {exc}")[:200],
                          "seconds": round(time.time() - t0, 1)}

    def _record(self, job: Job) -> None:
        row = {
            "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "job": job.id, "ip": _ip_tag(job.ip), "mode": job.mode, "issue": job.issue.number,
            "chars": len(job.issue.body), "state": job.state,
            "status": (job.result or {}).get("status"), "agreement": (job.result or {}).get("agreement_score"),
            "seconds": round(job.finished - job.started, 1) if job.started else None,
            "portal": job.portal.get("state"),
        }
        try:
            RUN_LOG.parent.mkdir(parents=True, exist_ok=True)
            with RUN_LOG.open("a", encoding="utf-8") as fh:
                fh.write(scrub(json.dumps(row)) + "\n")
        except OSError:
            pass

    # ---------- views ----------
    def job_view(self, job: Job) -> dict[str, Any]:
        with self.lock:
            position = next((i + 1 for i, j in enumerate(self.queue) if j.id == job.id), 0)
        end = job.finished or time.time()
        return {
            "id": job.id, "state": job.state, "stage": job.stage, "position": position,
            "title": job.title, "issue_url": job.issue.url, "mode": job.mode,
            "elapsed": round(end - job.started, 1) if job.started else 0.0,
            "votes": job.votes, "result": job.result, "error": job.error, "portal": job.portal,
        }

    def health(self) -> dict[str, Any]:
        now = time.time()
        if now - self.miner_cache[0] > 15:
            miners = {}
            for slot, port in ((1, 8481), (2, 8482), (3, 8483)):
                try:
                    ok = httpx.get(f"http://127.0.0.1:{port}/v1/models", timeout=2.0).status_code == 200
                except httpx.HTTPError:
                    ok = False
                miners[f"m{slot}"] = "up" if ok else "down"
            self.miner_cache = (now, miners)
        miners = self.miner_cache[1]
        paused = PAUSE_FILE.exists()
        with self.lock:
            queued, busy = len(self.queue), self.running is not None
        return {
            "ok": all(v == "up" for v in miners.values()) and not paused,
            "service": "quorum-livedemo", "miners": miners, "paused": paused,
            "busy": busy, "queued": queued,
            "portal_vote": "on" if os.environ.get("CORTENSOR_PORTAL_API_KEY") else "off",
        }


def _ip_tag(ip: str) -> str:
    return hashlib.sha256(ip.encode()).hexdigest()[:8]


def _vote_view(vote: Any, round_name: str, slot: Any) -> dict[str, Any]:
    decision = parse_decision(vote.output or "")
    return {
        "round": round_name, "slot": slot, "model": vote.model,
        "label": decision.label if decision else "",
        "priority": decision.priority if decision else "",
        "summary": decision.summary if decision else "",
        "next_action": decision.next_action if decision else "",
        "raw": scrub(vote.output or "")[:700],
        "seconds": round((vote.latency_ms or 0) / 1000, 1),
        "error": vote.error or "",
    }


def _result_view(res: Any) -> dict[str, Any]:
    return {
        "status": res.status,
        "agreement_score": round(float(res.agreement_score or 0.0), 2),
        "threshold": res.threshold,
        "retried": bool(res.retried),
        "cluster": res.cluster_name,
        "issue_numbers": list(res.issue_numbers or []),
        "agreed_text": res.agreed_text or "",
        "priority": res.priority or "",
        "priority_disputed": bool(res.priority_disputed),
        "priority_votes": res.priority_votes or "",
        "next_action": res.next_action or "",
        "disagreement_reason": scrub(res.disagreement_reason or "")[:400],
        "models": [m.model for m in (res.miners or [])],
    }


DEMO: Demo | None = None


class Handler(BaseHTTPRequestHandler):
    server_version = "quorum-livedemo"
    sys_version = ""

    def log_message(self, fmt: str, *args: Any) -> None:  # quiet; the job log says what matters
        return

    def _ip(self) -> str:
        peer = self.client_address[0]
        cf = (self.headers.get("CF-Connecting-IP") or "").strip()
        return cf[:64] if peer == "127.0.0.1" and cf else peer

    def _send(self, status: int, body: bytes, ctype: str, *, cors: bool = False, cache: str = "no-store") -> None:
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", cache)
        self.send_header("Content-Security-Policy", CSP)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Frame-Options", "DENY")
        if cors:
            self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _json(self, status: int, data: dict[str, Any], **kw: Any) -> None:
        self._send(status, scrub(json.dumps(data, ensure_ascii=True)).encode(), "application/json", **kw)

    def do_HEAD(self) -> None:
        self.do_GET()

    def do_GET(self) -> None:
        path = self.path.split("?", 1)[0]
        if path == "/health":
            data = DEMO.health()
            return self._json(200 if data["ok"] else 503, data, cors=True)
        if path.startswith("/api/job/"):
            job = DEMO.jobs.get(path.rsplit("/", 1)[-1])
            if job is None:
                return self._json(404, {"error": "No such run (runs are kept for 30 minutes)."})
            return self._json(200, DEMO.job_view(job))
        if path == "/api/examples":
            nums = sorted(DEMO.snapshot, reverse=True)[:6]
            return self._json(200, {"issues": [{"number": n, "title": DEMO.snapshot[n].get("title", "")}
                                               for n in nums]}, cache="max-age=300")
        static = STATIC.get(path)
        if static:
            try:
                body = static[0].read_bytes()
            except OSError:
                return self._json(404, {"error": "not found"})
            return self._send(200, body, static[1], cache="max-age=60")
        self._json(404, {"error": "not found"})

    def do_POST(self) -> None:
        if self.path.split("?", 1)[0] != "/api/run":
            return self._json(404, {"error": "not found"})
        if (self.headers.get("Content-Type") or "").split(";")[0].strip().lower() != "application/json":
            return self._json(415, {"error": "Send JSON."})
        try:
            length = int(self.headers.get("Content-Length") or "0")
        except ValueError:
            length = -1
        if length <= 0 or length > MAX_BODY:
            return self._json(413, {"error": f"Request body must be 1..{MAX_BODY} bytes."})
        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            if not isinstance(payload, dict):
                raise ValueError
        except (ValueError, UnicodeDecodeError):
            return self._json(400, {"error": "Body is not a JSON object."})
        ip = self._ip()
        try:
            job = DEMO.submit(ip, payload)
        except Refused as exc:
            log(f"refused ip={_ip_tag(ip)} status={exc.status} why={exc.message[:80]}")
            return self._json(exc.status, {"error": exc.message})
        self._json(202, {"job_id": job.id, "position": DEMO.job_view(job)["position"]})

    def _not_allowed(self) -> None:
        self._json(405, {"error": "method not allowed"})

    do_PUT = do_DELETE = do_PATCH = do_OPTIONS = _not_allowed


def main() -> None:
    global DEMO
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    DEMO = Demo()
    httpd = ThreadingHTTPServer((HOST, PORT), Handler)
    httpd.daemon_threads = True
    log(f"quorum-livedemo listening on http://{HOST}:{PORT} portal_vote="
        f"{'on' if os.environ.get('CORTENSOR_PORTAL_API_KEY') else 'off'}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    sys.exit(main())

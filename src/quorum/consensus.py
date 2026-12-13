"""Deterministic, embedding-free consensus scoring for miner outputs."""

from __future__ import annotations

import json
import unicodedata
import re
from collections import Counter
from dataclasses import dataclass

from quorum.models import MinerVote

# Labels a miner may pick for the structured decision (same order as the issue clusters).
DECISION_LABELS: tuple[str, ...] = (
    "providers_and_llm",
    "cli_and_doctor",
    "config_and_storage",
    "tools_and_security",
    "memory_and_runtime",
    "ci_and_release",
    "docs_and_dx",
)

DECISION_INSTRUCTION = (
    "Reply with ONLY one JSON object, no prose and no code fence: "
    '{"label": "<one of: ' + ", ".join(DECISION_LABELS) + '>", '
    '"issues": [<every issue number you cite, as integers>], '
    '"summary": "<your one factual sentence answering the request, citing the issue numbers>", '
    '"priority": "<P1|P2|P3: P1 = crash, data loss or security hole; P2 = wrong behaviour with a workaround; '
    'P3 = docs, polish or feature request>", '
    '"next_action": "<one imperative maintainer step for these issues (a verb plus the file, function, config key '
    'or command to change, taken from the issue text); not a restatement of the summary>"}'
)

PRIORITIES = ("P1", "P2", "P3")
# The claim is the label plus the cited issue set; that is what VERIFIED settles. Priority is a separate
# field with its own vote: a priority-only dissent does not hold the claim, it marks it "priority disputed"
# and the k/n vote is shown beside it (see AgreementEvaluation.priority_disputed).
NEXT_ACTION_WEIGHT = 0.15

_STOPWORDS = frozenset({
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has",
    "in", "is", "it", "its", "of", "on", "or", "that", "the", "to", "was",
    "were", "will", "with", "this", "these", "those", "into", "when", "where",
})


def normalize_text(text: str) -> str:
    """Normalize text for deterministic comparison."""
    lowered = text.lower().strip()
    cleaned = re.sub(r"[^a-z0-9#\s]+", " ", lowered)
    return re.sub(r"\s+", " ", cleaned).strip()


def content_tokens(text: str) -> set[str]:
    """Extract informative tokens without an embedding model."""
    norm = normalize_text(text)
    tokens = {tok for tok in norm.split() if tok and tok not in _STOPWORDS}
    return tokens or set(norm.split())


def _issue_tags(text: str) -> set[str]:
    return set(re.findall(r"#\d+", text))


def pairwise_similarity(a: str, b: str) -> float:
    """Compute exact-match-first, then containment-aware Dice/Overlap + issue-ID agreement in [0, 1]."""
    na = normalize_text(a)
    nb = normalize_text(b)
    if not na and not nb:
        return 1.0
    if not na or not nb:
        return 0.0
    if na == nb:
        return 1.0

    ta = content_tokens(na)
    tb = content_tokens(nb)
    if not ta or not tb:
        return 0.0

    # Blend Dice with Szymkiewicz-Simpson overlap so concise multi-model paraphrases
    # agree cleanly when sharing core concepts, while diverging topics/issues score low.
    inter = len(ta & tb)
    dice = (2.0 * inter) / (len(ta) + len(tb))
    overlap = inter / min(len(ta), len(tb))
    text_sim = 0.55 * dice + 0.45 * overlap

    ia = _issue_tags(na)
    ib = _issue_tags(nb)
    if ia or ib:
        if not (ia and ib):
            return round(text_sim * 0.5, 4)
        issue_jaccard = len(ia & ib) / len(ia | ib)
        return round(0.75 * text_sim + 0.25 * issue_jaccard, 4)
    return round(text_sim, 4)


def issue_id_mismatch(votes: list[MinerVote], indices: list[int]) -> str | None:
    """Return a reason when miners that cite issue IDs do not cite the same set.

    Text similarity alone lets a miner drop an issue (e.g. omit #1089 from a
    five-issue cluster) and still score above threshold, so a claim built from
    the medoid would silently assert IDs that one miner never confirmed.
    Votes that cite no issue IDs at all are left to the text-similarity rule.
    """
    tagged = {i: _issue_tags(normalize_text(votes[i].output)) for i in indices}
    tagged = {i: tags for i, tags in tagged.items() if tags}
    if len(tagged) < 2:
        return None
    union: set[str] = set().union(*tagged.values())
    gaps: list[str] = []
    for i, tags in tagged.items():
        missing = union - tags
        if missing:
            ids = ", ".join(sorted(missing, key=lambda t: (len(t), t)))
            gaps.append(f"{votes[i].miner_id} omitted {ids}")
    if not gaps:
        return None
    return "issue-ID set mismatch: " + "; ".join(gaps)


@dataclass(frozen=True)
class Decision:
    """The structured answer a miner commits to: subsystem label + issue set + priority + next action."""

    label: str
    issues: frozenset[int]
    summary: str
    priority: str = ""
    next_action: str = ""


def _parse_priority(raw: object) -> str:
    m = re.search(r"\bP\s*([123])\b", str(raw or "").upper())
    return f"P{m.group(1)}" if m else ""


# A next_action is kept only when it names something a maintainer can open or run: a path or file,
# a function call, a dotted or snake_case / CamelCase identifier, a backtick span or a command.
_SPECIFIC_ACTION = re.compile(
    r"[\w.-]+/[\w./-]+"                       # a path: src/x, modules/tool/
    r"|\b[\w-]+\.(?:py|toml|json|ya?ml|md|cfg|ini|txt|sh)\b"  # a file name
    r"|\b\w+\(\)"                              # a function: resolve_tool()
    r"|\b[A-Za-z_]\w+\.[A-Za-z_]\w+\b"            # a dotted name: config.load (not e.g.)
    r"|\b[a-z][a-z0-9]*_[a-z0-9_]+\b"            # snake_case: forced_tools
    r"|\b[A-Z][a-z0-9]+[A-Z]\w*\b"               # CamelCase: ToolRegistry
    r"|`[^`]+`"                                 # a backtick span
    r"|\b(?:pytest|pip|git|openminion|quorum|python|make|uv)\s+[\w-]",  # a command
)


def is_specific_action(text: str) -> bool:
    """True when the action names a path, file, function, identifier or command to change or run."""
    return bool(_SPECIFIC_ACTION.search(text or ""))


# Names too common to tie an action to one cluster: they appear in every issue of the repo.
_UNGROUNDING_NAMES = frozenset({"openminion", "python", "pytest", "quorum", "docs", "tests", "src", "github", "pip", "git"})


def _name_variants(token: str) -> set[str]:
    """A named thing and its parts: `a/b/c.py` -> {a/b/c.py, c.py, c}; `load()` -> {load}."""
    core = token.strip("`'\" ").rstrip("()").rstrip("/").lower()
    out = {core}
    if "/" in core:
        out.add(core.rsplit("/", 1)[-1])
    if "." in core:
        out.update(part for part in core.split(".") if "_" in part or len(part) >= 6)
    return {v for v in out if len(v) >= 4 and v not in _UNGROUNDING_NAMES}


# Issues reach the models as their full body (whitespace collapsed) up to this many characters, so a
# traceback, file or flag deep in the report is in the prompt, not cut off at a short excerpt.
ISSUE_BODY_CAP = 4000


def issue_body_text(body: str, cap: int = ISSUE_BODY_CAP) -> str:
    """The issue body on one line, cut at ``cap`` characters on a word boundary."""
    flat = " ".join((body or "").split())
    if len(flat) <= cap:
        return flat
    return flat[:cap].rsplit(" ", 1)[0] + " [...]"


_NO_ACTION = re.compile(
    r"\b(?:no (?:further |specific |grounded |immediate )?action|none (?:needed|required)|nothing to (?:do|fix)"
    r"|no (?:fix|change)s? (?:is )?(?:needed|required)|not applicable|n/a)\b",
    re.IGNORECASE,
)
_PLAIN_WORD = re.compile(r"[a-z][a-z'-]+")
_ACTION_FILLER = frozenset({"issue", "issues", "cluster", "openminion", "sdk", "subsystem", "related", "including"})


def _content_words(text: str) -> set[str]:
    words = _PLAIN_WORD.findall(normalize_text(text))
    return {w for w in words if len(w) > 2 and w not in _STOPWORDS and w not in _ACTION_FILLER}


def action_rejection_reason(action: str, *, summaries: tuple[str, ...] | list[str] = (),
                            names: tuple[str, ...] | list[str] = ()) -> str:
    """Why ``action`` is no step a maintainer can take ("" when it is one).

    Rejected: an empty answer; "no action" while the issues name a file, function or command; a bare
    path or name with no step around it; a sentence whose words are mostly the cluster summary's.
    """
    text = (action or "").strip()
    if not text:
        return "empty"
    if names and _NO_ACTION.search(text):
        return f"says no action while the issues name `{names[0]}`"
    plain = re.sub(r"#\d+", " ", _SPECIFIC_ACTION.sub(" ", text))
    if len(_PLAIN_WORD.findall(plain.lower())) < 2:
        return "a bare path or name with no step to take"
    words = _content_words(text)
    for summary in summaries:
        shared = words & _content_words(summary or "")
        if words and len(shared) / len(words) >= 0.6:
            return "restates the cluster summary"
    return ""


def evidence_names(texts: list[str]) -> list[str]:
    """Files, functions, identifiers and commands named in the issue text, in order of first use."""
    seen: dict[str, None] = {}
    for text in texts:
        for m in _SPECIFIC_ACTION.finditer(text or ""):
            tok = m.group(0).strip("`").rstrip(".,;:")
            if any(v for v in _name_variants(tok)):
                seen.setdefault(tok, None)
    return list(seen)


def grounded_in(action: str, evidence_text: str, issue_numbers: set[int]) -> str:
    """The name in ``action`` that also appears in the cluster's issue text (or a cited #N of the
    cluster); "" when the action names nothing taken from the evidence."""
    if not action:
        return ""
    for n in re.findall(r"#(\d+)", action):
        if int(n) in issue_numbers:
            return f"#{n}"
    hay = (evidence_text or "").lower()
    for m in _SPECIFIC_ACTION.finditer(action):
        for v in sorted(_name_variants(m.group(0)), key=len, reverse=True):
            if v in hay:
                return v
    return ""


def parse_decision(text: str) -> Decision | None:
    """Parse a miner answer into a Decision; None when it is not a valid decision object."""
    match = re.search(r"\{.*\}", text or "", re.DOTALL)
    if not match:
        return None
    try:
        data = json.loads(match.group(0))
    except ValueError:
        return None
    if not isinstance(data, dict):
        return None
    label = re.sub(r"[\s\-/]+", "_", str(data.get("label") or "").strip().lower())
    if label not in DECISION_LABELS:
        return None
    raw_issues = data.get("issues")
    if not isinstance(raw_issues, list) or len(raw_issues) > 50:
        return None
    issues: set[int] = set()
    for item in raw_issues:
        m = re.fullmatch(r"#?\s*(\d{1,9})", str(item).strip(), re.ASCII)
        if not m:
            return None
        issues.add(int(m.group(1)))
    summary = unicodedata.normalize("NFKC", str(data.get("summary") or "")).strip()
    if not summary:
        return None
    # The summary is what gets published: it may not cite an issue the vote did not decide on.
    if any(len(n) > 9 or int(n) not in issues for n in re.findall(r"#\s*(\d+)", summary)):
        return None
    next_action = unicodedata.normalize("NFKC", str(data.get("next_action") or "")).strip()
    if any(len(n) > 9 or int(n) not in issues for n in re.findall(r"#\s*(\d+)", next_action)):
        next_action = ""
    # A vague step ("investigate and fix the bug") is rejected: it names no path, function or command.
    if not is_specific_action(next_action):
        next_action = ""
    return Decision(
        label=label,
        issues=frozenset(issues),
        summary=summary,
        priority=_parse_priority(data.get("priority")),
        next_action=next_action[:300],
    )


def decision_similarity(a: Decision, b: Decision) -> float:
    """0 when the labels differ, else Jaccard of the cited issue sets.

    Priority is not part of this score: it is voted on its own and reported as disputed when the
    agreeing votes differ (see _score_decisions). When both votes give a next action, its word overlap
    counts for NEXT_ACTION_WEIGHT.
    """
    if a.label != b.label:
        return 0.0
    if not a.issues and not b.issues:
        base = 1.0
    else:
        base = len(a.issues & b.issues) / len(a.issues | b.issues)
    if a.next_action and b.next_action:
        base = (1 - NEXT_ACTION_WEIGHT) * base + NEXT_ACTION_WEIGHT * pairwise_similarity(
            a.next_action, b.next_action
        )
    return round(base, 4)


@dataclass(frozen=True)
class AgreementEvaluation:
    """Result of scoring N miner votes."""

    agreement_score: float
    agreed_text: str
    is_split: bool
    majority_indices: tuple[int, ...]
    dissenting_indices: tuple[int, ...]
    disagreement_reason: str | None
    agreed_priority: str = ""
    agreed_action: str = ""
    priority_disputed: bool = False  # the agreeing votes gave more than one priority
    priority_breakdown: str = ""  # e.g. "P2 2/3, P3 1/3 (m3)" when disputed


def score_miner_votes(
    votes: list[MinerVote],
    *,
    threshold: float = 0.67,
) -> AgreementEvaluation:
    """Score agreement across miner outputs deterministically.

    Exact normalized-text majority yields 1.0 when unanimous or k/n when a strict
    subset matches identically. Otherwise average pairwise token overlap against
    the medoid vote determines agreement against ``threshold``.
    """
    valid = [(idx, v) for idx, v in enumerate(votes) if v.output.strip() and not v.error]
    if not valid:
        return AgreementEvaluation(
            agreement_score=0.0,
            agreed_text="",
            is_split=True,
            majority_indices=(),
            dissenting_indices=tuple(range(len(votes))),
            disagreement_reason="no valid miner outputs returned",
        )

    decisions = {idx: d for idx, v in valid if (d := parse_decision(v.output)) is not None}
    if len(decisions) >= 2:
        return _score_decisions(votes, decisions, threshold=threshold)

    if len(valid) == 1:
        idx, only = valid[0]
        return AgreementEvaluation(
            agreement_score=1.0 if len(votes) == 1 else round(1.0 / len(votes), 4),
            agreed_text=only.output.strip(),
            is_split=len(votes) > 1,
            majority_indices=(idx,),
            dissenting_indices=tuple(i for i in range(len(votes)) if i != idx),
            disagreement_reason="only 1 miner responded" if len(votes) > 1 else None,
        )

    # Check exact normalized cluster first.
    norm_counts = Counter(normalize_text(v.output) for _, v in valid)
    top_norm, top_count = norm_counts.most_common(1)[0]
    if top_count == len(votes) and top_norm:
        first_text = next(v.output.strip() for _, v in valid if normalize_text(v.output) == top_norm)
        return AgreementEvaluation(
            agreement_score=1.0,
            agreed_text=first_text,
            is_split=False,
            majority_indices=tuple(i for i, _ in valid),
            dissenting_indices=(),
            disagreement_reason=None,
        )

    # Compute pairwise similarity matrix among valid outputs to find medoid & cluster.
    pair_scores: dict[tuple[int, int], float] = {}
    medoid_idx = valid[0][0]
    best_avg = -1.0
    for i, vi in valid:
        total = 0.0
        for j, vj in valid:
            if i == j:
                continue
            key = (min(i, j), max(i, j))
            if key not in pair_scores:
                pair_scores[key] = pairwise_similarity(vi.output, vj.output)
            total += pair_scores[key]
        avg = total / (len(valid) - 1)
        if avg > best_avg:
            best_avg = avg
            medoid_idx = i

    medoid_vote = votes[medoid_idx]
    agree_idxs: list[int] = [medoid_idx]
    dissent_idxs: list[int] = []
    for i, vi in valid:
        if i == medoid_idx:
            continue
        key = (min(i, medoid_idx), max(i, medoid_idx))
        sim = pair_scores[key]
        if sim >= 0.55:
            agree_idxs.append(i)
        else:
            dissent_idxs.append(i)
    for i in range(len(votes)):
        if i not in agree_idxs and i not in dissent_idxs:
            dissent_idxs.append(i)

    # Agreement score combines fraction of agreeing miners and average pairwise similarity.
    cluster_ratio = len(agree_idxs) / len(votes)
    score = round(min(1.0, 0.6 * cluster_ratio + 0.4 * best_avg), 4)
    is_split = score < threshold or len(dissent_idxs) > 0 and len(agree_idxs) <= len(votes) // 2

    reason = None
    id_gap = issue_id_mismatch(votes, agree_idxs)
    if id_gap and not is_split:
        return AgreementEvaluation(
            agreement_score=score,
            agreed_text=medoid_vote.output.strip(),
            is_split=True,
            majority_indices=tuple(sorted(agree_idxs)),
            dissenting_indices=tuple(sorted(dissent_idxs)),
            disagreement_reason=id_gap,
        )
    if is_split:
        dissent_labels = ", ".join(votes[i].miner_id for i in dissent_idxs)
        reason = (
            f"miner vote split (score={score:.2f} < threshold={threshold:.2f}; "
            f"dissenting={dissent_labels or 'variance'})"
        )

    return AgreementEvaluation(
        agreement_score=score,
        agreed_text=medoid_vote.output.strip(),
        is_split=is_split,
        majority_indices=tuple(sorted(agree_idxs)),
        dissenting_indices=tuple(sorted(dissent_idxs)),
        disagreement_reason=reason,
    )


def _dissent_note(miner_id: str, decision: Decision | None, medoid: Decision) -> str:
    """Name what a dissenting miner differed on; a same-label dissent says which field split, not the label twice."""
    if decision is None:
        return f"{miner_id}=no decision"
    if decision.label != medoid.label:
        return f"{miner_id}={decision.label}"
    diffs = []
    if decision.issues != medoid.issues:
        diffs.append(f"cited {sorted(decision.issues)} vs {sorted(medoid.issues)}")
    if decision.priority and medoid.priority and decision.priority != medoid.priority:
        diffs.append(f"priority {decision.priority} vs {medoid.priority}")
    return f"{miner_id} same label, " + ("; ".join(diffs) if diffs else "low similarity on summary/action")


def _score_decisions(
    votes: list[MinerVote],
    decisions: dict[int, Decision],
    *,
    threshold: float,
) -> AgreementEvaluation:
    """Score on the structured decision (label + issue set); wording of the summary does not count.

    Votes that gave no parsable decision abstain: they never agree, but are not
    counted as a rival answer either. They stay in the denominator, so abstentions
    still pull the score down.
    """
    idxs = sorted(decisions)
    pair: dict[tuple[int, int], float] = {}
    medoid_idx = idxs[0]
    best_avg = -1.0
    for i in idxs:
        total = 0.0
        for j in idxs:
            if i == j:
                continue
            key = (min(i, j), max(i, j))
            if key not in pair:
                pair[key] = decision_similarity(decisions[i], decisions[j])
            total += pair[key]
        avg = total / (len(idxs) - 1)
        if avg > best_avg:
            best_avg = avg
            medoid_idx = i

    agree_idxs = [medoid_idx] + [
        i for i in idxs if i != medoid_idx and pair[(min(i, medoid_idx), max(i, medoid_idx))] >= 0.55
    ]
    dissent_idxs = [i for i in range(len(votes)) if i not in agree_idxs]
    cluster_ratio = len(agree_idxs) / len(votes)
    score = round(min(1.0, 0.6 * cluster_ratio + 0.4 * best_avg), 4)
    is_split = score < threshold or len(dissent_idxs) > 0 and len(agree_idxs) <= len(votes) // 2
    medoid = decisions[medoid_idx]
    breakdown = _priority_breakdown(votes, decisions, agree_idxs)

    reason = None
    gaps = [
        f"{votes[i].miner_id} cited {sorted(decisions[i].issues)} vs {sorted(medoid.issues)}"
        for i in agree_idxs
        if decisions[i].issues != medoid.issues
    ]
    if gaps and not is_split:
        is_split = True
        reason = "issue-ID set mismatch: " + "; ".join(gaps)
    elif is_split:
        rivals = ", ".join(_dissent_note(votes[i].miner_id, decisions.get(i), medoid) for i in dissent_idxs)
        reason = (
            f"miner decision split (score={score:.2f} < threshold={threshold:.2f}; "
            f"majority label={medoid.label}; dissenting={rivals or 'variance'})"
        )
    return AgreementEvaluation(
        agreement_score=score,
        agreed_text=medoid.summary,
        is_split=is_split,
        majority_indices=tuple(sorted(agree_idxs)),
        dissenting_indices=tuple(sorted(dissent_idxs)),
        disagreement_reason=reason,
        agreed_priority=_majority_priority([decisions[i] for i in agree_idxs]),
        agreed_action=medoid.next_action,
        priority_disputed=bool(breakdown),
        priority_breakdown=breakdown,
    )


def _priority_breakdown(votes: list[MinerVote], decisions: dict[int, Decision], agree_idxs: list[int]) -> str:
    """"" when the agreeing votes gave one priority; else each priority's k/n, naming the minority miners."""
    by_prio: dict[str, list[str]] = {}
    for i in agree_idxs:
        if decisions[i].priority:
            by_prio.setdefault(decisions[i].priority, []).append(votes[i].miner_id)
    if len(by_prio) < 2:
        return ""
    order = sorted(by_prio, key=lambda p: (-len(by_prio[p]), p))
    n = len(votes)
    parts = [f"{order[0]} {len(by_prio[order[0]])}/{n}"]
    parts += [f"{p} {len(by_prio[p])}/{n} ({', '.join(by_prio[p])})" for p in order[1:]]
    return ", ".join(parts)


def _majority_priority(agreeing: list[Decision]) -> str:
    """Priority most of the agreeing votes gave (ties go to the more urgent one)."""
    counts: dict[str, int] = {}
    for d in agreeing:
        if d.priority:
            counts[d.priority] = counts.get(d.priority, 0) + 1
    if not counts:
        return ""
    return sorted(counts, key=lambda p: (-counts[p], p))[0]

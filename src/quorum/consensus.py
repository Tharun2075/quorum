"""Deterministic, embedding-free consensus scoring for miner outputs."""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass

from quorum.models import MinerVote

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
class AgreementEvaluation:
    """Result of scoring N miner votes."""

    agreement_score: float
    agreed_text: str
    is_split: bool
    majority_indices: tuple[int, ...]
    dissenting_indices: tuple[int, ...]
    disagreement_reason: str | None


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

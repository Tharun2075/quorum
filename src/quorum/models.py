"""Typed Pydantic v2 schemas for Quorum consensus, delegation, and digests."""

from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, Field


VoteSource = Literal[
    "cortensor_delegate",
    "cortensor_validate",
    "cortensor_portal",
    "local_fallback",
    "injected_fault",
]
ClaimStatus = Literal["VERIFIED", "UNVERIFIED", "FALLBACK", "TIMEOUT"]
ApprovalDecision = Literal["not_needed", "allow_once", "deny"]


class MinerVote(BaseModel):
    """Single miner/model vote captured during a Quorum call."""

    miner_id: str
    model: str
    output: str
    normalized_output: str
    request_id: str
    latency_ms: float = 0.0
    source: VoteSource = "cortensor_delegate"
    is_fallback: bool = False
    error: str | None = None
    # Why a Portal slot was answered by the local fallback miner (vote still counts).
    fallback_reason: str | None = None


class ConsensusResult(BaseModel):
    """Full audit record for one consensus-gated model call."""

    call_index: int
    claim_id: str
    cluster_name: str
    issue_numbers: list[int] = Field(default_factory=list)
    prompt: str
    miners: list[MinerVote] = Field(default_factory=list)
    agreement_score: float = Field(ge=0.0, le=1.0)
    threshold: float = Field(default=0.67, ge=0.0, le=1.0)
    status: ClaimStatus
    retried: bool = False
    retry_miners: list[MinerVote] = Field(default_factory=list)
    approval_decision: ApprovalDecision = "not_needed"
    approval_id: str | None = None
    agreed_text: str = ""
    priority: str = ""  # voted by the miners (P1/P2/P3); "" when the votes gave none
    priority_votes: str = ""  # e.g. "3/3": miners whose vote gave the agreed priority
    next_action: str = ""  # the medoid miner's next maintainer step
    validate_verdict: str | None = None
    validate_confidence: float | None = None
    validate_request_id: str | None = None
    request_ids: list[str] = Field(default_factory=list)
    disagreement_reason: str | None = None
    fallback_reason: str | None = None
    timestamp: str = ""
    replay_inputs: dict[str, Any] = Field(default_factory=dict)


class IssueClusterSummary(BaseModel):
    """Typed subagent output for a single OpenMinion issue cluster."""

    cluster_name: str
    issue_numbers: list[int]
    headline: str
    key_theme: str
    recommended_action: str


class DigestClaim(BaseModel):
    """One verifiable factual line inside the generated issue digest."""

    claim_id: str
    call_index: int
    cluster_name: str
    issue_numbers: list[int]
    statement: str
    status: ClaimStatus
    agreement_score: float
    miner_vote_summary: str
    request_ids: list[str] = Field(default_factory=list)
    approval_decision: ApprovalDecision = "not_needed"
    validate_verdict: str | None = None
    validate_request_id: str | None = None
    attached_miner_outputs: list[dict[str, str]] = Field(default_factory=list)


class IssueDigestReport(BaseModel):
    """Top-level artifact emitted by `quorum digest`."""

    repo: str
    session_id: str
    generated_at: str
    notice: str = (
        "AI-generated issue digest; not professional, security, or legal advice. "
        "Verify critical claims against upstream source records."
    )
    used_fallback: bool = False
    fallback_reason: str | None = None
    total_claims: int = 0
    verified_count: int = 0
    unverified_count: int = 0
    fallback_count: int = 0
    timeout_count: int = 0
    split_rate: float = 0.0
    claims: list[DigestClaim] = Field(default_factory=list)
    markdown_path: str = ""
    workbench_path: str = ""

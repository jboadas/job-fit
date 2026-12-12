"""Combine rules and retrieval into a single, explainable score."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from . import rules
from .corpus import Chunk
from .retrieve import BM25

KNOWN_GAPS = {
    "Kubernetes",
    "Terraform",
    "Polars",
    "GraphQL",
    "Elixir",
    "Rust",
    "React",
    "TypeScript",
    "Go",
    "PHP",
    ".NET",
    "Scala",
    "Salesforce",
}


@dataclass(frozen=True)
class Evidence:
    requirement: str
    status: str
    chunk_id: str | None = None
    source: str | None = None
    section: str | None = None
    text: str | None = None
    score: float = 0.0


@dataclass
class Result:
    score: int
    verdict: str
    blockers: list[rules.Blocker]
    signals: list[rules.Signal]
    gaps: list[rules.Gap]
    evidence: list[Evidence]
    summary: str


def _evidence(text: str, retriever: BM25) -> list[Evidence]:
    found: list[Evidence] = []
    for name in rules.detect_requirements(text):
        if name == "English fluency":
            found.append(
                Evidence(
                    name,
                    "gap",
                    text=(
                        "Profile: professional reading, writing and listening; "
                        "spoken fluency in progress."
                    ),
                )
            )
            continue
        if name in KNOWN_GAPS:
            found.append(Evidence(name, "gap"))
            continue

        pattern = rules.REQUIREMENT_PATTERNS[name]
        hits = retriever.search(name, top_k=8)
        matching = [hit for hit in hits if pattern.search(hit.chunk.text)]
        if matching:
            chunk = _best(matching).chunk
            found.append(
                Evidence(
                    name,
                    "covered",
                    chunk.id,
                    chunk.source,
                    chunk.section,
                    chunk.text,
                )
            )
        elif hits:
            chunk = hits[0].chunk
            found.append(
                Evidence(
                    name,
                    "partial",
                    chunk.id,
                    chunk.source,
                    chunk.section,
                    chunk.text,
                    hits[0].score,
                )
            )
        else:
            found.append(Evidence(name, "gap"))
    return found


# Prefer evidence from real work over skills lists and summaries.
SECTION_PRIORITY = {"experience": 0, "projects": 1, "profile": 2}


def _best(hits: list) -> object:
    return sorted(
        hits,
        key=lambda hit: (
            SECTION_PRIORITY.get(hit.chunk.source, 3),
            -hit.score,
        ),
    )[0]


CAP_GAPS = {
    "verbal_english": "Spoken English is still in progress, so APPLY is capped at MAYBE.",
    "video_screen": "Requires a recorded video/facecam screen, so APPLY is capped at MAYBE.",
}


def _summary(
    score: int,
    verdict: str,
    blockers: list[rules.Blocker],
    signals: list[rules.Signal],
    gaps: list[rules.Gap],
) -> str:
    if blockers:
        names = ", ".join(blocker.name for blocker in blockers)
        return (
            f"Hard blocker: {names}. The score is zero by policy, "
            "not by lack of skill."
        )

    top = sorted(signals, key=lambda signal: signal.weight, reverse=True)[:3]
    strengths = ", ".join(signal.name for signal in top) or "no strong signals"
    notes = [CAP_GAPS[gap.name] for gap in gaps if gap.name in CAP_GAPS]
    note = (" " + " ".join(notes)) if notes else ""
    if gaps:
        weak = ", ".join(gap.name for gap in gaps)
        return (
            f"{verdict} ({score}/100). Strengths: {strengths}. "
            f"Gaps: {weak}.{note}"
        )
    return f"{verdict} ({score}/100). Strengths: {strengths}.{note}"


def score_text(text: str, chunks: Iterable[Chunk]) -> Result:
    retriever = BM25(chunks)
    blockers = rules.find_blockers(text)
    signals = rules.find_signals(text)
    gaps = rules.find_gaps(text)

    raw = sum(signal.weight for signal in signals) - sum(gap.weight for gap in gaps)
    score = max(0, min(100, raw))

    if blockers:
        score = 0
        verdict = "SKIP"
    elif score >= 70:
        verdict = "APPLY"
    elif score >= 45:
        verdict = "MAYBE"
    else:
        verdict = "SKIP"

    # Both spoken English and recorded video/facecam screens expose hiring
    # friction points before code review. Never let them reach APPLY.
    if verdict == "APPLY" and any(gap.name in CAP_GAPS for gap in gaps):
        verdict = "MAYBE"

    return Result(
        score=score,
        verdict=verdict,
        blockers=blockers,
        signals=signals,
        gaps=gaps,
        evidence=_evidence(text, retriever),
        summary=_summary(score, verdict, blockers, signals, gaps),
    )

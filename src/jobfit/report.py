"""Render a scoring result as Markdown or JSON."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from .score import Result


def to_dict(result: Result, explanation: str | None = None) -> dict[str, Any]:
    data = asdict(result)
    if explanation:
        data["explanation"] = explanation
    return data


def _cell(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", " ").strip()


def _short(text: str | None, limit: int = 280) -> str:
    if not text:
        return ""
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


def to_markdown(result: Result, title: str | None = None) -> str:
    lines: list[str] = ["# Job fit"]
    if title:
        lines[0] += f" — {title}"
    lines += [
        "",
        f"**{result.score}/100 · {result.verdict}**",
        "",
        result.summary,
        "",
    ]

    if result.blockers:
        lines += ["## Blockers", "", "| Blocker | Evidence |", "|---|---|"]
        for blocker in result.blockers:
            lines.append(f"| {_cell(blocker.name)} | {_cell(blocker.evidence)} |")
        lines.append("")

    if result.signals:
        lines += ["## Signals", "", "| Signal | Weight | Evidence |", "|---|---:|---|"]
        for signal in sorted(result.signals, key=lambda item: item.weight, reverse=True):
            lines.append(
                f"| {_cell(signal.name)} | +{signal.weight} | {_cell(signal.evidence)} |"
            )
        lines.append("")

    if result.gaps:
        lines += ["## Gaps", "", "| Gap | Weight | Evidence |", "|---|---:|---|"]
        for gap in result.gaps:
            lines.append(f"| {_cell(gap.name)} | -{gap.weight} | {_cell(gap.evidence)} |")
        lines.append("")

    if result.evidence:
        lines += ["## Evidence", "", "| Requirement | Status | Source |", "|---|---|---|"]
        for item in result.evidence:
            source = item.source or "—"
            lines.append(f"| {_cell(item.requirement)} | {item.status} | {_cell(source)} |")
        lines.append("")
        details = [item for item in result.evidence if item.text]
        if details:
            lines += ["### Retrieved evidence", ""]
            for item in details:
                location = item.source or "profile"
                if item.section:
                    location += f" · {item.section}"
                lines.append(f"- **{item.requirement}** ({location}): {_short(item.text)}")
            lines.append("")

    return "\n".join(lines).strip() + "\n"

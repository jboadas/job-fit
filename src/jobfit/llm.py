"""Optional LLM explanation.

The score is always computed by the deterministic rules. The LLM only writes a
short rationale from the evidence that was retrieved, so it cannot invent
experience. Configure an OpenAI-compatible endpoint:

    JOBFIT_LLM_BASE_URL=http://localhost:11434/v1
    JOBFIT_LLM_MODEL=llama3.1
    JOBFIT_LLM_API_KEY=          # optional for local servers
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

from .score import Result


def _prompt(job_text: str, result: Result) -> str:
    evidence = "\n".join(
        f"- {item.requirement} ({item.status}): {item.text}"
        for item in result.evidence
        if item.text
    )
    blockers = ", ".join(item.name for item in result.blockers) or "none"
    gaps = ", ".join(item.name for item in result.gaps) or "none"
    return f"""You are a strict job-fit reviewer. Use only the evidence below.
Do not invent experience. Do not change the score.

JOB POSTING:
{job_text[:6000]}

RULE-BASED RESULT:
score={result.score}/100 verdict={result.verdict}
blockers={blockers}
gaps={gaps}

RETRIEVED EVIDENCE:
{evidence or "none"}

Write 3-5 sentences: why the verdict, the strongest match, and the biggest gap.
Be concrete and sober. No marketing language."""


def explain(job_text: str, result: Result) -> str | None:
    base_url = os.environ.get("JOBFIT_LLM_BASE_URL")
    model = os.environ.get("JOBFIT_LLM_MODEL")
    if not base_url or not model:
        return None

    payload = {
        "model": model,
        "messages": [{"role": "user", "content": _prompt(job_text, result)}],
        "temperature": 0.2,
    }
    headers = {"Content-Type": "application/json"}
    api_key = os.environ.get("JOBFIT_LLM_API_KEY")
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    request = urllib.request.Request(
        base_url.rstrip("/") + "/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            data = json.loads(response.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"].strip()
    except (urllib.error.URLError, KeyError, IndexError, json.JSONDecodeError):
        return None

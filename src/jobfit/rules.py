"""Deterministic rules: hard blockers, weighted signals and known gaps.

The rules are intentionally boring and auditable. They never claim experience:
they only detect what the posting asks for and compare it with the profile.
"""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Blocker:
    name: str
    evidence: str


@dataclass(frozen=True)
class Signal:
    name: str
    weight: int
    evidence: str


@dataclass(frozen=True)
class Gap:
    name: str
    weight: int
    evidence: str


# (name, pattern)
BLOCKERS: list[tuple[str, re.Pattern[str]]] = [
    (
        "consultancy_or_staffing",
        re.compile(
            r"\b(for our client|our client is|our client,|on behalf of our client|"
            r"staffing agency|talent network|recruitment agency|"
            r"dedicated teams?|nearshore|offshore|"
            r"we are (an? )?(outsourcing|staffing|consultancy|recruitment|headhunting)|"
            r"we're (an? )?(outsourcing|staffing|consultancy|recruitment|headhunting))\b",
            re.I,
        ),
    ),
    (
        "us_work_authorization",
        re.compile(
            r"\b(us only|u\.s\. only|w-?2|must be authorized to work in|"
            r"authorized to work in the (us|united states)|"
            r"must be based in the (us|united states)|"
            r"citizenship required|security clearance|green card)\b",
            re.I,
        ),
    ),
    (
        "eu_uk_ca_work_authorization",
        re.compile(
            r"\b(must be based in (canada|the uk|united kingdom|europe|the eu)|"
            r"eu work permit|right to work in the (uk|eu)|canadian work permit)\b",
            re.I,
        ),
    ),
    (
        "residency_restriction",
        re.compile(
            r"\b(open only to (candidates|applicants) (residing|based) in|"
            r"must (be )?(residing|based|reside) in (the )?(us|united states|canada|uk|"
            r"united kingdom|europe|eu|alberta|british columbia|manitoba|"
            r"new brunswick|newfoundland|nova scotia|ontario|prince edward island|"
            r"saskatchewan|quebec))\b",
            re.I,
        ),
    ),
    (
        "hybrid_or_onsite",
        re.compile(r"\b(hybrid(?! cloud)|on-?site|in-?office|relocat\w*)\b", re.I),
    ),
    ("junior", re.compile(r"\b(junior|intern|internship|entry[- ]level|graduate)\b", re.I)),
]

# (name, weight, pattern)
SIGNALS: list[tuple[str, int, re.Pattern[str]]] = [
    (
        "python_backend",
        22,
        re.compile(r"\b(python|fastapi|django|flask|asyncio)\b", re.I),
    ),
    (
        "data_quality",
        18,
        re.compile(
            r"\b(dedup\w*|record linkage|entity resolution|data cleaning|"
            r"data quality|ocr|etl|data pipelines?)\b",
            re.I,
        ),
    ),
    ("postgres", 10, re.compile(r"\b(postgres(?:ql)?|psql)\b", re.I)),
    ("linux", 7, re.compile(r"\b(linux|debian|ubuntu|suse|bash)\b", re.I)),
    (
        "remote_async",
        12,
        re.compile(r"\b(remote|worldwide|anywhere|async\w*|distributed team)\b", re.I),
    ),
    (
        "aws_app",
        8,
        re.compile(r"\b(aws|boto3|dynamodb|lambda|s3|iam|serverless)\b", re.I),
    ),
    ("docker_ci", 5, re.compile(r"\b(docker|ci/cd|github actions|pytest)\b", re.I)),
    (
        "domain",
        5,
        re.compile(r"\b(bank\w*|aviation|airline\w*|payments?|fintech|financial)\b", re.I),
    ),
    (
        "seniority",
        8,
        re.compile(r"\b(senior|staff|principal|lead|5\+ years|7\+ years|8\+ years)\b", re.I),
    ),
    (
        "agentic",
        5,
        re.compile(r"\b(llms?|agentic|agents?|orchestration|rag)\b", re.I),
    ),
]

# (name, weight, pattern)
GAPS: list[tuple[str, int, re.Pattern[str]]] = [
    (
        "verbal_english",
        8,
        re.compile(
            r"\b(fluent|fluency)\s+(in\s+)?(spoken\s+|written\s+|verbal\s+)?english\b|"
            r"\benglish\s+(fluency|fluent)\b|"
            r"\b(verbal|spoken)\s+english\b|"
            r"\bfluent\s+(spoken|verbal)\s+english\b",
            re.I,
        ),
    ),
    (
        "us_company_experience",
        10,
        re.compile(
            r"\b((us|u\.s\.)[- ]based|american) (company|employer)|"
            r"experience (?:working )?(?:at|in|with) (?:a )?(us|u\.s\.)\b",
            re.I,
        ),
    ),
    ("terraform", 5, re.compile(r"\bterraform\b", re.I)),
    ("kubernetes", 4, re.compile(r"\b(kubernetes|k8s|eks)\b", re.I)),
    ("polars", 3, re.compile(r"\bpolars\b", re.I)),
    ("graphql", 3, re.compile(r"\bgraphql\b", re.I)),
    ("rds", 5, re.compile(r"\b(rds|aurora)\b", re.I)),
    ("strict_tdd", 3, re.compile(r"\b(tdd|test[- ]driven)\b", re.I)),
    ("elixir", 6, re.compile(r"\belixir\b", re.I)),
    ("rust", 5, re.compile(r"\brust\b", re.I)),
    ("react", 5, re.compile(r"\breact(?:\.js)?\b", re.I)),
    ("typescript", 4, re.compile(r"\btypescript\b", re.I)),
    ("golang", 5, re.compile(r"\bgolang\b", re.I)),
    ("php", 5, re.compile(r"\bphp\b", re.I)),
    ("dotnet", 4, re.compile(r"\b(\.net|dotnet|c#)\b", re.I)),
    ("scala", 4, re.compile(r"\bscala\b", re.I)),
    ("salesforce", 4, re.compile(r"\bsalesforce\b", re.I)),
]

# Requirements worth citing evidence for. (name, pattern)
REQUIREMENTS: list[tuple[str, re.Pattern[str]]] = [
    ("Python", re.compile(r"\bpython\b", re.I)),
    ("FastAPI", re.compile(r"\bfastapi\b", re.I)),
    ("Django", re.compile(r"\bdjango\b", re.I)),
    ("Flask", re.compile(r"\bflask\b", re.I)),
    ("PostgreSQL", re.compile(r"\b(postgres(?:ql)?|psql)\b", re.I)),
    ("Redis", re.compile(r"\bredis\b", re.I)),
    ("Linux", re.compile(r"\blinux\b", re.I)),
    ("Docker", re.compile(r"\bdocker\b", re.I)),
    ("AWS", re.compile(r"\baws\b", re.I)),
    ("boto3", re.compile(r"\bboto3\b", re.I)),
    ("DynamoDB", re.compile(r"\bdynamodb\b", re.I)),
    ("Lambda", re.compile(r"\blambda\b", re.I)),
    ("S3", re.compile(r"\bs3\b", re.I)),
    ("IAM", re.compile(r"\biam\b", re.I)),
    ("Ansible", re.compile(r"\bansible\b", re.I)),
    ("Kubernetes", re.compile(r"\b(kubernetes|k8s|eks)\b", re.I)),
    ("Terraform", re.compile(r"\bterraform\b", re.I)),
    ("Polars", re.compile(r"\bpolars\b", re.I)),
    ("GraphQL", re.compile(r"\bgraphql\b", re.I)),
    ("record linkage", re.compile(r"\b(record linkage|entity resolution|dedup\w*)\b", re.I)),
    ("OCR", re.compile(r"\bocr\b", re.I)),
    ("data pipelines", re.compile(r"\b(etl|data pipelines?)\b", re.I)),
    ("LLM agents", re.compile(r"\b(llms?|agentic|agents?|orchestration)\b", re.I)),
    ("RAG", re.compile(r"\b(rag|retrieval[- ]augmented)\b", re.I)),
    ("English fluency", re.compile(r"\b(fluent|verbal|spoken english)\b", re.I)),
    ("banking", re.compile(r"\bbank\w*\b", re.I)),
    ("aviation", re.compile(r"\b(aviation|airline\w*)\b", re.I)),
    ("payments", re.compile(r"\bpayments?\b", re.I)),
    ("Elixir", re.compile(r"\belixir\b", re.I)),
    ("Rust", re.compile(r"\brust\b", re.I)),
    ("React", re.compile(r"\breact(?:\.js)?\b", re.I)),
    ("TypeScript", re.compile(r"\btypescript\b", re.I)),
    ("Go", re.compile(r"\bgolang\b", re.I)),
    ("PHP", re.compile(r"\bphp\b", re.I)),
    (".NET", re.compile(r"\b(\.net|dotnet|c#)\b", re.I)),
    ("Scala", re.compile(r"\bscala\b", re.I)),
    ("Salesforce", re.compile(r"\bsalesforce\b", re.I)),
]

REQUIREMENT_PATTERNS = dict(REQUIREMENTS)

NEGATION_RE = re.compile(r"\b(no|not|without|don't|doesn't|never)\b", re.I)


def _negated(text: str, start: int) -> bool:
    return bool(NEGATION_RE.search(text[max(0, start - 25) : start]))


def find_blockers(text: str) -> list[Blocker]:
    found: list[Blocker] = []
    for name, pattern in BLOCKERS:
        for match in pattern.finditer(text):
            if name in {"hybrid_or_onsite", "junior"} and _negated(text, match.start()):
                continue
            found.append(Blocker(name, match.group(0).strip()))
            break
    return found


def find_signals(text: str) -> list[Signal]:
    found: list[Signal] = []
    for name, weight, pattern in SIGNALS:
        match = pattern.search(text)
        if match:
            found.append(Signal(name, weight, match.group(0).strip()))
    return found


def find_gaps(text: str) -> list[Gap]:
    found: list[Gap] = []
    for name, weight, pattern in GAPS:
        match = pattern.search(text)
        if match:
            found.append(Gap(name, weight, match.group(0).strip()))
    return found


def detect_requirements(text: str) -> list[str]:
    return [name for name, pattern in REQUIREMENTS if pattern.search(text)]

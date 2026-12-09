"""Command line interface."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from html import unescape
from pathlib import Path

from . import llm
from .corpus import load_corpus
from .report import to_dict, to_markdown
from .score import score_text

USER_AGENT = "jobfit/0.1 (+https://github.com/jboadas/job-fit)"

ARTICLE_RE = re.compile(r"<article\b[^>]*>(.*?)</article>", re.I | re.S)
MAIN_RE = re.compile(r"<main\b[^>]*>(.*?)</main>", re.I | re.S)
BODY_RE = re.compile(r"<body\b[^>]*>(.*?)</body>", re.I | re.S)
NOISE_RE = re.compile(
    r"<(script|style|noscript|nav|header|footer|aside|menu)\b[^>]*>"
    r".*?</\1>",
    re.I | re.S,
)
TAG_RE = re.compile(r"<[^>]+>")
CONTAINER_RE = re.compile(
    r'<(div|section|article)\b[^>]*class="[^"]*'
    r'(?:prose|job-description|jobdescription|job_description|posting|description)'
    r'[^"]*"[^>]*>',
    re.I,
)


def _clean(fragment: str) -> str:
    fragment = NOISE_RE.sub(" ", fragment)
    fragment = TAG_RE.sub(" ", fragment)
    return " ".join(unescape(fragment).split())


def _container_text(html: str) -> str:
    """Extract the first description-like container, balancing nested tags."""
    for match in CONTAINER_RE.finditer(html):
        tag = match.group(1).lower()
        start = match.end()
        depth = 1
        for token in re.finditer(rf"<{tag}\b|</{tag}>", html[start:], re.I):
            depth += -1 if token.group(0).startswith("</") else 1
            if depth == 0:
                text = _clean(html[start : start + token.start()])
                if len(text) > 40:
                    return text
                break
    return ""


def html_to_text(html: str) -> str:
    """Extract the main text, preferring article/main over page chrome.

    Job boards put navigation and location filters around the posting. Reading
    the whole body can turn a location menu entry such as "Remote / Hybrid,
    North Carolina" into a false on-site blocker.
    """
    for pattern in (ARTICLE_RE, MAIN_RE):
        match = pattern.search(html)
        if match:
            text = _clean(match.group(1))
            if len(text) > 200:
                return text
    text = _container_text(html)
    if text:
        return text
    match = BODY_RE.search(html)
    if match:
        text = _clean(match.group(1))
        if len(text) > 200:
            return text
    return _clean(html)


def fetch_text(url: str) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=30) as response:
        charset = response.headers.get_content_charset() or "utf-8"
        html = response.read().decode(charset, errors="replace")
    return html_to_text(html)


def _read_job(args: argparse.Namespace) -> str:
    if args.url:
        return fetch_text(args.url)
    if args.file:
        return Path(args.file).read_text(encoding="utf-8")
    if args.text:
        return args.text
    return sys.stdin.read()


def _profile_dir(args: argparse.Namespace) -> Path:
    if args.profile:
        return Path(args.profile)
    env = os.environ.get("JOBFIT_PROFILE")
    if env:
        return Path(env)
    local = Path("profile")
    if local.is_dir():
        return local
    return Path("profile.example")


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="jobfit",
        description="Score a job posting against a verified profile.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    score = subparsers.add_parser("score", help="score one job posting")
    source = score.add_mutually_exclusive_group()
    source.add_argument("--url", help="fetch the posting from a URL")
    source.add_argument("--file", help="read the posting from a text file")
    source.add_argument("--text", help="use the posting passed inline")
    score.add_argument("--profile", help="profile corpus directory")
    score.add_argument("--json", action="store_true", help="emit JSON")
    score.add_argument("--out", help="write the result to a file")
    score.add_argument("--llm", action="store_true", help="add an LLM explanation")
    score.add_argument("--title", help="optional job title for the report")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command != "score":
        parser.error("unknown command")

    try:
        job_text = _read_job(args)
    except (urllib.error.URLError, OSError) as error:
        print(f"jobfit: could not read the posting: {error}", file=sys.stderr)
        return 1

    profile = _profile_dir(args)
    if not profile.is_dir():
        print(f"jobfit: profile directory not found: {profile}", file=sys.stderr)
        return 1

    chunks = load_corpus(profile)
    if not chunks:
        print(f"jobfit: no Markdown files in {profile}", file=sys.stderr)
        return 1

    result = score_text(job_text, chunks)
    explanation = llm.explain(job_text, result) if args.llm else None

    if args.json:
        output = json.dumps(to_dict(result, explanation), indent=2, ensure_ascii=False)
    else:
        output = to_markdown(result, title=args.title)
        if explanation:
            output += f"\n## LLM explanation\n\n{explanation}\n"

    if args.out:
        Path(args.out).write_text(output, encoding="utf-8")
        print(f"wrote {args.out}", file=sys.stderr)
    else:
        print(output, end="")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

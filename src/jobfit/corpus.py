"""Load the profile corpus.

The corpus is plain Markdown. Every bullet and every paragraph becomes a
retrieval chunk, so the scorer can cite the exact line that supports a match.
Only positive evidence belongs here: gaps are declared in ``rules.py`` so the
retriever cannot mistake "not used" for proof.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

TAG_RE = re.compile(r"<!--\s*tags:\s*([^>]*?)\s*-->")
COMMENT_RE = re.compile(r"<!--.*?-->")


@dataclass(frozen=True)
class Chunk:
    id: str
    source: str
    section: str
    text: str
    tags: tuple[str, ...] = ()


def load_corpus(root: Path) -> list[Chunk]:
    """Load every ``*.md`` file under ``root`` into retrieval chunks."""
    chunks: list[Chunk] = []
    for path in sorted(root.glob("*.md")):
        chunks.extend(parse_file(path))
    return chunks


def parse_file(path: Path) -> list[Chunk]:
    source = path.stem
    section = ""
    chunks: list[Chunk] = []
    buffer: list[str] = []

    def flush() -> None:
        nonlocal buffer
        text = " ".join(buffer).strip()
        buffer = []
        if not text:
            return
        tags: tuple[str, ...] = ()
        match = TAG_RE.search(text)
        if match:
            tags = tuple(
                tag.strip().lower()
                for tag in match.group(1).split(",")
                if tag.strip()
            )
        text = COMMENT_RE.sub("", text).strip()
        if not text:
            return
        chunks.append(
            Chunk(
                id=f"{source}:{len(chunks)}",
                source=source,
                section=section,
                text=text,
                tags=tags,
            )
        )

    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            flush()
            continue
        if line.startswith("#"):
            flush()
            section = line.lstrip("#").strip()
            continue
        if line.startswith("- "):
            flush()
            buffer = [line[2:].strip()]
            continue
        buffer.append(line)

    flush()
    return chunks

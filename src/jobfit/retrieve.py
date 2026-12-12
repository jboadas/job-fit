"""BM25 retrieval over the profile corpus.

No embeddings, no vector database, no model download. For a corpus of a few
dozen bullets, lexical retrieval is faster, deterministic and easier to audit
than a neural index. The ``Retriever`` interface leaves room for an embedding
backend later.
"""

from __future__ import annotations

import math
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass
from typing import Iterable, Protocol

from .corpus import Chunk

TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9+#._]*")

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has",
    "have", "in", "is", "it", "its", "of", "on", "or", "that", "the", "to",
    "was", "were", "will", "with", "you", "your", "we", "our", "this", "these",
    "those", "their", "they", "them", "he", "she", "his", "her", "not", "no",
    "but", "if", "then", "than", "so", "such", "can", "could", "should",
    "would", "may", "might", "must", "do", "does", "did", "been", "being",
    "about", "into", "over", "under", "between", "within", "without",
}

SYNONYMS = {
    "postgres": "postgresql",
    "psql": "postgresql",
    "k8s": "kubernetes",
    "eks": "kubernetes",
    "dedupe": "deduplication",
    "dedup": "deduplication",
    "deduplicating": "deduplication",
    "deduplicacion": "deduplication",
    "llms": "llm",
    "agents": "agent",
    "agentic": "agent",
    "agentes": "agent",
    "multiagente": "agent",
    "pipelines": "pipeline",
    "rag": "retrieval",
    "remoto": "remote",
    "remota": "remote",
    "teletrabajo": "remote",
    "asincrono": "async",
    "asincrona": "async",
    "asynchronous": "async",
    "datos": "data",
    "limpieza": "cleaning",
    "calidad": "quality",
    "pruebas": "testing",
    "prueba": "testing",
    "automatizadas": "automated",
    "automatizados": "automated",
    "automatizacion": "automation",
    "seguridad": "security",
    "despliegue": "deployment",
    "despliegues": "deployment",
    "monitoreo": "monitoring",
    "orquestacion": "orchestration",
    "banca": "banking",
    "bancaria": "banking",
    "bancario": "banking",
    "financiero": "financial",
    "financiera": "financial",
    "aviacion": "aviation",
    "pagos": "payments",
    "redes": "networking",
    "servidores": "linux",
}


def _strip_accents(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def tokenize(text: str) -> list[str]:
    tokens: list[str] = []
    for raw in TOKEN_RE.findall(_strip_accents(text).lower()):
        raw = raw.rstrip(".")
        token = SYNONYMS.get(raw, raw)
        if token in STOPWORDS or len(token) < 2:
            continue
        tokens.append(token)
    return tokens


@dataclass(frozen=True)
class Retrieved:
    chunk: Chunk
    score: float


class Retriever(Protocol):
    def search(self, query: str, top_k: int = 5) -> list[Retrieved]: ...


class BM25:
    def __init__(
        self,
        chunks: Iterable[Chunk],
        k1: float = 1.5,
        b: float = 0.75,
    ) -> None:
        self.chunks = list(chunks)
        self.docs = [tokenize(chunk.text) for chunk in self.chunks]
        self.doc_len = [len(doc) for doc in self.docs]
        self.avgdl = sum(self.doc_len) / max(1, len(self.docs))
        self.n = len(self.docs)
        self.df: Counter[str] = Counter()
        for doc in self.docs:
            for term in set(doc):
                self.df[term] += 1
        self.k1 = k1
        self.b = b

    def _idf(self, term: str) -> float:
        df = self.df.get(term, 0)
        return math.log(1 + (self.n - df + 0.5) / (df + 0.5))

    def search(self, query: str, top_k: int = 5) -> list[Retrieved]:
        terms = tokenize(query)
        if not terms or not self.docs:
            return []

        results: list[Retrieved] = []
        for index, doc in enumerate(self.docs):
            freq = Counter(doc)
            length = self.doc_len[index]
            score = 0.0
            for term in terms:
                tf = freq.get(term, 0)
                if not tf:
                    continue
                denom = tf + self.k1 * (
                    1 - self.b + self.b * length / max(1e-9, self.avgdl)
                )
                score += self._idf(term) * (tf * (self.k1 + 1)) / denom
            if score > 0:
                results.append(Retrieved(self.chunks[index], score))

        results.sort(key=lambda item: item.score, reverse=True)
        return results[:top_k]

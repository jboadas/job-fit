from pathlib import Path

from jobfit.corpus import load_corpus
from jobfit.score import score_text

ROOT = Path(__file__).resolve().parents[1] / "profile.example"


def test_us_only_posting_scores_zero():
    result = score_text("Senior Python Engineer. US only. W2.", load_corpus(ROOT))
    assert result.score == 0
    assert result.verdict == "SKIP"


def test_strong_posting_is_apply():
    text = (
        "Senior Python engineer. FastAPI, PostgreSQL, Linux, remote worldwide, "
        "AWS Lambda, Docker, banking. Record linkage a plus."
    )
    result = score_text(text, load_corpus(ROOT))
    assert result.score >= 70
    assert result.verdict == "APPLY"


def test_english_fluency_is_reported_as_gap():
    text = "Senior Python engineer, remote. Fluent verbal English required."
    result = score_text(text, load_corpus(ROOT))
    english = [item for item in result.evidence if item.requirement == "English fluency"]
    assert english and english[0].status == "gap"


def test_verbal_english_caps_apply_at_maybe():
    text = (
        "Senior Python engineer. FastAPI, PostgreSQL, Linux, remote worldwide, "
        "AWS Lambda, Docker, banking. Record linkage a plus. "
        "Fluent verbal English required."
    )
    result = score_text(text, load_corpus(ROOT))
    assert result.score >= 70
    assert result.verdict == "MAYBE"
    assert "capped at MAYBE" in result.summary


def test_kubernetes_is_reported_as_gap():
    text = "Senior Python engineer, remote, Kubernetes."
    result = score_text(text, load_corpus(ROOT))
    kubernetes = [item for item in result.evidence if item.requirement == "Kubernetes"]
    assert kubernetes and kubernetes[0].status == "gap"


def test_rag_is_covered_by_retrieval_evidence():
    text = (
        "Senior Python engineer, remote. Build a RAG pipeline with "
        "retrieval-augmented generation."
    )
    result = score_text(text, load_corpus(ROOT))
    rag = [item for item in result.evidence if item.requirement == "RAG"]
    assert rag and rag[0].status == "covered"

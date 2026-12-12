from pathlib import Path

from jobfit.corpus import load_corpus
from jobfit.retrieve import BM25

ROOT = Path(__file__).resolve().parents[1] / "profile.example"


def test_record_linkage_ranks_the_dedupe_project():
    chunks = load_corpus(ROOT)
    results = BM25(chunks).search("record linkage deduplication", top_k=3)
    assert results
    assert any("record linkage" in result.chunk.text.lower() for result in results)


def test_kubernetes_is_absent_from_the_example_profile():
    chunks = load_corpus(ROOT)
    results = BM25(chunks).search("kubernetes", top_k=3)
    assert all("kubernetes" not in result.chunk.text.lower() for result in results)


def test_postgres_ranks_the_skills_or_experience():
    chunks = load_corpus(ROOT)
    results = BM25(chunks).search("PostgreSQL", top_k=3)
    assert results
    assert any("postgres" in result.chunk.text.lower() for result in results)


def test_trailing_period_does_not_break_term_matching(tmp_path):
    (tmp_path / "profile.md").write_text(
        "## Skills\n\n- Frontend: vanilla JavaScript, HTML, CSS.\n",
        encoding="utf-8",
    )
    results = BM25(load_corpus(tmp_path)).search("CSS", top_k=3)
    assert results
    assert "CSS" in results[0].chunk.text


def test_spanish_accents_and_synonyms_retrieve_english_evidence():
    chunks = load_corpus(ROOT)
    results = BM25(chunks).search(
        "Limpieza de datos y deduplicación asíncrona con pruebas automatizadas.",
        top_k=3,
    )
    assert results
    assert any("deduplication" in r.chunk.text.lower() or "data cleaning" in r.chunk.text.lower() for r in results)


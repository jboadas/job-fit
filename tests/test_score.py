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


def test_vanilla_js_is_covered_while_react_and_typescript_stay_gaps(tmp_path):
    profile = tmp_path / "profile"
    profile.mkdir()
    (profile / "profile.md").write_text(
        "## Skills\n\n- Frontend: vanilla JavaScript, HTML, CSS.\n",
        encoding="utf-8",
    )
    text = "Full-Stack Engineer. JavaScript, HTML5, CSS3, React and TypeScript."
    result = score_text(text, load_corpus(profile))
    by_req = {item.requirement: item.status for item in result.evidence}
    assert by_req["JavaScript"] == "covered"
    assert by_req["HTML"] == "covered"
    assert by_req["CSS"] == "covered"
    assert by_req["React"] == "gap"
    assert by_req["TypeScript"] == "gap"


def test_async_role_scores_higher_than_client_facing_verbal_role():
    corpus = load_corpus(ROOT)
    async_job = (
        "Senior Python engineer. FastAPI, PostgreSQL, Linux, Docker, remote worldwide. "
        "Async-first team, written communication, take-home test."
    )
    sync_job = (
        "Senior Python Solution Engineer. FastAPI, PostgreSQL, Linux, Docker, remote worldwide. "
        "Customer-facing with strong written and verbal communication."
    )
    async_res = score_text(async_job, corpus)
    sync_res = score_text(sync_job, corpus)
    assert async_res.score > sync_res.score
    assert async_res.verdict == "APPLY"
    assert sync_res.verdict == "MAYBE"


def test_video_screen_penalizes_score_and_caps_apply_at_maybe():
    corpus = load_corpus(ROOT)
    base_job = (
        "Senior Python engineer. FastAPI, PostgreSQL, Linux, remote worldwide, "
        "AWS Lambda, Docker, async-first team."
    )
    video_job = base_job + " Record and upload a 5-minute facecam video."
    base_res = score_text(base_job, corpus)
    video_res = score_text(video_job, corpus)
    assert base_res.verdict == "APPLY"
    assert base_res.score - video_res.score == 15
    assert video_res.verdict == "MAYBE"
    assert "video/facecam" in video_res.summary


def test_spanish_jobs_score_apply_maybe_and_blocked():
    corpus = load_corpus(ROOT)
    good_es = (
        "Ingeniero Senior Backend Python (FastAPI, PostgreSQL, Linux, Docker). "
        "Trabajo 100% remoto, cultura asíncrona, comunicación escrita, limpieza de datos y pruebas automatizadas."
    )
    oral_es = good_es + " Nivel de inglés B2 conversacional y demos en vivo."
    consultancy_es = good_es + " Somos una consultora de tecnología con outsourcing TI."
    good_res = score_text(good_es, corpus)
    oral_res = score_text(oral_es, corpus)
    cons_res = score_text(consultancy_es, corpus)
    assert good_res.verdict == "APPLY" and good_res.score >= 70
    assert oral_res.verdict == "MAYBE" and "verbal_english" in {g.name for g in oral_res.gaps}
    assert cons_res.verdict == "SKIP" and cons_res.score == 0


def test_portfolio_lab_evidence_covers_rabbitmq_and_testcontainers(tmp_path):
    profile = tmp_path / "profile"
    profile.mkdir()
    (profile / "profile.md").write_text(
        "## Portfolio evidence (labs, not production)\n\n"
        "- async-ingest-workers: FastAPI + RabbitMQ with aio-pika, retries, "
        "DLQ and idempotency; integration tests with Testcontainers.\n",
        encoding="utf-8",
    )
    text = "Senior Python engineer. RabbitMQ with aio-pika and Testcontainers."
    result = score_text(text, load_corpus(profile))
    by_req = {item.requirement: item.status for item in result.evidence}
    assert by_req["RabbitMQ"] == "covered"
    assert by_req["Testcontainers"] == "covered"




def test_portfolio_lab_evidence_covers_pgvector_and_hybrid_search(tmp_path):
    profile = tmp_path / "profile"
    profile.mkdir()
    (profile / "profile.md").write_text(
        "## Portfolio evidence (labs, not production)\n\n"
        "- hybrid-pgvector-search: FastAPI + SQLAlchemy 2.0 async + Alembic on "
        "PostgreSQL/pgvector; hybrid retrieval with Reciprocal Rank Fusion.\n",
        encoding="utf-8",
    )
    text = (
        "Python engineer. PostgreSQL with pgvector, SQLAlchemy, Alembic "
        "and hybrid search."
    )
    result = score_text(text, load_corpus(profile))
    by_req = {item.requirement: item.status for item in result.evidence}
    assert by_req["pgvector"] == "covered"
    assert by_req["SQLAlchemy"] == "covered"
    assert by_req["Alembic"] == "covered"
    assert by_req["hybrid search"] == "covered"


def test_portfolio_lab_evidence_covers_observability_stack(tmp_path):
    profile = tmp_path / "profile"
    profile.mkdir()
    (profile / "profile.md").write_text(
        "## Portfolio evidence (labs, not production)\n\n"
        "- otel-grafana-stack: FastAPI + OpenTelemetry routed through an OTel "
        "Collector to Tempo, Prometheus and Loki; Grafana dashboard as code.\n",
        encoding="utf-8",
    )
    text = "Observability engineer. OpenTelemetry, Prometheus, Grafana, Loki and distributed tracing."
    result = score_text(text, load_corpus(profile))
    by_req = {item.requirement: item.status for item in result.evidence}
    assert by_req["OpenTelemetry"] == "covered"
    assert by_req["Prometheus"] == "covered"
    assert by_req["Grafana"] == "covered"
    assert by_req["Loki"] == "covered"


def test_portfolio_lab_evidence_covers_helm_but_keeps_terraform_gap(tmp_path):
    profile = tmp_path / "profile"
    profile.mkdir()
    (profile / "profile.md").write_text(
        "## Portfolio evidence (labs, not production)\n\n"
        "- k8s-terraform-blueprint: Terraform against LocalStack, a kind "
        "(Kubernetes in Docker) cluster and a Helm chart for FastAPI, "
        "PostgreSQL and Redis.\n",
        encoding="utf-8",
    )
    text = "Platform engineer. Terraform, Helm, LocalStack and Kubernetes."
    result = score_text(text, load_corpus(profile))
    by_req = {item.requirement: item.status for item in result.evidence}
    assert by_req["Helm"] == "covered"
    assert by_req["LocalStack"] == "covered"
    # A lab is not production Terraform or Kubernetes; the gaps stay.
    assert by_req["Terraform"] == "gap"
    assert by_req["Kubernetes"] == "gap"


def test_portfolio_lab_evidence_covers_frontend_tooling_but_keeps_react_gap(tmp_path):
    profile = tmp_path / "profile"
    profile.mkdir()
    (profile / "profile.md").write_text(
        "## Portfolio evidence (labs, not production)\n\n"
        "- retrieval-console: React 19 + TypeScript + Vite console; "
        "Tailwind CSS, TanStack Query, Playwright E2E and Zod contracts.\n",
        encoding="utf-8",
    )
    text = "Frontend engineer. React, TypeScript, Vite, Tailwind, TanStack Query and Playwright."
    result = score_text(text, load_corpus(profile))
    by_req = {item.requirement: item.status for item in result.evidence}
    # A frontend lab does not turn React/TypeScript into production experience.
    assert by_req["React"] == "gap"
    assert by_req["TypeScript"] == "gap"
    assert by_req["Vite"] == "covered"
    assert by_req["Tailwind CSS"] == "covered"
    assert by_req["TanStack Query"] == "covered"
    assert by_req["Playwright"] == "covered"

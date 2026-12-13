from jobfit import rules


def test_us_only_is_a_blocker():
    text = "Senior Python Engineer. Remote, US only. W2."
    names = {blocker.name for blocker in rules.find_blockers(text)}
    assert "us_work_authorization" in names


def test_consultancy_is_a_blocker():
    text = "Our client is looking for a Python engineer. Staffing agency."
    names = {blocker.name for blocker in rules.find_blockers(text)}
    assert "consultancy_or_staffing" in names


def test_we_are_a_staffing_agency_is_a_blocker():
    text = "We are an outsourcing company building dedicated teams for clients."
    names = {blocker.name for blocker in rules.find_blockers(text)}
    assert "consultancy_or_staffing" in names


def test_asking_agencies_not_to_apply_is_not_a_blocker():
    text = (
        "Recruitment agencies, headhunters and outsourcing firms: please don't apply. "
        "Our clients are developers. We are a product company."
    )
    assert rules.find_blockers(text) == []


def test_no_relocation_is_not_a_blocker():
    text = "Remote worldwide. No relocation required."
    assert rules.find_blockers(text) == []


def test_strong_python_posting_scores_high():
    text = (
        "Senior Python engineer. FastAPI, PostgreSQL, Linux, remote worldwide, "
        "AWS Lambda, Docker, banking. Record linkage a plus."
    )
    total = sum(signal.weight for signal in rules.find_signals(text))
    assert total >= 70


def test_verbal_english_is_a_gap_not_a_blocker():
    text = "Senior Python engineer, remote. Fluent verbal English required."
    names = {gap.name for gap in rules.find_gaps(text)}
    assert "verbal_english" in names
    assert rules.find_blockers(text) == []


def test_fluent_in_asyncio_is_not_an_english_gap():
    text = "Senior Python engineer. You are fluent in asyncio and care about API design."
    names = {gap.name for gap in rules.find_gaps(text)}
    assert "verbal_english" not in names


def test_english_fluency_is_a_gap():
    text = "Senior Python engineer. English fluency is required for this remote role."
    names = {gap.name for gap in rules.find_gaps(text)}
    assert "verbal_english" in names


def test_province_residency_is_a_blocker():
    text = (
        "This remote role is open only to candidates residing in Alberta, "
        "British Columbia, Manitoba, Ontario or Quebec."
    )
    names = {blocker.name for blocker in rules.find_blockers(text)}
    assert "residency_restriction" in names


def test_degree_requirement_is_a_blocker():
    text = (
        "Required Qualifications: BS or MS in Computer Science, Engineering, "
        "or related technical field."
    )
    names = {blocker.name for blocker in rules.find_blockers(text)}
    assert "degree_required" in names


def test_degree_preferred_is_not_a_blocker():
    text = "Bachelor's degree in Computer Science preferred."
    assert rules.find_blockers(text) == []


def test_degree_or_equivalent_experience_is_not_a_blocker():
    text = "Degree in Computer Science or equivalent experience."
    assert rules.find_blockers(text) == []


def test_no_degree_required_is_not_a_blocker():
    text = "No degree required. Python, PostgreSQL and Linux."
    assert rules.find_blockers(text) == []


def test_must_hold_a_masters_degree_is_a_blocker():
    text = "You must hold a master's degree in a technical field."
    names = {blocker.name for blocker in rules.find_blockers(text)}
    assert "degree_required" in names


def test_degree_or_compelling_narrative_is_not_a_blocker():
    text = (
        "Undergraduate degree in a technical subject or a compelling narrative "
        "about your alternative chosen path."
    )
    assert rules.find_blockers(text) == []


def test_bs_or_ms_in_computer_science_is_still_a_blocker():
    text = "BS or MS in Computer Science."
    names = {blocker.name for blocker in rules.find_blockers(text)}
    assert "degree_required" in names


def test_bachelor_of_science_is_a_blocker():
    text = "Bachelors degree in Computer Science or Bachelor of Science in Engineering."
    names = {blocker.name for blocker in rules.find_blockers(text)}
    assert "degree_required" in names


def test_years_as_data_scientist_is_a_blocker():
    text = "5+ years of experience working as a Data Scientist."
    names = {blocker.name for blocker in rules.find_blockers(text)}
    assert "role_experience" in names


def test_years_in_data_science_is_a_blocker():
    text = "5+ years of experience in data science."
    names = {blocker.name for blocker in rules.find_blockers(text)}
    assert "role_experience" in names


def test_years_as_backend_engineer_is_not_a_blocker():
    text = "5+ years of experience as a Backend Engineer."
    assert rules.find_blockers(text) == []


def test_years_as_data_scientist_or_equivalent_is_not_a_blocker():
    text = "5+ years of experience as a Data Scientist or equivalent experience."
    assert rules.find_blockers(text) == []


def test_years_without_a_role_is_not_a_blocker():
    text = "5+ years of experience with Python and PostgreSQL."
    assert rules.find_blockers(text) == []


def test_data_science_stack_is_reported_as_gaps():
    text = "Snowflake, dbt, A/B testing, Bayesian statistics and predictive models."
    names = {gap.name for gap in rules.find_gaps(text)}
    assert {
        "snowflake",
        "dbt",
        "ab_testing",
        "bayesian",
        "statistics",
        "predictive_modeling",
    } <= names


def test_vanilla_javascript_is_a_signal_without_matching_java():
    js_signals = {s.name for s in rules.find_signals("Python, vanilla JavaScript, HTML5, CSS3.")}
    java_signals = {s.name for s in rules.find_signals("Senior Java and PostgreSQL engineer.")}
    assert "frontend_js" in js_signals
    assert "frontend_js" not in java_signals


def test_years_as_frontend_engineer_is_not_blocked_and_react_ts_remain_gaps():
    text = "5+ years of experience as a Frontend Engineer with React and TypeScript."
    assert rules.find_blockers(text) == []
    gap_names = {gap.name for gap in rules.find_gaps(text)}
    assert {"react", "typescript"} <= gap_names


def test_async_first_rewards_async_culture_not_asynchronous_apis():
    async_culture = {s.name for s in rules.find_signals("Async-first team, written communication, take-home exercise.")}
    api_only = {s.name for s in rules.find_signals("Build asynchronous APIs with FastAPI and asyncio.")}
    assert "async_first" in async_culture
    assert "async_first" not in api_only


def test_verbal_communication_and_client_facing_sync_gaps():
    text = "Solution Engineer. Customer-facing role with strong written and verbal communication skills."
    gap_names = {gap.name for gap in rules.find_gaps(text)}
    assert {"verbal_english", "client_facing_sync"} <= gap_names


def test_video_screen_detects_loom_facecam_and_recorded_video():
    evaboot_like = "Record and upload a video: facecam + screensharing, unedited, 5 minutes."
    loom_like = "Please send a 2-minute Loom video intro with your application."
    assert "video_screen" in {g.name for g in rules.find_gaps(evaboot_like)}
    assert "video_screen" in {g.name for g in rules.find_gaps(loom_like)}


def test_video_product_work_and_negated_video_are_not_penalized():
    product_work = "Build pipelines for short-form videos and video streaming using FFmpeg."
    negated = "Async written process: no video introduction required."
    assert "video_screen" not in {g.name for g in rules.find_gaps(product_work)}
    assert "video_screen" not in {g.name for g in rules.find_gaps(negated)}


def test_spanish_degree_and_equivalent_softener():
    strict_text = "Formación en Ingeniería en Informática o carrera afín."
    soft_text = "Formación en Ingeniería Informática o experiencia equivalente en producción."
    assert "degree_required" in {b.name for b in rules.find_blockers(strict_text)}
    assert "degree_required" not in {b.name for b in rules.find_blockers(soft_text)}


def test_spanish_consultancy_residency_and_good_practices_precision():
    consultancy = "Somos una consultora de tecnología con proyectos de outsourcing TI."
    spain_remote = "Trabajo 100% remoto desde España. Imprescindible residir en España."
    good_practices = "Buscamos Senior Python Backend. Aplicamos buenas prácticas de desarrollo y sin trabajo presencial."
    assert "consultancy_or_staffing" in {b.name for b in rules.find_blockers(consultancy)}
    assert "eu_uk_ca_work_authorization" in {b.name for b in rules.find_blockers(spain_remote)}
    assert rules.find_blockers(good_practices) == []


def test_spanish_verbal_english_async_and_data_quality_rules():
    conversational = "Inglés conversacional B2 o superior indispensable. Reuniones diarias."
    reading_only = "Buen manejo de inglés, sobre todo en lectura de documentación técnica."
    async_spanish = "Trabajo asíncrono, comunicación escrita, limpieza de datos y pruebas automatizadas."
    assert {"verbal_english", "client_facing_sync"} <= {g.name for g in rules.find_gaps(conversational)}
    assert "verbal_english" not in {g.name for g in rules.find_gaps(reading_only)}
    assert {"async_first", "data_quality", "docker_ci"} <= {
        s.name for s in rules.find_signals(async_spanish)
    }


def test_dotnet_slash_separator_and_cefr_verbal_vs_written_english():
    stack_gaps = {g.name for g in rules.find_gaps("Angular, C#/.NET, and Python.")}
    cefr_verbal = {g.name for g in rules.find_gaps("Advanced English proficiency (CEFR C1 or higher).")}
    written_only = {g.name for g in rules.find_gaps("Very strong written English (C1 or C2). We write things down.")}
    assert "dotnet" in stack_gaps
    assert "verbal_english" in cefr_verbal
    assert "verbal_english" not in written_only


def test_rabbitmq_and_testcontainers_are_recognized_requirements():
    text = "Senior Python engineer. RabbitMQ with aio-pika and Testcontainers."
    assert {"RabbitMQ", "Testcontainers"} <= set(rules.detect_requirements(text))




def test_pgvector_sqlalchemy_alembic_and_hybrid_search_are_requirements():
    text = "PostgreSQL with pgvector, SQLAlchemy 2.0, Alembic and hybrid search."
    assert {"pgvector", "SQLAlchemy", "Alembic", "hybrid search"} <= set(
        rules.detect_requirements(text)
    )


def test_hybrid_search_is_not_an_onsite_blocker():
    english = "Build hybrid search and hybrid retrieval with Reciprocal Rank Fusion."
    spanish = "Búsqueda híbrida con pgvector y recuperación híbrida."
    onsite = "This is a hybrid role: three days onsite in Madrid."
    assert "hybrid_or_onsite" not in {b.name for b in rules.find_blockers(english)}
    assert "hybrid_or_onsite" not in {b.name for b in rules.find_blockers(spanish)}
    assert "hybrid_or_onsite" in {b.name for b in rules.find_blockers(onsite)}


def test_opentelemetry_grafana_and_tracing_are_requirements():
    text = "OpenTelemetry, Prometheus, Grafana, Loki and distributed tracing."
    assert {"OpenTelemetry", "Prometheus", "Grafana", "Loki", "distributed tracing"} <= set(
        rules.detect_requirements(text)
    )


def test_helm_and_localstack_are_recognized_requirements():
    text = "Terraform, Helm, LocalStack, Kubernetes and Docker."
    assert {"Terraform", "Helm", "LocalStack", "Kubernetes"} <= set(
        rules.detect_requirements(text)
    )


def test_frontend_requirements_are_recognized():
    text = "React, TypeScript, Vite, Tailwind CSS, TanStack Query and Playwright."
    assert {"React", "TypeScript", "Vite", "Tailwind CSS", "TanStack Query", "Playwright"} <= set(
        rules.detect_requirements(text)
    )

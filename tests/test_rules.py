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

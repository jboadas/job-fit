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

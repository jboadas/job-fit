# jobfit

Score a job posting against a **verified** profile. Deterministic, offline,
auditable, and honest about gaps.

Most "AI job matcher" tools ask a model to decide whether you fit. That is
backwards: the model does not know your history, and it will happily invent it.
`jobfit` flips the order:

1. Your profile is a small Markdown corpus of facts you can defend.
2. Rules detect hard blockers and weighted signals in the posting.
3. BM25 retrieves the exact profile line that supports each requirement.
4. The score is arithmetic. The evidence is quoted, not generated.
5. An optional LLM may write prose **after** the score, from that evidence
   only. It cannot change the number.

The result is a score you can argue with, and a list of gaps you can fix or
avoid.

In RAG terms: retrieval runs over your own profile, the score is computed
deterministically from the retrieved evidence, and generation is optional and
constrained to that evidence.

## Install

```bash
python3 -m venv .venv
.venv/bin/pip install -e .
```

Python 3.10+. No runtime dependencies.

## Score a posting

From a URL:

```bash
jobfit score --url https://example.com/jobs/senior-python
```

The URL extractor prefers the page's `<article>` or `<main>` content and drops
navigation, headers and footers, so a location menu entry cannot become a false
on-site blocker. If the description is rendered by JavaScript, paste it into a
file instead.

From a file or stdin:

```bash
jobfit score --file posting.txt
cat posting.txt | jobfit score
```

Machine-readable output:

```bash
jobfit score --file posting.txt --json
```

Write a report:

```bash
jobfit score --file posting.txt --out report.md
```

By default the profile is read from `./profile/`. Point it elsewhere with
`--profile` or `JOBFIT_PROFILE`.

## The profile

The profile is plain Markdown. Every bullet and paragraph becomes a retrieval
chunk. Only **positive, verifiable evidence** belongs there. Gaps are declared
in code, so the retriever cannot mistake "not used" for proof.

```
profile/
├── profile.md      # summary, preferences, skills
├── experience.md   # jobs and bullets
└── projects.md     # public work
```

A bullet is enough:

```markdown
- Built Python crawlers and data-cleaning pipelines for scraped SEO data,
  normalising and deduplicating URLs across 747 URLs and a 27,377-edge graph.
```

`profile.example/` is a complete, fictional example. Copy it to `profile/` and
replace it with your own facts.

## Output

```markdown
# Job fit — Senior Back End Python Engineer

**70/100 · MAYBE**

MAYBE (70/100). Strengths: python_backend, data_quality, remote_async.
Gaps: verbal_english, terraform, kubernetes, graphql. Spoken English is still
in progress, so APPLY is capped at MAYBE.
```

Then four tables: blockers, signals, gaps, and evidence. The evidence table
cites the profile file, section and exact line for each requirement, so every
match can be checked.

## How the score works

| Part | Effect |
|---|---|
| Hard blocker | Score forced to 0, verdict `SKIP` |
| Signal | Adds its weight (Python backend +22, data quality +18, remote +12, ...) |
| Gap | Subtracts its weight (Terraform -5, Kubernetes -4, ...) |
| `verbal_english` / `video_screen` | Caps `APPLY` at `MAYBE` |
| Verdict | `APPLY` at 70+, `MAYBE` at 45+, otherwise `SKIP` |

Hard blockers are things that make a posting impossible, not merely hard:
talent intermediaries, US/Canada/UK/EU residency or work permits, hybrid or
on-site work, relocation, junior or internship roles, explicit degree
requirements (`BS/MS in`, `bachelor's degree required`), and years in a role the
profile cannot claim (`5+ years as a Data Scientist`, `2+ years as a Product
Manager`). A posting that offers an alternative in writing (`or equivalent
experience`, `or a compelling narrative`) is not blocked.

Gaps are things you do not have and should not claim: Terraform, Kubernetes,
RDS/Aurora, Polars, GraphQL, Elixir, Rust, React, TypeScript, Go, PHP, .NET,
Scala, Salesforce, Snowflake, dbt, A/B testing, Bayesian statistics,
forecasting, predictive modelling, strict TDD, spoken English fluency, and
recorded video/facecam screens. They reduce the score but do not silently
disqualify a posting.

All rules live in `src/jobfit/rules.py`. They are regexes on purpose: short,
readable, and easy to correct when they are wrong.

## Optional LLM explanation

The score never depends on a model. If you want a short rationale, point the
tool at any OpenAI-compatible endpoint:

```bash
export JOBFIT_LLM_BASE_URL=http://localhost:11434/v1
export JOBFIT_LLM_MODEL=llama3.1
export JOBFIT_LLM_API_KEY=          # optional for local servers

jobfit score --file posting.txt --llm
```

The prompt contains only the rule result and the retrieved evidence, and tells
the model not to change the score or invent experience. If the call fails, the
report is still produced without it.

## Tests

```bash
.venv/bin/python -m pytest -q
```

The suite covers blockers, negation ("no relocation required" is not a
blocker), signal weights, gap reporting, the spoken-English cap, retrieval, and
the CLI.

## Limitations

- **Lexical, not semantic.** BM25 matches terms. A posting that says "data
  wrangling" will not match "data cleaning" unless you add the synonym in
  `retrieve.py`.
- **The profile is the ceiling.** If a fact is not in the profile, the tool
  reports a gap. That is the point, but it means keeping the corpus current.
- **Rules are opinions.** Weights encode a job-search strategy, not an objective
  truth. Edit them.
- **It does not apply.** Forms, logins, CAPTCHAs and legal consent still need a
  human.

## License

MIT.

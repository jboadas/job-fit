"""Deterministic rules: hard blockers, weighted signals and known gaps.

The rules are intentionally boring and auditable. They never claim experience:
they only detect what the posting asks for and compare it with the profile.
"""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Blocker:
    name: str
    evidence: str


@dataclass(frozen=True)
class Signal:
    name: str
    weight: int
    evidence: str


@dataclass(frozen=True)
class Gap:
    name: str
    weight: int
    evidence: str


# An explicit degree requirement is a hard discard: the profile has university
# studies but no degree and never claims one. "Preferred", "a plus" and
# "or equivalent experience" are not requirements.
DEGREE_REQUIREMENT = re.compile(
    r"""
    (?:
        \b(?:bs|b\.s\.|bsc|b\.sc\.|bachelor'?s?)\s*(?:or|/|,)\s*
        (?:ms|m\.s\.|msc|m\.sc\.|master'?s?)?\s*(?:degree\s+)?in\b
      | \b(?:bs|b\.s\.|bsc|ms|m\.s\.|msc|phd|ph\.d\.)\s+(?:degree\s+)?in\s+
        (?:computer|computing|engineering|science|software|mathematics|math|
           statistics|physics|related|technical|information)\b
      | \b(?:bachelor'?s?|master'?s?)\s+degree\s+in\b
      | \b(?:bachelor|master)\s+of\s+(?:science|arts|engineering)\b
      | \b(?:bachelor'?s?|master'?s?|undergraduate|advanced|university|college|
           four[- ]year|4[- ]year)\s+degree\b
      | \bdegree\s+(?:is\s+)?(?:required|mandatory)\b
      | \b(?:must|required\s+to)\s+(?:have|hold|possess)\s+(?:a|an)\s+
        [^.]{0,40}?\bdegree\b
      | \brequires?\s+(?:a|an)\s+[^.]{0,40}?\bdegree\b
      | \bt[ií]tulo\s+(?:universitario|profesional|superior|en\s+
        (?:ingenier[ií]a|inform[aá]tica|computaci[oó]n|sistemas|software))\b
      | \b(?:titulaci[oó]n|licenciatura|diplomatura|maestr[ií]a)\s+
        (?:universitaria?|en\s+(?:ingenier[ií]a|inform[aá]tica|computaci[oó]n|sistemas|software|matem[aá]ticas))\b
      | \b(?:grado|educaci[oó]n)\s+universitari[oa]\b
      | \bestudios\s+(?:universitarios|superiores|completos|concluidos|finalizados)\b
      | \b(?:formaci[oó]n(?:\s+profesional|\s+acad[eé]mica|\s+universitaria)?
        (?:\s+de\s+al\s+menos\s+\d+\s+semestres)?|estudios|egresad[oa]s?|graduad[oa]s?|titulad[oa]s?)
        \s*(?::|\bde|\ben)\s*(?:[^.\n]{0,35}\b)?
        (?:ingenier[ií]a|licenciatura|inform[aá]tica|computaci[oó]n|sistemas)\b
      | \bingenier[ií]a\s+(?:civil\s+)?en\s+
        (?:inform[aá]tica|computaci[oó]n|sistemas|software)\s*
        (?:o\s+(?:carrera|disciplina)s?\s+afin(?:es)?|o\s+similar)\b
      | \b(?:requisito|excluyente|obligatorio|imprescindible)\b[^.\n]{0,40}\bt[ií]tulo\b
    )
    """,
    re.I | re.X,
)
REQUIREMENT_SOFTENER = re.compile(
    r"\b(or equivalent|equivalent experience|preferred|a plus|nice to have|"
    r"not required|no degree|desirable|"
    r"or\s+(?:a\s+|an\s+)?(?:equivalent|comparable|similar|compelling|alternative|"
    r"demonstrable|practical|relevant|strong|other)|"
    r"o\s+(?:experiencia|formaci[oó]n)\s+equivalente|experiencia\s+equivalente|"
    r"deseable|valorable|se\s+valora(?:r[aá])?|es\s+un\s+plus|como\s+plus|"
    r"opcional(?:es)?|marcar[aá]\s+la\s+diferencia|"
    r"no\s+(?:es\s+)?(?:necesario|obligatorio|excluyente)|sin\s+t[ií]tulo)\b",
    re.I,
)

# Role families the profile cannot claim: 20+ years as a backend/data/Linux
# engineer, never as a scientist, PM or QA. Only a role named after an
# explicit "N+ years as a ..." requirement is blocked; an unknown family is
# left alone so a new title does not become a silent discard.
UNCOVERED_ROLES = (
    r"(?:data\s+scien\w*|applied\s+scientist|research\s+scientist|"
    r"cient[ií]fic[oa]\s+de\s+datos|"
    r"(?:machine[- ]learning|ml)\s+engineer|ingenier[oa]\s+de\s+(?:machine\s+learning|ml)|"
    r"mobile\s+(?:engineer|developer)|desarrollador(?:a)?\s+m[oó]vil|"
    r"ios\s+(?:engineer|developer)|android\s+(?:engineer|developer)|"
    r"qa\s+(?:engineer|analyst)|ingenier[oa]\s+(?:de\s+)?qa|"
    r"test\s+engineer|product\s+manager|sales\s+engineer)"
)
YEARS_IN_UNCOVERED_ROLE = re.compile(
    rf"\b\d{{1,2}}\s*\+?\s*(?:years?|yrs?)\b[^.]{{0,80}}?"
    rf"\b(?:as|working\s+as|of\s+experience\s+(?:as|in)|experience\s+(?:as|in))\s+"
    rf"(?:a|an|our)?\s*{UNCOVERED_ROLES}\b|"
    rf"\b(?:al\s+menos|m[ií]nimo)?\s*\d{{1,2}}\s*\+?\s*a[ñn]os?\b[^.]{{0,80}}?"
    rf"\b(?:como|trabajando\s+como|desempe[ñn][aá]ndose\s+como|de\s+experiencia\s+(?:como|en))\s+"
    rf"(?:un[oa]?\s+)?{UNCOVERED_ROLES}\b",
    re.I,
)

# (name, pattern)
BLOCKERS: list[tuple[str, re.Pattern[str]]] = [
    (
        "consultancy_or_staffing",
        re.compile(
            r"\b(for our client|our client is|our client,|on behalf of our client|"
            r"staffing agency|talent network|recruitment agency|"
            r"dedicated teams?|nearshore|offshore|"
            r"we are (an? )?(outsourcing|staffing|consultancy|recruitment|headhunting)|"
            r"we're (an? )?(outsourcing|staffing|consultancy|recruitment|headhunting)|"
            r"somos una (empresa de )?(consultora|consultor[ií]a|outsourcing|staffing|"
            r"selecci[oó]n|headhunting|reclutamiento)|"
            r"es una consultora|consultora (?:de |experta en |tecnol[oó]gica|inform[aá]tica|ti\b|it\b|digital)|"
            r"outsourcing (?:ti|it|de talento|tecnol[oó]gico)|modalidad outsourcing|"
            r"staff augmentation|bodyshopping|f[aá]brica de software|software factory|"
            r"reclutamiento de talento|acompa[ñn]amos a nuestros clientes con outsourcing|"
            r"para (?:un|nuestro|importante) cliente|para clientes (?:de|en|externos)|"
            r"asignad[oa] a (?:un )?cliente|contraparte t[eé]cnica del proyecto|"
            r"connects? projects? with (?:elite )?tech teams|"
            r"managing all administrative tasks,?\s+including hiring)\b",
            re.I,
        ),
    ),
    (
        "us_work_authorization",
        re.compile(
            r"\b(us only|u\.s\. only|w-?2|must be authorized to work in|"
            r"authorized to work in the (us|united states)|"
            r"must be based in the (us|united states)|"
            r"citizenship required|security clearance|green card|"
            r"visa de trabajo en (?:estados unidos|ee\.?\s*uu\.?)|"
            r"autorizaci[oó]n (?:de trabajo|para trabajar) en (?:estados unidos|ee\.?\s*uu\.?)|"
            r"residen(?:te|cia) (?:en|de) (?:estados unidos|ee\.?\s*uu\.?)|"
            r"solo (?:estados unidos|ee\.?\s*uu\.?))\b",
            re.I,
        ),
    ),
    (
        "eu_uk_ca_work_authorization",
        re.compile(
            r"\b(must be based in (canada|the uk|united kingdom|europe|the eu)|"
            r"eu work permit|right to work in the (uk|eu)|canadian work permit|"
            r"(?:permiso|autorizaci[oó]n) (?:de trabajo|laboral|para trabajar) en "
            r"(?:espa[ñn]a|europa|la ue|uni[oó]n europea|reino unido|canad[aá])|"
            r"derecho a trabajar en (?:espa[ñn]a|europa|la ue|reino unido)|"
            r"(?:100%\s+)?remot[oa] (?:en|desde) espa[ñn]a|"
            r"residentes? en espa[ñn]a|"
            r"imprescindible residir en (?:espa[ñn]a|europa|canad[aá]))\b",
            re.I,
        ),
    ),
    (
        "residency_restriction",
        re.compile(
            r"\b(open only to (candidates|applicants) (residing|based) in|"
            r"must (be )?(residing|based|reside) in (the )?(us|united states|canada|uk|"
            r"united kingdom|europe|eu|alberta|british columbia|manitoba|"
            r"new brunswick|newfoundland|nova scotia|ontario|prince edward island|"
            r"saskatchewan|quebec)|"
            r"solo (?:para )?residentes en|"
            r"abiert[oa] (?:solo|[uú]nicamente) a (?:candidatos |personas )?(?:residentes|ubicad[oa]s) en|"
            r"(?:debe|imprescindible|requisito) (?:residir|vivir|estar ubicad[oa]) en)\b",
            re.I,
        ),
    ),
    (
        "hybrid_or_onsite",
        re.compile(
            r"\b(hybrid(?!\s+(?:cloud|search|retrieval|rank|fusion|b[uú]squeda|recuperaci[oó]n))|"
            r"on-?site|in-?office|relocat\w*|"
            r"(?<!b[uú]squeda )(?<!b[uú]squedas )(?<!recuperaci[oó]n )"
            r"h[ií]brid[oa]s?(?!\s+(?:search|retrieval|rank|fusion))|"
            r"trabajo presencial|modalidad presencial|100% presencial|"
            r"asistencia (?:a|en) oficina|oficina y home office|"
            r"\d+\s+d[ií]as? (?:a la semana )?(?:en oficina|presencial(?:es)?)|"
            r"relocalizaci[oó]n|reubicaci[oó]n|"
            r"(?:40|50|60|70|80)%\s+remot[oa])\b",
            re.I,
        ),
    ),
    (
        "junior",
        re.compile(
            r"\b(junior|intern|internship|entry[- ]level|graduate|"
            r"trainee|becari[oa]|pasant[ií]a|practicante|"
            r"en pr[aá]cticas|pr[aá]cticas (?:profesionales|universitarias|de grado|remuneradas)|"
            r"reci[eé]n graduad[oa]|sin experiencia previa)\b",
            re.I,
        ),
    ),
]

# (name, weight, pattern)
SIGNALS: list[tuple[str, int, re.Pattern[str]]] = [
    (
        "python_backend",
        22,
        re.compile(r"\b(python|fastapi|django|flask|asyncio)\b", re.I),
    ),
    (
        "data_quality",
        18,
        re.compile(
            r"\b(dedup\w*|deduplicaci[oó]n|record linkage|entity resolution|"
            r"resoluci[oó]n de entidades|data cleaning|limpieza de datos|"
            r"data quality|calidad de datos|ocr|etl|data pipelines?|pipelines? de datos|"
            r"ingesta de datos|procesamiento de datos)\b",
            re.I,
        ),
    ),
    ("postgres", 10, re.compile(r"\b(postgres(?:ql)?|psql)\b", re.I)),
    ("linux", 7, re.compile(r"\b(linux|debian|ubuntu|suse|bash)\b", re.I)),
    (
        "remote_async",
        12,
        re.compile(
            r"\b(remote|remot[oa]s?|teletrabajo|trabajo desde casa|"
            r"worldwide|anywhere|cualquier parte del mundo|cualquier pa[ií]s|"
            r"en todo el mundo|async\w*|as[ií]ncron[oa]\w*|"
            r"distributed team|equipo distribuido)\b",
            re.I,
        ),
    ),
    (
        "aws_app",
        8,
        re.compile(r"\b(aws|boto3|dynamodb|lambda|s3|iam|serverless)\b", re.I),
    ),
    (
        "docker_ci",
        5,
        re.compile(
            r"\b(docker|ci/cd|github actions|pytest|"
            r"pruebas automatizadas|pruebas unitarias|integraci[oó]n continua)\b",
            re.I,
        ),
    ),
    (
        "domain",
        5,
        re.compile(
            r"\b(bank\w*|banc[oa]s?|bancari[oa]s?|aviation|aviaci[oó]n|"
            r"airline\w*|aerol[ií]nea\w*|payments?|pagos?|fintech|financial|financier[oa]s?)\b",
            re.I,
        ),
    ),
    (
        "seniority",
        8,
        re.compile(
            r"\b(senior|staff|principal|lead|l[ií]der t[eé]cnico|arquitect[oa]|"
            r"5\+ years|7\+ years|8\+ years|(?:5|6|7|8|9|\d{2})\+?\s*a[ñn]os?)\b",
            re.I,
        ),
    ),
    (
        "agentic",
        5,
        re.compile(
            r"\b(llms?|modelos de lenguaje|agentic|agents?|"
            r"agentes?(?:\s+(?:de\s+)?ia|\s+inteligentes)?|multiagente|"
            r"orchestration|orquestaci[oó]n|rag|ia generativa)\b",
            re.I,
        ),
    ),
    (
        "frontend_js",
        6,
        re.compile(r"\b(javascript|vanilla\s+js|html5?|css3?)\b", re.I),
    ),
    (
        "async_first",
        8,
        re.compile(
            r"\b(async[- ]first|asynchronous\s+(?:team|culture|work\w*|communication|environment|company|remote)|"
            r"work\s+asynchronously|async\s+(?:team|culture|work\w*|communication|environment|workflow)|"
            r"written[- ]first|writing[- ]heavy|written\s+communication|"
            r"(?:minimal|few|no)\s+meetings?|take[- ]home|work\s+sample|"
            r"trabajo as[ií]ncrono|cultura as[ií]ncrona|equipo as[ií]ncrono|"
            r"comunicaci[oó]n escrita|documentaci[oó]n escrita|"
            r"sin reuniones innecesarias|pocas reuniones|"
            r"prueba t[eé]cnica(?:\s+as[ií]ncrona)?)\b",
            re.I,
        ),
    ),
]

# (name, weight, pattern)
GAPS: list[tuple[str, int, re.Pattern[str]]] = [
    (
        "verbal_english",
        8,
        re.compile(
            r"\b(fluent|fluency)\s+(in\s+)?(spoken\s+|written\s+|verbal\s+)?english\b|"
            r"\benglish\s+(fluency|fluent)\b|"
            r"\b(verbal|spoken)\s+english\b|"
            r"\bfluent\s+(spoken|verbal)\s+english\b|"
            r"\b(?:advanced|c1|c2)\s+english\s+proficiency\b|"
            r"\bcefr\s+(?:b2|c1|c2)\b|"
            r"\benglish\s*,\s*(?:both\s+)?(?:written\s+and\s+spoken|spoken\s+and\s+written)\b|"
            r"\b(?:strong|excellent|fluent|proficient|exceptional|great)\s+"
            r"(?:written\s+and\s+)?(?:verbal|spoken)\s+(?:and\s+written\s+)?communication\b|"
            r"\b(?:verbal|spoken)\s+and\s+written\s+(?:english|communication)\b|"
            r"\bwritten\s+and\s+(?:verbal|spoken)\s+(?:english|communication)\b|"
            r"\bingl[eé]s\s+(?:conversacional|hablado|oral|fluido|avanzado|biling[üu]e)\b|"
            r"\bfluidez\s+(?:oral\s+|hablada\s+)?(?:en\s+)?ingl[eé]s\b|"
            r"\bnivel\s+(?:de\s+)?ingl[eé]s\s+(?:alto|avanzado|fluido|conversacional|biling[üu]e|nativo|b2|c1|c2)\b|"
            r"\bingl[eé]s\s+(?:b2|c1|c2)\b|"
            r"\b(?:excelente|alto)\s+nivel\s+de\s+ingl[eé]s\s+y\s+habilidades\s+de\s+comunicaci[oó]n\b|"
            r"\b(?:entrevista|entrevistas|reuniones|demos?|dailies?)\s+(?:final\s+)?(?:es\s+)?(?:en\s+)?ingl[eé]s\b|"
            r"\bcomunicaci[oó]n\s+verbal\b",
            re.I,
        ),
    ),
    (
        "client_facing_sync",
        8,
        re.compile(
            r"\b(customer[- ]facing|client[- ]facing|solutions?\s+engineer|"
            r"forward[- ]deployed|sales\s+calls?|live\s+demos?|"
            r"stakeholder\s+presentations?|daily\s+stand[- ]?ups?|"
            r"synchronous\s+communication|"
            r"(?:trato|contacto|interacci[oó]n)\s+(?:direct[oa]\s+)?con\s+clientes?|"
            r"(?:presentaciones?|reuniones?)\s+(?:ejecutivas\s+|a\s+|con\s+)clientes?|"
            r"reuniones?\s+diarias?|demos?\s+en\s+(?:vivo|directo)|"
            r"atenci[oó]n\s+al\s+cliente|comunicaci[oó]n\s+s[ií]ncrona)\b",
            re.I,
        ),
    ),
    (
        "video_screen",
        15,
        re.compile(
            r"\b(?:(?:record|upload|submit|send|attach|include)\s+"
            r"(?:a\s+|an\s+)?(?:[\w'-]+\s+){0,3}(?:video|loom)|"
            r"(?:video|loom)\s+(?:intro(?:duction)?|pitch|response|"
            r"application|resume|cv|submission)|"
            r"(?:intro(?:ductory)?|one[- ]way|pre[- ]recorded|"
            r"self[- ]recorded|async(?:hronous)?)\s+video|"
            r"facecam|loom\.com|hirevue|spark\s*hire|vidyard|willo|"
            r"(?:graba(?:r)?|subir|enviar|adjuntar)\s+(?:un\s+)?video|"
            r"video\s+(?:introductorio|de\s+presentaci[oó]n|cv|curr[ií]culum)|"
            r"entrevista\s+(?:en\s+|por\s+)?video\s+(?:grabada|pregrabada|as[ií]ncrona))\b",
            re.I,
        ),
    ),
    (
        "us_company_experience",
        10,
        re.compile(
            r"\b((us|u\.s\.)[- ]based|american) (company|employer)|"
            r"experience (?:working )?(?:at|in|with) (?:a )?(us|u\.s\.)\b",
            re.I,
        ),
    ),
    ("snowflake", 3, re.compile(r"\bsnowflake\b", re.I)),
    ("dbt", 3, re.compile(r"\bdbt\b", re.I)),
    (
        "ab_testing",
        4,
        re.compile(r"\b(?:a/b test(?:s|ing)?|split test(?:s|ing)?|experimentation)\b", re.I),
    ),
    ("bayesian", 3, re.compile(r"\bbayesian\b", re.I)),
    (
        "predictive_modeling",
        5,
        re.compile(r"\b(?:predictive|descriptive) models?\b", re.I),
    ),
    ("forecasting", 4, re.compile(r"\bforecast\w*\b", re.I)),
    ("statistics", 4, re.compile(r"\bstatistic(?:s|al)\b", re.I)),
    ("terraform", 5, re.compile(r"\bterraform\b", re.I)),
    ("kubernetes", 4, re.compile(r"\b(kubernetes|k8s|eks)\b", re.I)),
    ("polars", 3, re.compile(r"\bpolars\b", re.I)),
    ("graphql", 3, re.compile(r"\bgraphql\b", re.I)),
    ("rds", 5, re.compile(r"\b(rds|aurora)\b", re.I)),
    ("strict_tdd", 3, re.compile(r"\b(tdd|test[- ]driven)\b", re.I)),
    ("elixir", 6, re.compile(r"\belixir\b", re.I)),
    ("rust", 5, re.compile(r"\brust\b", re.I)),
    ("react", 5, re.compile(r"\breact(?:\.js)?\b", re.I)),
    ("typescript", 4, re.compile(r"\btypescript\b", re.I)),
    ("golang", 5, re.compile(r"\bgolang\b", re.I)),
    ("php", 5, re.compile(r"\bphp\b", re.I)),
    ("dotnet", 4, re.compile(r"(?<![A-Za-z0-9_])(\.net|dotnet|c#)(?![A-Za-z0-9_])", re.I)),
    ("scala", 4, re.compile(r"\bscala\b", re.I)),
    ("salesforce", 4, re.compile(r"\bsalesforce\b", re.I)),
]

# Requirements worth citing evidence for. (name, pattern)
REQUIREMENTS: list[tuple[str, re.Pattern[str]]] = [
    ("Python", re.compile(r"\bpython\b", re.I)),
    ("FastAPI", re.compile(r"\bfastapi\b", re.I)),
    ("Django", re.compile(r"\bdjango\b", re.I)),
    ("Flask", re.compile(r"\bflask\b", re.I)),
    ("PostgreSQL", re.compile(r"\b(postgres(?:ql)?|psql)\b", re.I)),
    ("pgvector", re.compile(r"\bpgvector\b", re.I)),
    ("SQLAlchemy", re.compile(r"\bsqlalchemy\b", re.I)),
    ("Alembic", re.compile(r"\balembic\b", re.I)),
    ("hybrid search", re.compile(r"\b(hybrid (?:search|retrieval)|b[uú]squeda h[ií]brida|reciprocal rank fusion|rrf)\b", re.I)),
    ("Redis", re.compile(r"\bredis\b", re.I)),
    ("Linux", re.compile(r"\blinux\b", re.I)),
    ("Docker", re.compile(r"\bdocker\b", re.I)),
    ("AWS", re.compile(r"\baws\b", re.I)),
    ("boto3", re.compile(r"\bboto3\b", re.I)),
    ("DynamoDB", re.compile(r"\bdynamodb\b", re.I)),
    ("Lambda", re.compile(r"\blambda\b", re.I)),
    ("S3", re.compile(r"\bs3\b", re.I)),
    ("IAM", re.compile(r"\biam\b", re.I)),
    ("Ansible", re.compile(r"\bansible\b", re.I)),
    ("OpenTelemetry", re.compile(r"\b(open-?telemetry|otel)\b", re.I)),
    ("Prometheus", re.compile(r"\bprometheus\b", re.I)),
    ("Grafana", re.compile(r"\bgrafana\b", re.I)),
    ("Loki", re.compile(r"\bloki\b", re.I)),
    ("distributed tracing", re.compile(r"\b(distributed tracing|trazas distribuidas|tracing distribuido)\b", re.I)),
    ("RabbitMQ", re.compile(r"\b(rabbitmq|aio[- ]pika)\b", re.I)),
    ("Testcontainers", re.compile(r"\btestcontainers\b", re.I)),
    ("Kubernetes", re.compile(r"\b(kubernetes|k8s|eks)\b", re.I)),
    ("Terraform", re.compile(r"\bterraform\b", re.I)),
    ("Helm", re.compile(r"\bhelm\b", re.I)),
    ("LocalStack", re.compile(r"\blocalstack\b", re.I)),
    ("Polars", re.compile(r"\bpolars\b", re.I)),
    ("GraphQL", re.compile(r"\bgraphql\b", re.I)),
    ("record linkage", re.compile(r"\b(record linkage|entity resolution|dedup\w*|deduplicaci[oó]n|resoluci[oó]n de entidades)\b", re.I)),
    ("OCR", re.compile(r"\bocr\b", re.I)),
    ("data pipelines", re.compile(r"\b(etl|data pipelines?|pipelines? de datos|procesamiento de datos)\b", re.I)),
    ("LLM agents", re.compile(r"\b(llms?|agentic|agents?|agentes|orchestration|orquestaci[oó]n)\b", re.I)),
    ("RAG", re.compile(r"\b(rag|retrieval[- ]augmented)\b", re.I)),
    ("English fluency", re.compile(r"\b(fluent|verbal|spoken english|ingl[eé]s conversacional|ingl[eé]s fluido)\b", re.I)),
    ("banking", re.compile(r"\b(bank\w*|banca|bancari[oa]s?)\b", re.I)),
    ("aviation", re.compile(r"\b(aviation|aviaci[oó]n|airline\w*|aerol[ií]nea\w*)\b", re.I)),
    ("payments", re.compile(r"\b(payments?|pagos?)\b", re.I)),
    ("JavaScript", re.compile(r"\b(javascript|vanilla\s+js)\b", re.I)),
    ("HTML", re.compile(r"\bhtml5?\b", re.I)),
    ("CSS", re.compile(r"\bcss3?\b", re.I)),
    ("Elixir", re.compile(r"\belixir\b", re.I)),
    ("Rust", re.compile(r"\brust\b", re.I)),
    ("React", re.compile(r"\breact(?:\.js)?\b", re.I)),
    ("Vite", re.compile(r"\bvite\b", re.I)),
    ("Tailwind CSS", re.compile(r"\btailwind(?:\s*css)?\b", re.I)),
    ("TanStack Query", re.compile(r"\b(tanstack query|react query)\b", re.I)),
    ("Playwright", re.compile(r"\bplaywright\b", re.I)),
    ("TypeScript", re.compile(r"\btypescript\b", re.I)),
    ("Go", re.compile(r"\bgolang\b", re.I)),
    ("PHP", re.compile(r"\bphp\b", re.I)),
    (".NET", re.compile(r"(?<![A-Za-z0-9_])(\.net|dotnet|c#)(?![A-Za-z0-9_])", re.I)),
    ("Scala", re.compile(r"\bscala\b", re.I)),
    ("Salesforce", re.compile(r"\bsalesforce\b", re.I)),
]

REQUIREMENT_PATTERNS = dict(REQUIREMENTS)

NEGATION_RE = re.compile(
    r"\b(no|not|without|don't|doesn't|never|sin|nunca|ning[uú]n|ninguna|no requiere)\b",
    re.I,
)


def _negated(text: str, start: int) -> bool:
    return bool(NEGATION_RE.search(text[max(0, start - 25) : start]))


def _degree_blocker(text: str) -> Blocker | None:
    for match in DEGREE_REQUIREMENT.finditer(text):
        window = text[max(0, match.start() - 140) : match.end() + 140]
        if REQUIREMENT_SOFTENER.search(window):
            continue
        return Blocker("degree_required", match.group(0).strip())
    return None


def _role_experience_blocker(text: str) -> Blocker | None:
    for match in YEARS_IN_UNCOVERED_ROLE.finditer(text):
        window = text[max(0, match.start() - 140) : match.end() + 140]
        if REQUIREMENT_SOFTENER.search(window):
            continue
        return Blocker("role_experience", match.group(0).strip())
    return None


def find_blockers(text: str) -> list[Blocker]:
    found: list[Blocker] = []
    for name, pattern in BLOCKERS:
        for match in pattern.finditer(text):
            if name in {"hybrid_or_onsite", "junior"} and _negated(text, match.start()):
                continue
            found.append(Blocker(name, match.group(0).strip()))
            break
    degree = _degree_blocker(text)
    if degree:
        found.append(degree)
    role = _role_experience_blocker(text)
    if role:
        found.append(role)
    return found


def find_signals(text: str) -> list[Signal]:
    found: list[Signal] = []
    for name, weight, pattern in SIGNALS:
        match = pattern.search(text)
        if match:
            found.append(Signal(name, weight, match.group(0).strip()))
    return found


def find_gaps(text: str) -> list[Gap]:
    found: list[Gap] = []
    for name, weight, pattern in GAPS:
        for match in pattern.finditer(text):
            if name == "video_screen" and _negated(text, match.start()):
                continue
            found.append(Gap(name, weight, match.group(0).strip()))
            break
    return found


def detect_requirements(text: str) -> list[str]:
    return [name for name, pattern in REQUIREMENTS if pattern.search(text)]

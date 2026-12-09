import json
from pathlib import Path

from jobfit.cli import html_to_text, main

ROOT = Path(__file__).resolve().parents[1] / "profile.example"


def test_html_to_text_ignores_navigation():
    html = """
    <html><body>
      <nav><ul><li role="menuitem">Remote / Hybrid, North Carolina</li></ul></nav>
      <article>
        <h1>Senior Python Engineer</h1>
        <p>Remote worldwide. FastAPI and PostgreSQL.</p>
      </article>
    </body></html>
    """
    text = html_to_text(html)
    assert "Senior Python Engineer" in text
    assert "Hybrid" not in text


def test_html_to_text_strips_header_and_footer():
    html = (
        "<html><body><header>On-site jobs</header>"
        "<p>Remote Python role</p><footer>Relocation</footer></body></html>"
    )
    assert html_to_text(html) == "Remote Python role"


def test_html_to_text_extracts_description_container():
    html = """
    <body>
      <div class="related">Terraform Kubernetes Rust</div>
      <div class="prose job-description">
        <p>Senior Python Engineer. Remote worldwide.</p>
        <div><p>FastAPI and PostgreSQL.</p></div>
      </div>
      <div class="related">TypeScript React</div>
    </body>
    """
    text = html_to_text(html)
    assert "Senior Python Engineer" in text
    assert "Terraform" not in text
    assert "TypeScript" not in text


def test_cli_emits_json(capsys):
    code = main(
        [
            "score",
            "--text",
            "Senior Python engineer, remote worldwide, PostgreSQL, FastAPI",
            "--json",
            "--profile",
            str(ROOT),
        ]
    )
    assert code == 0
    payload = json.loads(capsys.readouterr().out)
    assert "score" in payload
    assert "verdict" in payload
    assert "evidence" in payload


def test_cli_writes_markdown_file(tmp_path, capsys):
    out = tmp_path / "report.md"
    code = main(
        [
            "score",
            "--text",
            "Junior Python developer, on-site in Berlin.",
            "--profile",
            str(ROOT),
            "--out",
            str(out),
        ]
    )
    assert code == 0
    assert out.exists()
    assert "SKIP" in out.read_text(encoding="utf-8")

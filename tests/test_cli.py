import json
from pathlib import Path

from jobfit.cli import main

ROOT = Path(__file__).resolve().parents[1] / "profile.example"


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

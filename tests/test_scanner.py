import json
from pathlib import Path

import pytest

from devpulse.cli import main
from devpulse.scanner import scan_project


def make_project(tmp_path: Path) -> Path:
    (tmp_path / "README.md").write_text("# Demo")
    (tmp_path / "LICENSE").write_text("MIT")
    (tmp_path / "pyproject.toml").write_text("[project]\nname='demo'")
    (tmp_path / "tests").mkdir()
    (tmp_path / ".github" / "workflows").mkdir(parents=True)
    (tmp_path / ".github" / "workflows" / "ci.yml").write_text("name: CI")
    return tmp_path


def test_detects_healthy_python_project(tmp_path):
    root = make_project(tmp_path)
    report = scan_project(root)
    assert report.score == 100
    assert report.grade == "A"
    assert report.ecosystems == ["Python"]


def test_missing_docs_and_tests_are_reported(tmp_path):
    (tmp_path / "package.json").write_text("{}")
    report = scan_project(tmp_path)
    failed = {check.name for check in report.checks if not check.passed}
    assert {"README", "License", "Tests", "CI workflow"} <= failed
    assert "Node.js" in report.ecosystems


def test_large_file_detection(tmp_path):
    (tmp_path / "blob.bin").write_bytes(b"x" * 2048)
    report = scan_project(tmp_path, max_file_size_mb=0.001)
    assert report.large_files[0]["path"] == "blob.bin"


def test_invalid_path_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        scan_project(tmp_path / "missing")


def test_json_cli_output(tmp_path, capsys):
    make_project(tmp_path)
    assert main([str(tmp_path), "--format", "json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["score"] == 100


def test_invalid_threshold(tmp_path):
    with pytest.raises(ValueError):
        scan_project(tmp_path, max_file_size_mb=0)

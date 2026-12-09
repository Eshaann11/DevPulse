from __future__ import annotations

import os
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable


README_NAMES = ("README", "README.md", "README.rst", "README.txt")
LICENSE_NAMES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING")
DEPENDENCY_MARKERS = (
    "pyproject.toml", "requirements.txt", "Pipfile", "poetry.lock",
    "package.json", "Cargo.toml", "go.mod", "Gemfile", "pom.xml",
)
TEST_DIR_NAMES = {"test", "tests", "__tests__"}
CI_MARKERS = (Path(".github/workflows"), Path(".gitlab-ci.yml"), Path(".circleci/config.yml"))
ECOSYSTEM_MARKERS = {
    "Python": ("pyproject.toml", "setup.py", "requirements.txt"),
    "Node.js": ("package.json",),
    "Rust": ("Cargo.toml",),
    "Go": ("go.mod",),
    "Ruby": ("Gemfile",),
    "Java": ("pom.xml", "build.gradle", "build.gradle.kts"),
}
IGNORED_DIRS = {
    ".git", ".venv", "venv", "__pycache__", "node_modules", ".mypy_cache",
    ".pytest_cache", ".ruff_cache", "dist", "build", ".tox",
}


@dataclass
class Check:
    name: str
    passed: bool
    detail: str
    recommendation: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Report:
    path: str
    checks: list[Check]
    ecosystems: list[str]
    large_files: list[dict]
    hygiene_findings: list[str]
    score: int
    grade: str

    def to_dict(self) -> dict:
        return {
            "path": self.path,
            "checks": [check.to_dict() for check in self.checks],
            "ecosystems": self.ecosystems,
            "large_files": self.large_files,
            "hygiene_findings": self.hygiene_findings,
            "score": self.score,
            "grade": self.grade,
        }


def _has_any_file(root: Path, names: Iterable[str]) -> bool:
    return any((root / name).is_file() for name in names)


def _has_tests(root: Path) -> bool:
    if any((root / name).is_dir() for name in TEST_DIR_NAMES):
        return True
    try:
        return any(
            path.is_file() and (
                path.name.startswith("test_") or path.name.endswith("_test.py")
            )
            for path in root.rglob("*.py")
            if not any(part in IGNORED_DIRS for part in path.parts)
        )
    except OSError:
        return False


def _detect_ecosystems(root: Path) -> list[str]:
    found = []
    for ecosystem, markers in ECOSYSTEM_MARKERS.items():
        if any((root / marker).exists() for marker in markers):
            found.append(ecosystem)
    if (root / "index.html").exists() or (root / "vite.config.js").exists():
        found.append("Web")
    return found


def _iter_files(root: Path):
    for current, dirs, filenames in os.walk(root):
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]
        for filename in filenames:
            path = Path(current) / filename
            yield path


def scan_project(path: str | Path, max_file_size_mb: float = 10) -> Report:
    root = Path(path).expanduser().resolve()
    if not root.exists():
        raise FileNotFoundError(f"Project path does not exist: {root}")
    if not root.is_dir():
        raise NotADirectoryError(f"Project path is not a directory: {root}")
    if max_file_size_mb <= 0:
        raise ValueError("max_file_size_mb must be greater than zero")

    checks = [
        Check("README", _has_any_file(root, README_NAMES),
              "README file found" if _has_any_file(root, README_NAMES) else "No README file found",
              "Add a README explaining what the project does and how to use it."),
        Check("License", _has_any_file(root, LICENSE_NAMES),
              "License file found" if _has_any_file(root, LICENSE_NAMES) else "No license file found",
              "Add a license so others know how they may use the project."),
        Check("Dependency manifest", _has_any_file(root, DEPENDENCY_MARKERS),
              "Dependency manifest found" if _has_any_file(root, DEPENDENCY_MARKERS) else "No dependency manifest found",
              "Add a dependency manifest appropriate for your language."),
        Check("Tests", _has_tests(root),
              "Tests or test directory detected" if _has_tests(root) else "No tests detected",
              "Add automated tests for important behavior."),
        Check("CI workflow", any((root / marker).exists() for marker in CI_MARKERS),
              "CI configuration found" if any((root / marker).exists() for marker in CI_MARKERS) else "No CI configuration found",
              "Add continuous integration to run tests on changes."),
    ]

    ecosystems = _detect_ecosystems(root)
    checks.append(Check(
        "Ecosystem",
        bool(ecosystems),
        ", ".join(ecosystems) if ecosystems else "No supported ecosystem marker detected",
        "Add a standard manifest or entry point for your language.",
    ))

    threshold = max_file_size_mb * 1024 * 1024
    large_files = []
    hygiene = []
    for item in _iter_files(root):
        try:
            size = item.stat().st_size
            if size > threshold:
                large_files.append({
                    "path": str(item.relative_to(root)),
                    "size_bytes": size,
                    "size_mb": round(size / (1024 * 1024), 2),
                })
            if item.name in {".env", ".env.local"}:
                hygiene.append(f"Potential secret-bearing file present: {item.relative_to(root)}")
        except OSError:
            continue

    if large_files:
        hygiene.append(f"{len(large_files)} file(s) exceed the {max_file_size_mb:g} MiB threshold.")

    passed = sum(check.passed for check in checks)
    score = round((passed / len(checks)) * 100)
    grade = "A" if score >= 90 else "B" if score >= 75 else "C" if score >= 60 else "D" if score >= 40 else "F"

    return Report(
        path=str(root),
        checks=checks,
        ecosystems=ecosystems,
        large_files=sorted(large_files, key=lambda entry: entry["size_bytes"], reverse=True),
        hygiene_findings=hygiene,
        score=score,
        grade=grade,
    )

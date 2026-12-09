# DevPulse

**A lightweight, local-first CLI that gives developers a quick health check of a code repository.**

DevPulse scans a project directory and reports useful maintenance signals without uploading your code anywhere.

## MVP features

- Detects common project files and language ecosystems.
- Checks for a README, license, tests, CI workflow, and dependency manifest.
- Finds common generated/cache directories and oversized files.
- Produces a human-readable summary or JSON report.
- Runs locally; no network access and no external services required.

## Quick start

Requires Python 3.9+.

```bash
git clone https://github.com/Eshaann11/DevPulse.git
cd DevPulse
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell:
# .venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
devpulse .
```

You can also run it without installing the console script:

```bash
PYTHONPATH=src python -m devpulse .
```

## Examples

```bash
# Scan the current directory
devpulse .

# Scan another project
devpulse ~/code/my-project

# Machine-readable output
devpulse . --format json

# Change the large-file threshold (default: 10 MiB)
devpulse . --max-file-size-mb 25
```

## Example output

```text
DevPulse — project health report
Path: /workspace/example
Score: 80/100  |  Grade: B

Checks
  PASS  README found
  PASS  License found
  PASS  Dependency manifest found
  WARN  No test directory or test files detected
  PASS  CI workflow found
  PASS  Python project detected

Recommendations
  • Add a tests/ directory and a small smoke test.
```

The score is a simple heuristic, not a security certification or a measure of software quality. Findings are informational and may need human review.

## What DevPulse checks

| Area | Signal |
|---|---|
| Project documentation | README and license |
| Maintainability | Dependency manifest and tests |
| Automation | GitHub Actions workflow |
| Ecosystem | Python, Node.js, Rust, Go, Ruby, Java, and common web markers |
| Repository hygiene | Common cache/build folders and large files |

## Development

```bash
python -m pip install -e ".[dev]"
pytest
ruff check .
```

## Roadmap

- [x] Local repository scan
- [x] Text and JSON output
- [x] Initial test suite and CI
- [ ] Optional configurable checks via `devpulse.toml`
- [ ] Dependency age and known-vulnerability integrations (opt-in)
- [ ] HTML report export
- [ ] GitHub Action wrapper

## Privacy

DevPulse is local-first. The MVP reads filenames and directory structure and does not transmit repository contents or make network requests. It does not execute project code.

## Contributing

Contributions are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md), open an issue for substantial changes, and include tests where practical.

## License

MIT. See [LICENSE](LICENSE).

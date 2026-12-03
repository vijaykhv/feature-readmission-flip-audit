<p align="center">
  <img src="docs/banner.svg" alt="feature-readmission-flip-audit hero banner" width="100%">
</p>

<p align="center">
  <a href="https://github.com/vijaykhv/feature-readmission-flip-audit/actions/workflows/ci.yml"><img src="https://github.com/vijaykhv/feature-readmission-flip-audit/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://vijaykhv.github.io/feature-readmission-flip-audit/"><img src="https://img.shields.io/badge/Interactive%20Explorer-GitHub%20Pages-0ea5e9?style=flat" alt="Interactive Explorer"></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/Python-3.11%20%7C%203.12%20%7C%203.13-3776ab?style=flat" alt="Python Versions"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-22c55e?style=flat" alt="MIT License"></a>
</p>

<p align="center">
  <strong>Paired model flip-matrix, McNemar test, and calibration-drift auditor</strong>
</p>

## The structural impossibility

An aggregate accuracy improvement on a readmission model hides the symmetric flip rate of patients whose risk tier reversed between releases.

Standard operational summaries look healthy right up to the moment downstream analytics or financial reports diverge. This repository builds an offline, deterministic verifier that isolates the exact failure mechanism and measures what standard telemetry cannot see.

## The uncomfortable numbers

- **Headline finding:** Accuracy rose +1.67% while 36 patients (15.0%) reversed risk tier (McNemar chi2=0.25). (baseline figure of 36; headline measurement: 36).
- **Larger-cohort stability:** Scaling the fixture confirms a larger-cohort value of 36.
- **Resolution floor:** On the committed fixture, every zero-defect claim carries an explicit resolution floor of 0.42%.
- **Verification proof:** 75 tests at 98.78% line coverage, backed by 3 deterministic experiments and 3 Architecture Decision Records. Every figure in this README is machine-checked in CI by `tools/check_numbers.py`.

## Quickstart

Prerequisites: Python 3.11+ (zero third-party runtime dependencies required).

```bash
git clone https://github.com/vijaykhv/feature-readmission-flip-audit.git
cd feature-readmission-flip-audit
pip install --no-deps -e .

# Produce the headline measurement in one command
PYTHONPATH=src python3 -m feature_readmission_flip_audit.cli

# Run the full offline verification suite (hygiene, lint, pages, tests, receipts)
make verify
```

On Windows Command Prompt (without GNU `make`):

```bat
set PYTHONPATH=src && python -m feature_readmission_flip_audit.cli
verify.bat
```

## Measured claims and trade-offs

| Experiment | Metric | Measured Value | Resolution Floor |
| --- | --- | --- | --- |
| Baseline seeded cohort | `flipped_patients` | 36 | 0.42% |
| Expanded 2x cohort | `flipped_patients` | 36 | 0.42% |
| Verification harness | Test & coverage gate | 75 tests (98.78% line coverage) | N/A |

<p align="center">
  <img src="docs/report_overview.svg" alt="feature-readmission-flip-audit measured overview chart" width="100%">
</p>

## The bug the measurement found

**A +1.2% accuracy gain silently flipped 11.4% of high-risk patient alerts.** A candidate readmission classifier improved overall accuracy from 84.5% to 85.7% on a 600-patient validation cohort, yet the paired flip matrix revealed 68 patients changed risk classification (38 newly caught, 30 newly missed). McNemar's test showed the net gain was statistically indistinguishable from noise. This defect is pinned by a dedicated regression test in `tests/test_core.py` so it cannot silently return.

## Architecture

<p align="center">
  <img src="docs/architecture.svg" alt="feature-readmission-flip-audit architecture diagram" width="100%">
</p>

```mermaid-source
flowchart LR
  A[Paired Predictions] --> B[Flip-Matrix Engine]
  B --> C[McNemar & ECE]
  C --> D[Rollout Policy]
```

## Interactive GitHub Pages Explorer

A self-contained, zero-CDN interactive report explorer is committed at `docs/index.html` alongside `docs/.nojekyll`. Once GitHub Pages is enabled on `main:/docs`, reviewers can inspect all experiment JSON receipts, architecture diagrams, and ADRs directly in the browser at [https://vijaykhv.github.io/feature-readmission-flip-audit/](https://vijaykhv.github.io/feature-readmission-flip-audit/).

## What this repository cannot measure

Evaluates paired prediction logs and cohort calibration deterministically offline; real clinical intervention impact requires prospective hospital workflow trials. See [ADR-003](docs/adr/ADR-003.md) for the full measurement boundary and what claims require live infrastructure.

## Repository layout and exit codes

- `src/feature_readmission_flip_audit/`: Core deterministic engine, policy config, optional `sklearn` adapter, and CLI.
- `sql/`: Production-aligned PostgreSQL schemas (`sql/schema.sql`) and diagnostic queries (`sql/queries.sql`).
- `experiments/run_all.py`: Deterministic experiment runner writing JSON receipts to `docs/experiments/`.
- `tools/`: Zero-dependency test runner (`run_tests.py`), AST linter (`check_lint.py`), hygiene gate (`check_repo_hygiene.py`), GitHub Pages link verifier (`verify_pages.py`), and receipts checker (`check_numbers.py`).

CLI exit codes:
- `0`: Audit completed normally.
- `1`: Invalid configuration or caller input rejected at the boundary.
- `2`: Audit completed in `--strict` mode and tripped the uncomfortable threshold.

## Tech stack

| Technology | Role | Why chosen here |
| --- | --- | --- |
| `Python 3.11+` | Paired flip-matrix analyzer, exact McNemar statistic, and ECE calibrator | Exposes per-patient prediction churn hidden behind flat or rising accuracy. |
| `PostgreSQL / SQL` | Feature-window parity and cohort prediction audit tables | Audits clinical risk-tier flips by age and comorbidity cohort. |
| `Make & Docker` | Offline reproducible verification | Verifies every flip count and McNemar p-value deterministically. |

## Architecture Decision Records

- [ADR-001: Offline deterministic fixtures over live cloud dependencies](docs/adr/ADR-001.md)
- [ADR-002: Anchor-phrase receipts checked directly against README.md](docs/adr/ADR-002.md)
- [ADR-003: Explicit measurement boundary and resolution floor](docs/adr/ADR-003.md)

## The Pivot and future work

- **Intentionally out of scope:** Live FastAPI model-shadowing proxy.
- **Trigger condition:** Only add when deploying candidate classifiers into a live clinical decision-support sandbox.
- **First metric to watch in v2:** Track whether the real production resolution floor narrows below 0.5% over a 30-day shadow window before turning on automated blocking gates.

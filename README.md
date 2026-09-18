# Digital Analytics Governance

Flatten the public Google Analytics sample into traffic, funnel and product marts, with a guarded Gemini query interface.

## Implementation and validation

Five dbt models are supplied; 20 offline guard tests pass. BigQuery dbt execution, Gemini calls and the Looker Studio report remain unverified. The selected GCP project was inspected in sandbox mode; no datasets were listed.

Automated checks: **20 tests**. The GitHub Actions run linked above the file browser is the current CI result. Local checks and external integrations are separate claims.

## Reproduce locally

Use Python 3.12. Run from this repository’s root in a fresh virtual environment.

```sh
python -m venv .venv
# Activate .venv for your shell, then:
python -m pip install -r requirements.txt
```

For repositories using `src/`, set the import path before running commands:

```powershell
# PowerShell
$env:PYTHONPATH="src"
```
```sh
# macOS/Linux
export PYTHONPATH=src
```

```sh
python -m pytest tests -q
```

## Open the local application

```sh
python -m streamlit run nl2sql/app.py
```

## Data and interpretation

The intended source is the public Google Analytics sample; local tests exercise SQL guards without accessing that source. No website performance results are claimed from an unexecuted warehouse build.

## Inspect the work

- [`tests/`](tests/) — executable checks and examples.
- [`docs/`](docs/) — methodology, integration specifications and the historical design.
- [Portfolio](https://raveesh-rajg.github.io/) — project directory.

## Completion boundary

Passing local tests establishes the checks listed in this repository. It does not establish cloud deployment, real-data quality, production security, or native BI rendering unless an explicit verification record says so.

## External validation

See [`RUN_INSTRUCTIONS.md`](RUN_INSTRUCTIONS.md). Configure `GCP_PROJECT`, `GA_DATASET`, `GEMINI_API_KEY` and `GEMINI_MODEL` for live use. Query guards qualify permitted marts to that project/dataset and clamp the outer result limit. BigQuery dry-run estimates and `maximum_bytes_billed` bound scan cost separately.


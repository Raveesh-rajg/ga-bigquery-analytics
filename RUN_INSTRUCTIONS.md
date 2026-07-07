# First light — run on your machine (WSL2), ~20 minutes

## 0. One-time setup
```bash
pip install dbt-core dbt-bigquery google-cloud-bigquery google-generativeai streamlit pytest
cp profiles/profiles.yml.example ~/.dbt/profiles.yml
# edit: keyfile -> absolute path to data-portfolio-497401-*.json
export GOOGLE_APPLICATION_CREDENTIALS=/path/to/data-portfolio-497401-*.json
```
Service account needs: BigQuery Data Editor + BigQuery Job User on the project.

## 1. Build + test
```bash
dbt debug          # connection check
dbt build          # 2 staging views + 3 marts + tests
```
Expect: 5 models, all tests pass. RECORD: runtime, and from the BigQuery
console (Job history) the bytes processed per model — those numbers go into
the README and resume bullets.

## 2. Verify the guardrails against reality
```bash
pytest tests/ -q                      # 10 offline tests
GEMINI_API_KEY=<key> python -c "
from nl2sql.nl2sql import run
print(run('Top 5 products by revenue in July 2017'))"
```
Try to break it: ask it to query ga_sessions_* directly — it must refuse.

## 3. Looker Studio
Follow docs/LOOKER_STUDIO_SPEC.md; connect via the BigQuery connector to the
ga_analytics_marts dataset (viewer: your Google account, no SA needed).

## 4. Streamlit app
```bash
GEMINI_API_KEY=<key> streamlit run nl2sql/app.py
```

## 5. Git
branch feat/ga-platform -> commit -> PR -> merge (your usual flow).
Record in README: dbt build runtime, bytes/model, one screenshot per
Looker page, and 2-3 NL-to-SQL examples with their generated SQL.

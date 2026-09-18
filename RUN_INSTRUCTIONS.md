# BigQuery integration runbook

Local guards are tested independently. These steps require a configured Google Cloud account and are not a record of a successful deployment.

1. Install `python -m pip install -r requirements.txt` in a virtual environment.
2. Authenticate with `gcloud auth application-default login` using your own account. Do not commit credentials.
3. Copy `profiles/profiles.yml.example` to a private dbt profiles directory and set `GCP_PROJECT`.
4. Run `dbt debug`, then a narrow `dbt build --vars '{"ga_start_date":"20170701","ga_end_date":"20170701"}'`. The profile caps each query at 2 GB and 300 seconds. Inspect estimated bytes before expanding the date range.
5. Record actual model/test results and BigQuery job IDs in `docs/LIVE_VALIDATION.md` only after a successful run. Build 2 staging views and 3 marts; local guard tests do not validate those SQL transformations.
6. Set `GEMINI_API_KEY` privately and select an available `GEMINI_MODEL`. Run `python -m streamlit run nl2sql/app.py`.
7. Connect Looker Studio using `docs/LOOKER_STUDIO_SPEC.md`. The specification is not an existing published report.

The selected project is `data-portfolio-497401`. On inspection it showed an expired trial and BigQuery sandbox; no datasets were listed. Sandbox cannot validate streaming integration. No paid jobs or API calls were run during the repository audit.

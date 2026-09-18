"""NL-to-SQL over the GA marts, Gemini-powered, guarded like it's hostile.

Same security posture as the analytics-rag-agent project: the model is a
well-meaning but unreliable SQL author, and prompt text is a courtesy, not a
boundary. The boundary is code:

  1. SELECT/WITH only, single statement, DDL/DML denylist;
  2. table allowlist — ONLY the three marts (not staging, not raw GA:
     a full ga_sessions_* scan is the expensive mistake to make impossible);
  3. BigQuery DRY RUN first — the estimated bytes are checked against a cap
     BEFORE the real query runs, and the real job also carries
     maximum_bytes_billed so the engine enforces it even if we didn't;
  4. results capped with LIMIT injection.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass

ALLOWED_TABLES = {
    "mart_traffic_acquisition",
    "mart_ecommerce_funnel",
    "mart_product_revenue",
}
DATASET = os.environ.get("GA_DATASET", "ga_analytics_marts")
PROJECT = os.environ.get("GCP_PROJECT", "data-portfolio-497401")
MAX_BYTES = int(os.environ.get("NL2SQL_MAX_BYTES", 200_000_000))  # 200 MB cap
ROW_LIMIT = 500

FORBIDDEN = re.compile(
    r"\b(insert|update|delete|merge|drop|create|alter|truncate|grant|call|"
    r"export|load|begin|commit|execute)\b", re.IGNORECASE,
)

SCHEMA_DOC = f"""Tables available (BigQuery, dataset `{PROJECT}.{DATASET}`):

mart_traffic_acquisition(session_date DATE, channel_grouping STRING,
  traffic_source STRING, traffic_medium STRING, device_category STRING,
  sessions INT64, users INT64, new_users INT64, bounces INT64,
  bounce_rate FLOAT64, pageviews INT64, pages_per_session FLOAT64,
  avg_session_seconds FLOAT64, transactions INT64, revenue FLOAT64,
  session_conversion_rate FLOAT64)

mart_ecommerce_funnel(session_date DATE, device_category STRING,
  channel_grouping STRING, sessions_product_view INT64,
  sessions_add_to_cart INT64, sessions_checkout INT64,
  sessions_purchase INT64, view_to_cart_rate FLOAT64,
  cart_to_checkout_rate FLOAT64, checkout_to_purchase_rate FLOAT64,
  view_to_purchase_rate FLOAT64)

mart_product_revenue(session_date DATE, product_sku STRING,
  product_name STRING, product_category STRING, detail_views INT64,
  add_to_carts INT64, purchases INT64, units_sold INT64, revenue FLOAT64,
  view_to_purchase_rate FLOAT64)"""

SYSTEM = f"""You write BigQuery Standard SQL. Generate ONE SELECT statement answering the user's question, using only these tables:

{SCHEMA_DOC}

Rules:
- Fully qualify tables as `{PROJECT}.{DATASET}.<table>`.
- SELECT or WITH only. No comments, no code fences, no explanations.
- Rates are precomputed columns; when aggregating across rows, recompute
  rates from the underlying counts (SUM(x)/SUM(y)), never AVG(rate).
- Data covers 2017-06-01 to 2017-08-01."""


class GuardError(Exception):
    pass


@dataclass
class GuardedSQL:
    sql: str
    estimated_bytes: int | None = None


def validate(sql: str) -> str:
    if __package__:
        from .sql_guard import guarded_select
    else:
        from sql_guard import guarded_select
    sql = re.sub(r"^```(?:sql)?|```$", "", sql.strip(), flags=re.MULTILINE).strip()
    try:
        return guarded_select(sql, dialect="bigquery", allowed=ALLOWED_TABLES,
                              row_limit=ROW_LIMIT, project=PROJECT, dataset=DATASET)
    except ValueError as exc:
        raise GuardError(str(exc)) from exc


def generate_sql(question: str, model=None) -> str:
    """Gemini call isolated here so tests can inject a fake."""
    if model is None:
        from google import genai
        from google.genai import types
        # Model availability is account/region dependent; select it explicitly.
        with genai.Client(api_key=os.environ["GEMINI_API_KEY"]) as client:
            response = client.models.generate_content(
                model=os.environ["GEMINI_MODEL"], contents=question,
                config=types.GenerateContentConfig(system_instruction=SYSTEM),
            )
            if not response.text:
                raise GuardError("The model returned no SQL")
            return response.text
    resp = model.generate_content(question)
    return resp.text


def run(question: str, client=None, model=None) -> dict:
    """question -> guarded SQL -> dry run cost check -> execution."""
    sql = validate(generate_sql(question, model=model))

    if client is None:
        from google.cloud import bigquery

        client = bigquery.Client(project=PROJECT)

    from google.cloud import bigquery as bq

    dry = client.query(sql, job_config=bq.QueryJobConfig(dry_run=True))
    est = dry.total_bytes_processed
    if est > MAX_BYTES:
        raise GuardError(
            f"query would scan {est/1e6:.0f} MB > cap {MAX_BYTES/1e6:.0f} MB — "
            "narrow the date range or aggregate higher"
        )

    job = client.query(
        sql, job_config=bq.QueryJobConfig(maximum_bytes_billed=MAX_BYTES)
    )
    rows = [dict(r) for r in job.result()]
    return {"sql": sql, "estimated_bytes": est, "rows": rows}

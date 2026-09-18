# Original project narrative (historical)

This preserves the earlier design and example results. The root README and current tests control implementation status. Planned integrations and old test counts below are not completion claims.

# Digital Analytics Governance Platform | BigQuery, dbt, and guarded NL-to-SQL

The Google Analytics 360 sample dataset (Google Merchandise Store, 366 daily
session shards, deeply nested) modeled with dbt into flat, tested marts on
BigQuery, visualized in Looker Studio, and queryable in plain English through
a Gemini NL-to-SQL app with cost guardrails.

## Status: code-complete, parse-verified; execution happens on your machine

Built in a network-restricted environment: `dbt parse` passes (models, Jinja,
YAML validated) and the NL-to-SQL guardrails have **10 passing unit tests**,
but no BigQuery job has been run from here. `RUN_INSTRUCTIONS.md` is the
exact, ordered path to first light; record the run results there.

## Why the models look the way they do

- **Nested GA is flattened exactly once.** `stg_ga_sessions` (session scope)
  and `stg_ga_hit_products` (double `UNNEST`: hits, then products within hits)
  are the only models that know GA is nested. Everything downstream reads
  flat, named columns — including `eCommerceAction.action_type`'s magic
  strings ('2' = detail view, '6' = purchase), mapped to names in staging.
- **Two scopes, never mixed.** Traffic metrics (sessions, bounces) come from
  session scope; funnel stages from hit scope. `CROSS JOIN UNNEST` silently
  drops hitless sessions, which is fine for funnels and wrong for traffic —
  keeping the scopes in separate models makes the mistake impossible.
- **The funnel counts sessions, not hits.** "1,000 add-to-carts" could be 20
  enthusiastic sessions; step-conversion percentages only mean something at a
  consistent unit (see docstring in `mart_ecommerce_funnel.sql`).
- **`_TABLE_SUFFIX` range is var-driven and defaults narrow** (June–July
  2017). The sharded table's full range is the classic accidental-cost
  mistake; widening the window is a deliberate `vars` change.
- **`maximum_bytes_billed: 2GB`** in the profile — the engine-level backstop.

## NL-to-SQL guardrails (unit-tested)

Marts-only table allowlist (raw `ga_sessions_*` is unreachable by
construction), SELECT/WITH-only + DDL/DML denylist, single statement, LIMIT
injection, and a **dry-run cost gate**: estimated bytes are checked against a
200 MB cap before execution, and the executed job carries
`maximum_bytes_billed` so BigQuery enforces it regardless. Prompt rules also
tell Gemini to recompute rates from counts (never AVG a rate column) — but
the enforcement lives in code, the prompt is advisory.

## Looker Studio

`docs/LOOKER_STUDIO_SPEC.md`: three pages (Acquisition, Funnel, Products),
one mart per page, field-by-field.

## Layout

```
models/staging/   _sources.yml + 2 flattening models (the only nested-aware code)
models/marts/     3 marts + schema.yml tests (incl. custom expression_holds test)
macros/           expression_holds generic test (replaces a dbt_utils dep)
nl2sql/           Gemini app + guardrails; app.py = Streamlit UI
tests/            10 guardrail unit tests (run anywhere, no GCP needed)
profiles/         profiles.yml.example with cost caps
RUN_INSTRUCTIONS.md
```

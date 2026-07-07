# Looker Studio dashboard — build spec

Data sources: three BigQuery connections, one per mart (ga_analytics_marts).
Never connect Looker Studio to staging or the raw GA tables — the marts are
small aggregates; the raw shards would bill per viewer interaction.

## Page 1 — Acquisition (mart_traffic_acquisition)
- Scorecards: Sessions, Users, Revenue, Session conversion rate (with
  period-over-period deltas; date range control top-right).
- Time series: sessions by channel_grouping (top 5 channels, others grouped).
- Table: channel x device — sessions, bounce_rate, conversion, revenue.
  Heatmap conditional formatting on conversion.
- Note on rates: bounce_rate/conversion columns are per-row; for the
  scorecards create calculated fields SUM(bounces)/SUM(sessions) etc.
  Never AVG a rate column — same rule the NL-to-SQL prompt enforces.

## Page 2 — Funnel (mart_ecommerce_funnel)
- Funnel-style bar chart: SUM of the four sessions_* stage columns.
- Step-conversion scorecards: computed as SUM(next)/SUM(prev) calculated
  fields (not AVG of the rate columns).
- Breakdown table: device_category rows — the desktop-vs-mobile checkout gap
  is the story in this dataset; annotate it.
- Channel filter control applies to the whole page.

## Page 3 — Products (mart_product_revenue)
- Top-10 bar: revenue by product_name.
- Scatter: detail_views vs view_to_purchase_rate (size = revenue) — separates
  browsed-but-not-bought from quiet converters.
- Table with search: SKU, name, views, carts, purchases, revenue.

## Global
Date range control wired to session_date on every page; theme: single accent
color; footer caption "dbt marts on BigQuery · GA sample 2017-06..08".

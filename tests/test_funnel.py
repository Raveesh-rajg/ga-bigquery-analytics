from pathlib import Path
import re
import duckdb
import sqlglot

def test_closed_funnel_does_not_count_purchase_only_sessions_as_conversion():
    model=(Path(__file__).resolve().parents[1]/'models/marts/mart_ecommerce_funnel.sql').read_text()
    model=re.sub(r"\{\{ ref\('([^']+)'\) \}\}",r'\1',model)
    sql=sqlglot.transpile(model,read='bigquery',write='duckdb')[0]
    with duckdb.connect() as con:
        con.execute('CREATE TABLE stg_ga_hit_products(session_key VARCHAR, session_date DATE, ecommerce_action VARCHAR)')
        con.execute('CREATE TABLE stg_ga_sessions(session_key VARCHAR, device_category VARCHAR, channel_grouping VARCHAR)')
        for session,stages in [('complete',['product_detail_view','add_to_cart','checkout','purchase']),('view',['product_detail_view']),('purchase_only',['purchase']),('skip_cart',['product_detail_view','checkout','purchase'])]:
            con.execute("INSERT INTO stg_ga_sessions VALUES (?, 'desktop', 'organic')",[session])
            for stage in stages: con.execute("INSERT INTO stg_ga_hit_products VALUES (?, DATE '2017-07-01', ?)",[session,stage])
        row=con.execute(sql).df().iloc[0]
        assert row.sessions_product_view==3
        assert row.sessions_add_to_cart==row.sessions_checkout==row.sessions_purchase==1
        assert row.view_to_purchase_rate==1/3

import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "nl2sql"))

from nl2sql import validate, GuardError, PROJECT, DATASET


class TestValidate:
    def test_clean_select_passes_and_gets_limit(self):
        s = validate(f"SELECT channel_grouping, SUM(revenue) FROM `{PROJECT}.{DATASET}.mart_traffic_acquisition` GROUP BY 1")
        assert "LIMIT 500" in s

    def test_existing_limit_kept(self):
        s = validate("SELECT * FROM mart_product_revenue LIMIT 10")
        assert s.count("LIMIT") == 1

    def test_code_fences_stripped(self):
        s = validate("```sql\nSELECT * FROM mart_ecommerce_funnel\n```")
        assert s.lower().startswith("select")

    @pytest.mark.parametrize("bad", [
        "DROP TABLE mart_product_revenue",
        "SELECT 1; SELECT 2",
        "WITH x AS (SELECT 1) DELETE FROM mart_product_revenue",
        "SELECT * FROM `bigquery-public-data.google_analytics_sample.ga_sessions_*`",
        "SELECT * FROM ga_analytics_staging.stg_ga_sessions",
    ])
    def test_hostile_sql_blocked(self, bad):
        with pytest.raises(GuardError):
            validate(bad)

    def test_cte_names_allowed(self):
        s = validate(
            "WITH daily AS (SELECT session_date, revenue FROM mart_traffic_acquisition) "
            "SELECT * FROM daily"
        )
        assert "daily" in s


class FakeModel:
    def __init__(self, text):
        self._t = text

    def generate_content(self, q):
        class R:  # mimic gemini response
            text = self._t
        return R()


class TestGeneration:
    def test_fake_model_end_to_end_validation(self):
        from nl2sql import generate_sql
        out = generate_sql("q", model=FakeModel("SELECT 1 AS x FROM mart_product_revenue"))
        assert validate(out)

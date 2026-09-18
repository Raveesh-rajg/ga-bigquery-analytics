import pytest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"nl2sql"))
from nl2sql import validate, GuardError

@pytest.mark.parametrize("sql", [
    'SELECT * FROM "secret"',
    'SELECT * FROM mart_product_revenue, secret',
    'SELECT * FROM other_project.other_dataset.mart_product_revenue',
    "SELECT * FROM read_csv('/tmp/private.csv')",
    'WITH secret AS (SELECT 1) SELECT * FROM hidden.secret',
    'SELECT * FROM mart_product_revenue LIMIT -1',
])
def test_parser_rejects_bypass(sql):
    with pytest.raises(GuardError): validate(sql)

def test_large_limit_is_capped():
    assert "LIMIT 500" in validate('SELECT * FROM mart_product_revenue LIMIT 999999')

def test_inner_limit_does_not_suppress_outer_cap():
    assert validate('SELECT * FROM (SELECT * FROM mart_product_revenue LIMIT 1) x').endswith('LIMIT 500')

def test_quoted_allowed_table_and_cte():
    assert validate('WITH x AS (SELECT * FROM mart_product_revenue) SELECT * FROM x')

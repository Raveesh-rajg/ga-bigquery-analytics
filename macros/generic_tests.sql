-- Custom generic test: assert an expression holds for every row.
-- (Replaces dbt_utils.expression_is_true to keep the project dependency-free;
-- one 8-line macro is cheaper than a package pin for a single test.)
{% test expression_holds(model, expression) %}

select *
from {{ model }}
where not ({{ expression }})

{% endtest %}

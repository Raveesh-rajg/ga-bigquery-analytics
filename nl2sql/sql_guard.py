"""Parse and bound model-authored SELECTs before execution.

This intentionally supports a restricted analytical SQL subset. Engine permissions,
timeouts and byte caps remain necessary; a row limit is not a scan-cost limit.
"""
import sqlglot
from sqlglot import exp
from sqlglot.optimizer.scope import Scope, traverse_scope


def guarded_select(sql, *, dialect, allowed, row_limit, project=None, dataset=None):
    try:
        statements = sqlglot.parse(sql, read=dialect)
        if len(statements) != 1 or not isinstance(statements[0], (exp.Select, exp.Union, exp.Intersect, exp.Except)):
            raise ValueError("Exactly one SELECT query is required")
        query = statements[0]
        if any(isinstance(n, (exp.DDL, exp.DML, exp.Command, exp.Into)) for n in query.walk()):
            raise ValueError("Only read-only queries are allowed")
        # Unknown functions can be remote UDFs or extension entry points.
        if any(isinstance(n, (exp.Anonymous, exp.Dot)) for n in query.walk()):
            raise ValueError("Custom or qualified functions/expressions are not supported")
        scopes = traverse_scope(query)
        for scope in scopes:
            for _, source in scope.selected_sources.values():
                if isinstance(source, Scope):
                    if not isinstance(source.expression, (exp.Select, exp.SetOperation)):
                        raise ValueError("Table functions are not allowed")
                    continue
                if not isinstance(source, exp.Table) or not isinstance(source.this, exp.Identifier):
                    raise ValueError("Table functions are not allowed")
                if source.name.lower() not in {t.lower() for t in allowed}:
                    raise ValueError(f"Table not in allowlist: {source.name}")
                if dialect == "bigquery":
                    if source.catalog and source.catalog != project or source.db and source.db != dataset:
                        raise ValueError("Table must belong to the configured project and dataset")
                    source.set("catalog", exp.to_identifier(project, quoted=True))
                    source.set("db", exp.to_identifier(dataset, quoted=True))
                elif source.catalog or source.db not in ("", "main"):
                    raise ValueError("External catalogs and schemas are not allowed")
        limit = query.args.get("limit")
        cap = row_limit
        if limit is not None:
            value = limit.expression
            if not isinstance(value, exp.Literal) or not value.is_int or int(value.this) < 0:
                raise ValueError("LIMIT must be a nonnegative integer literal")
            cap = min(cap, int(value.this))
        return query.limit(cap).sql(dialect=dialect)
    except (sqlglot.errors.SqlglotError, AttributeError, TypeError) as exc:
        raise ValueError("Unsupported SQL") from exc

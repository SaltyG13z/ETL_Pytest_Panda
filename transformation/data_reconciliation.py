"""Source-vs-target reconciliation helpers.

Source is the processed CSV (as a DataFrame); target is the table loaded into
the database. Every check returns a dict with ``check``, ``passed`` and
``details`` so mismatches can be reported clearly, and
``assert_reconciled`` raises one readable error for a list of results.
"""
import pandas as pd
import sqlalchemy as sal


def get_sqlserver_engine():
    """Engine for the local SQL Server Express instance (same URL as the ETL load)."""
    url = sal.engine.URL.create(
        "mssql+pyodbc",
        host=r"localhost\SQLEXPRESS",
        database="master",
        query={
            "driver": "ODBC Driver 17 for SQL Server",
            "trusted_connection": "yes",
            "TrustServerCertificate": "yes",
        },
    )
    return sal.create_engine(url)


def read_target_table(engine, table_name):
    """Read the whole target table, with column names normalized like the source."""
    with engine.connect() as conn:
        df = pd.read_sql_table(table_name, conn)
    df.columns = df.columns.str.lower().str.strip()
    return df


def _result(check, passed, details=None):
    return {"check": check, "passed": bool(passed), "details": details or {}}


def reconcile_row_counts(source, target):
    s, t = len(source), len(target)
    return _result("row_count", s == t, {"source": s, "target": t, "difference": t - s})


def reconcile_schema(source, target):
    s_cols, t_cols = list(source.columns), list(target.columns)
    missing = [c for c in s_cols if c not in t_cols]
    extra = [c for c in t_cols if c not in s_cols]
    return _result(
        "schema",
        not missing and not extra,
        {"missing_in_target": missing, "extra_in_target": extra},
    )


def reconcile_keys(source, target, key_columns):
    """Compare key sets and flag duplicate keys on either side."""
    key_columns = list(key_columns)
    missing_key_cols = [c for c in key_columns if c not in source.columns or c not in target.columns]
    if missing_key_cols:
        return _result("keys", False, {"missing_key_columns": missing_key_cols})

    s_keys = source[key_columns].drop_duplicates()
    t_keys = target[key_columns].drop_duplicates()
    merged = s_keys.merge(t_keys, on=key_columns, how="outer", indicator=True)
    only_source = merged[merged["_merge"] == "left_only"][key_columns]
    only_target = merged[merged["_merge"] == "right_only"][key_columns]
    dup_source = int(source.duplicated(subset=key_columns).sum())
    dup_target = int(target.duplicated(subset=key_columns).sum())
    return _result(
        "keys",
        only_source.empty and only_target.empty and dup_source == 0 and dup_target == 0,
        {
            "missing_in_target": only_source.to_dict("records"),
            "unexpected_in_target": only_target.to_dict("records"),
            "duplicate_keys_in_source": dup_source,
            "duplicate_keys_in_target": dup_target,
        },
    )


def _values_differ(s, t, tolerance):
    both_null = s.isna() & t.isna()
    if pd.api.types.is_numeric_dtype(s) and pd.api.types.is_numeric_dtype(t):
        equal = (s.astype("float64") - t.astype("float64")).abs() <= tolerance
    else:
        equal = s.astype("string").str.strip() == t.astype("string").str.strip()
    return ~(both_null | equal.fillna(False))


def reconcile_values(source, target, key_columns, columns=None, numeric_tolerance=0.0, max_examples=5):
    """Column-level comparison of rows matched on the key columns.

    Returns per-column mismatch counts plus a few example rows. Rows present on
    only one side are reported by ``reconcile_keys`` and ignored here.
    """
    key_columns = list(key_columns)
    if columns is None:
        columns = [c for c in source.columns if c in target.columns and c not in key_columns]
    columns = [c for c in columns if c in source.columns and c in target.columns]

    joined = source.drop_duplicates(subset=key_columns).merge(
        target.drop_duplicates(subset=key_columns),
        on=key_columns,
        how="inner",
        suffixes=("_source", "_target"),
    )
    mismatches = {}
    for col in columns:
        s, t = joined[f"{col}_source"], joined[f"{col}_target"]
        bad = _values_differ(s, t, numeric_tolerance)
        if bad.any():
            examples = joined.loc[bad, key_columns].assign(source=s[bad], target=t[bad])
            mismatches[col] = {
                "count": int(bad.sum()),
                "examples": examples.head(max_examples).to_dict("records"),
            }
    return _result("values", not mismatches, {"compared_rows": len(joined), "mismatched_columns": mismatches})


def reconcile_checksums(source, target, columns=None, numeric_tolerance=0.0):
    """Compare per-column aggregates: null count and, for numeric columns, the sum."""
    if columns is None:
        columns = [c for c in source.columns if c in target.columns]
    diffs = {}
    for col in columns:
        s, t = source[col], target[col]
        entry = {}
        if s.isna().sum() != t.isna().sum():
            entry["null_count"] = {"source": int(s.isna().sum()), "target": int(t.isna().sum())}
        if pd.api.types.is_numeric_dtype(s) and pd.api.types.is_numeric_dtype(t):
            s_sum, t_sum = float(s.sum()), float(t.sum())
            if abs(s_sum - t_sum) > numeric_tolerance * max(len(source), 1):
                entry["sum"] = {"source": s_sum, "target": t_sum}
        if entry:
            diffs[col] = entry
    return _result("checksums", not diffs, {"columns_with_differences": diffs})


def reconcile(source, target, config):
    """Run every reconciliation check, driven by the reconciliation contract."""
    key_columns = config["key_columns"]
    tol = config.get("numeric_tolerance", 0.0)
    columns = config.get("compare_columns")
    return [
        reconcile_row_counts(source, target),
        reconcile_schema(source, target),
        reconcile_keys(source, target, key_columns),
        reconcile_values(source, target, key_columns, columns, tol),
        reconcile_checksums(source, target, columns, tol),
    ]


def format_report(results):
    lines = []
    for r in results:
        lines.append(f"[{'PASS' if r['passed'] else 'FAIL'}] {r['check']}: {r['details']}")
    return "\n".join(lines)


def assert_reconciled(results):
    failed = [r for r in results if not r["passed"]]
    if failed:
        raise AssertionError("Source vs target reconciliation failed:\n" + format_report(failed))

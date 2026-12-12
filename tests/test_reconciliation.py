import pandas as pd
import pytest

from transformation.data_reconciliation import (
    assert_reconciled,
    read_target_table,
    reconcile,
    reconcile_checksums,
    reconcile_keys,
    reconcile_row_counts,
    reconcile_schema,
    reconcile_values,
)


@pytest.fixture
def target_df(sqlite_target_engine, recon_config):
    return read_target_table(sqlite_target_engine, recon_config["table"])


def test_source_matches_target(source_df, target_df, recon_config):
    assert_reconciled(reconcile(source_df, target_df, recon_config))


def test_row_count_mismatch(source_df, target_df):
    result = reconcile_row_counts(source_df, target_df.iloc[:-1])
    assert not result["passed"]
    assert result["details"]["difference"] == -1


def test_schema_mismatch(source_df, target_df):
    result = reconcile_schema(source_df, target_df.drop(columns=["profit"]).assign(extra=1))
    assert not result["passed"]
    assert result["details"]["missing_in_target"] == ["profit"]
    assert result["details"]["extra_in_target"] == ["extra"]


def test_key_mismatch_and_duplicates(source_df, target_df, recon_config):
    result = reconcile_keys(source_df, target_df.iloc[1:], recon_config["key_columns"])
    assert not result["passed"]
    first = source_df.iloc[0]
    assert result["details"]["missing_in_target"] == [
        {k: first[k] for k in recon_config["key_columns"]}
    ]

    duplicated = pd.concat([target_df, target_df.iloc[[0]]])
    result = reconcile_keys(source_df, duplicated, recon_config["key_columns"])
    assert not result["passed"]
    assert result["details"]["duplicate_keys_in_target"] == 1


def test_value_mismatch_reported_per_column(source_df, target_df, recon_config):
    changed = target_df.copy()
    changed.loc[0, "profit"] += 1
    changed.loc[1, "city"] = "Nowhere"
    result = reconcile_values(source_df, changed, recon_config["key_columns"])
    cols = result["details"]["mismatched_columns"]
    assert set(cols) == {"profit", "city"}
    assert cols["profit"]["count"] == 1


def test_numeric_tolerance(source_df, target_df, recon_config):
    changed = target_df.copy()
    changed.loc[0, "profit"] += 0.001
    key = recon_config["key_columns"]
    assert not reconcile_values(source_df, changed, key)["passed"]
    assert reconcile_values(source_df, changed, key, numeric_tolerance=0.005)["passed"]


def test_checksum_detects_null_and_sum_drift(source_df, target_df):
    changed = target_df.copy()
    changed.loc[0, "profit"] = None
    result = reconcile_checksums(source_df, changed)
    assert not result["passed"]
    assert "null_count" in result["details"]["columns_with_differences"]["profit"]


def test_assert_reconciled_message(source_df, target_df, recon_config):
    with pytest.raises(AssertionError, match="row_count"):
        assert_reconciled(reconcile(source_df, target_df.iloc[:-1], recon_config))


def test_source_matches_sqlserver_target(source_df, sqlserver_engine, recon_config):
    target = read_target_table(sqlserver_engine, recon_config["table"])
    assert_reconciled(reconcile(source_df, target, recon_config))

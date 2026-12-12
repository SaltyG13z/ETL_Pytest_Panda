import pandas as pd
import pytest
import sqlalchemy as sal

from transformation.data_validations import validate_from_config
from transformation.test_etl import load_clean_data_to_sql_expression


def test_empty_config_does_not_pass():
    with pytest.raises(ValueError):
        validate_from_config(pd.DataFrame({"a": [1]}), {})


def test_unknown_rule_is_rejected():
    with pytest.raises(ValueError, match="unsupported"):
        validate_from_config(pd.DataFrame({"a": [1]}), {"a": {"nonnull": True}})


def test_null_and_duplicate_fail():
    df = pd.DataFrame({"a": [1, 1, None]})
    with pytest.raises(ValueError):
        validate_from_config(df, {"a": {"not_null": True}})
    with pytest.raises(ValueError):
        validate_from_config(df.dropna(), {"a": {"unique": True}})


def test_valid_frame_passes():
    df = pd.DataFrame({"a": [1, 2]})
    assert validate_from_config(df, {"a": {"not_null": True, "dtype": "int64"}}) is True


def test_load_is_idempotent(tmp_path):
    csv = tmp_path / "orders.csv"
    pd.DataFrame({"order_id": [1, 2]}).to_csv(csv, index=False)
    engine = sal.create_engine("sqlite://")
    load_clean_data_to_sql_expression(csv, engine=engine)
    load_clean_data_to_sql_expression(csv, engine=engine)
    with engine.connect() as conn:
        assert conn.execute(sal.text("SELECT COUNT(*) FROM orders")).scalar() == 2
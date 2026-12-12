import json

import pandas as pd
import pytest
import sqlalchemy as sal

from transformation.data_reconciliation import get_sqlserver_engine

PROCESSED_CSV = "data/processed/clean_toy_orders.csv"


@pytest.fixture
def recon_config():
    with open("contracts/reconciliation_config.json") as cf:
        return json.load(cf)


@pytest.fixture
def source_df():
    return pd.read_csv(PROCESSED_CSV)


@pytest.fixture
def sqlite_target_engine(source_df, recon_config):
    """In-memory SQLite stand-in for the target, loaded the same way as the ETL load."""
    engine = sal.create_engine("sqlite://")
    source_df.to_sql(recon_config["table"], engine, index=False)
    yield engine
    engine.dispose()


@pytest.fixture
def sqlserver_engine():
    """Real SQL Server Express engine; skips when it is not reachable."""
    try:
        engine = get_sqlserver_engine()
        with engine.connect():
            pass
    except Exception as exc:
        pytest.skip(f"SQL Server Express not available: {type(exc).__name__}")
    yield engine
    engine.dispose()

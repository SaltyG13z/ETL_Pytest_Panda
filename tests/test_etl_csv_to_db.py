import pytest
import pandas as pd
import json

from transformation.data_validations import validate_from_config
from transformation import test_etl as t

@pytest.fixture
def processed_df():
    my_dataframe = pd.read_csv("data/processed/clean_toy_orders.csv")
    # Identify duplicate values in the DataFrame
    duplicates = my_dataframe[my_dataframe.duplicated()]
    print(f"Found {len(duplicates)} duplicate rows.")
    if not duplicates.empty:
        print("Duplicate rows:")
        print(duplicates)
    return my_dataframe

@pytest.fixture
def config_data():
    with open("contracts/validation_config.json") as cf:
        return json.load(cf)

def test_config_driven_validation(processed_df, config_data):
    assert validate_from_config(processed_df, config_data) == True    
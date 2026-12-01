import os
import subprocess
import pandas as pd
import sqlalchemy as sal
from pathlib import Path 
from transformation.data_utils import (
    calculate_order_totals,
    clean_currency,
    map_states,
    normalize_column_names,
)

RAW_DATA_PATH = Path("data/raw/toy_orders.csv")
PROCESSED_DATA_PATH = Path("data/processed/clean_toy_orders.csv")

def extract_data():
    print("Extracting data from Kaggle...")
    os.makedirs("data/raw", exist_ok=True)

    subprocess.run(
        [
            "kaggle",
            "datasets",
            "download",
            "salvadormgarza/toy-orders",
            "-f",
            "toy_orders.csv",
            "-p",
            "data/raw",
            "--unzip",
        ],
        check=True,
    )

# Function to transform raw data into a clean format
def transform_data(input_path, output_path):
    # Read the orders data from CSV and handle specific missing value indicators as NaN
    df = pd.read_csv(input_path, na_values=["not available", "unknown"])
    
    print("Initial missing values per column:")
    print(df.isnull().sum())    
    
    # Display rows with any missing values for inspection
    print(df[df.isnull().any(axis=1)])

    df[df.isnull().any(axis=1)]
    #df = df.dropna()  # uncomment this line to drop rows with any missing values 

    print(f"Initial duplicate count: {df.duplicated().sum()}")
    df = df.drop_duplicates()
    print(f"Duplicate count after dropping duplicates: {df.duplicated().sum()}")

    df = normalize_column_names(df)
    df["state"] = map_states(df["state"])

    
    df = df[df["order_id"].notna()] # Ensure all order IDs are present
    df = df[df["order_date"].notna()]

    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    assert pd.api.types.is_datetime64_any_dtype(df["order_date"])
    assert df["order_date"].notna().all()

    df = df[df["order_date"] <= pd.Timestamp.now()]
    df["cost_price"] = clean_currency(df["cost_price"])
    df['cost_price'] = pd.to_numeric(df['cost_price'], errors='coerce') 
    df["list_price"] = clean_currency(df["list_price"])
    df['list_price'] = pd.to_numeric(df['list_price'], errors='coerce') 

    df = calculate_order_totals(df)  # Calculate order totals
    df = df[df["discount"].notna()] # Ensure all discounts are present
    df = df[df["profit"].notna()] # Ensure all profits are present
    df = df.drop(columns=["cost_price", "discount_percent"])

    print(f"Initial duplicate count: {df.duplicated().sum()}")
    df = df.drop_duplicates()
    print(f"Duplicate count after dropping duplicates: {df.duplicated().sum()}")

    # Print the final cleaned DataFrame for inspection
    print(df)
    print(df.dtypes, "Final cleaned DataFrame dtypes")

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)

from pathlib import Path
import pandas as pd
import sqlalchemy as sal

def load_clean_data_to_sql_expression(processed_data_path, sql_expression=None):
    # 1. Fix the connection URL with proper string quotes
    connection_url = sal.engine.URL.create(
        "mssql+pyodbc", 
        host=r"localhost\SQLEXPRESS", 
        database="master", 
        query={ 
            "driver": "ODBC Driver 17 for SQL Server", 
            "trusted_connection": "yes", 
            "TrustServerCertificate": "yes", 
        }, 
    )
    engine = sal.create_engine(connection_url)
    table_name = Path(processed_data_path).stem 
    
    # 2. Read the CSV outside of the SQL transaction block
    df = pd.read_csv(processed_data_path)
    print(f"Loading data from {processed_data_path} into table {table_name}...")
    print(df.head())
    
    # 3. Write data using engine.begin()
    with engine.begin() as conn:
        df.to_sql(table_name, conn, if_exists="append", index=False)
        
    # 4. Run verification outside engine.begin() using a standard connection
    if sql_expression:
        print(f"Running verification query: {sql_expression}")
        with engine.connect() as conn:
            result_df = pd.read_sql(sal.text(sql_expression), conn)
            print(result_df.head())

 
# Test functions for data extraction from Kaggle
def test_extract_data():
    # Extract new dataset from Kaggle 
    extract_data() 
    assert RAW_DATA_PATH.exists()

# Test functions for data transformation
def test_transform_data():
    # Transform the raw dataset into a clean format
    transform_data(RAW_DATA_PATH, PROCESSED_DATA_PATH)

    assert PROCESSED_DATA_PATH.exists()

    transformed = pd.read_csv(PROCESSED_DATA_PATH)

    assert transformed["order_id"].notna().all() # Ensure all order IDs are present
    assert transformed["discount"].notna().all() # Ensure all discounts are present
    assert transformed["sale_price"].notna().all() # Ensure all sale prices are present
    assert transformed["profit"].notna().all() # Ensure all profits are present

# Main execution for data extraction and transformation
if __name__ == "__main__":
    extract_data()
    print("Data extraction complete.")
    transform_data(RAW_DATA_PATH, PROCESSED_DATA_PATH)
    print("Data transformation complete.")
    load_clean_data_to_sql_expression(PROCESSED_DATA_PATH, "SELECT * FROM clean_toy_orders")
    print("Data loading complete.")

    print("Data extraction and transformation complete.")
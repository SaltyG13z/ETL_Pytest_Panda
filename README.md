 # Toy Orders Data Validation Framework

## 📌 Overview

This project simulates a real-world ETL pipeline and implements an ETL data validation framework to ensure data quality and integrity is achieved using ETL testing techniques. Once the code is uploaded to SQL Server Express 2025. Further analysis can be done via SQL Server Management Studio using SQL.

The framework validates a custom toy sales dataset that is automatically downloaded and extracted from Kaggle is extracted via Python code. It uses Python, Pandas, and Pytest to finally SQLAlchemy to upload the data table via ODBC to an SQL Server 2025 Express is a free edition of Microsoft's relational database engine designed for learning, development.
 

---

## 🧠 Problem Statement

Preparing correct data pipelines is important for businesses. Poor data entry, corrupt and missing records and system failures cause delays leading to poor data quality (nulls, duplicates, invalid values) these errors can lead to incorrect analytics and business decisions that cause income loss, poor customer experience and transaction delays.

This project ensures:

- Clean and reliable data with no record loss
- Automated validation before data consumption

---

## 🏗️ Architecture

Extract Raw Data (toy_orders.csv) → Transformation → Processed Data → Pytest Validation (clean_toy_orders.csv) → Load into SQL Server Express 2025 (via SQLAlchemy/ODBC)

---

## ⚙️ Tech Stack

- Python
- Pandas
- Pytest
- SQLAlchemy 

---

## 🔄 Workflow

1. Download and extract raw dataset from Kaggle to (data/raw/toy_orders.csv). Dataset is available at https://www.kaggle.com/datasets/salvadormgarza/toy-orders
2. Perform transformation:
   - Update null values but do not delete records
   - Remove duplicates
   - Apply business validation rules

3. Save processed dataset under data/processed/clean_toy_orders.csv
4. Run Pytest automated validation tests
5. Load transformed dataset to SQL Server Express for further analysis

---

## 🧪 Validation Checks

- Null value conversion but not deletion
- Duplicate record removed validation
- Business rule validation driven by a JSON contract (contracts/validation_config.json)
- Modular decomposition of logic using custom functions in data utilities file.
- Source vs target reconciliation (processed CSV vs the loaded SQL table), driven by contracts/reconciliation_config.json: row counts, schema/columns, composite-key match and duplicates (order_id alone repeats in the data), column-level value comparison with numeric tolerance, and per-column checksums (null counts and sums). Mismatches are reported per check and column with example keys.

---

## 📂 Project Structure

```
ETL_Pytest_Panda/
│
├── contracts/
│   ├── validation_config.json
│   ├── reconciliation_config.json
├── data/
│   ├── raw/
│   ├── processed/
├── transformation/
│   ├── data_utils.py
│   ├── data_validations.py
│   ├── data_reconciliation.py
│   ├── test_etl.py
├── tests/
│   ├── test_conftest.py
│   ├── conftest.py
│   ├── test_reconciliation.py
│   ├── test_etl_csv_to_db.py
|   |── test_validations_and_load.py
├── pytest.ini
├── LICENSE
├── README.md
```

---

## ▶️ How to Run Locally

```python
python -m transformation.test_etl
pytest
```

Run only the reconciliation tests (the SQL Server one needs the table loaded by `python -m transformation.test_etl` and skips otherwise):

```bash
pytest tests/test_reconciliation.py -v -rs
```


---

## 💡 Key Highlights

- Config-driven validation framework
- Reusable pytest fixtures and panda validation functions
- End-to-end ETL testing simulation
- SQL Express 2025 integration for further SQL testing
- Reconciliation tests run against an in-memory SQLite target; the SQL Server test skips automatically when the instance is unreachable

---

## 🚀 Future Enhancements

- Integration with CI/Pipelines (Jenkins or GitHub actions via Docker)
- Integration with PostgreSQL / Snowflake
- Dashboard for validation reports

---

## 👤 Author

Sal Garza (Lifetime Learner always adapting to change and evolving)

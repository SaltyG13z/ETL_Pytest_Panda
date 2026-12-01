def validate_from_config(df, config):
    results = []
    """Validate a dataframe using rules supplied in a configuration mapping."""
    for column, rules in config.items():
        if column not in df.columns:
            raise KeyError(f"Column '{column}' is missing")

        if isinstance(rules, dict):
            if rules.get("required", False):
                if df[column].isna().any():
                    raise ValueError(f"Column '{column}' contains missing values")

            if "dtype" in rules:
                expected_dtype = rules["dtype"]
                if str(df[column].dtype) != str(expected_dtype):
                    raise TypeError(
                        f"Column '{column}' has dtype '{df[column].dtype}', "
                        f"expected '{expected_dtype}'"
                    )

            if rules.get("not_null"):
                result = df[column].isnull().sum() == 0
                if not result:
                    raise ValueError(f"Column '{column}' contains null values")
            
            # Check for uniqueness if specified in the rules
            if rules.get("unique"): 
                result = df[column].duplicated().sum() # Count of duplicate values in the column
                if result > 0:  #
                    raise ValueError(f"Column '{column}' contains {result} duplicate values")
                else:
                    results.append(True)
                 

    return all(results)
  


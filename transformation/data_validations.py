SUPPORTED_RULES = {"required", "not_null", "dtype", "unique"}


def validate_from_config(df, config):
    """Validate a dataframe using rules supplied in a configuration mapping.

    Raises on the first failing rule. Returns True only if at least one rule
    was configured and every configured rule was actually checked and passed.
    """
    if not config:
        raise ValueError("Validation config is empty; no checks would run")

    results = []
    for column, rules in config.items():
        if column not in df.columns:
            raise KeyError(f"Column '{column}' is missing")
        if not isinstance(rules, dict) or not rules:
            raise ValueError(f"Column '{column}' has no validation rules")

        unknown = set(rules) - SUPPORTED_RULES
        if unknown:
            raise ValueError(f"Column '{column}' has unsupported rules: {sorted(unknown)}")

        if rules.get("required") or rules.get("not_null"):
            nulls = int(df[column].isna().sum())
            if nulls:
                raise ValueError(f"Column '{column}' contains {nulls} missing values")
            results.append(True)

        if "dtype" in rules:
            if str(df[column].dtype) != str(rules["dtype"]):
                raise TypeError(
                    f"Column '{column}' has dtype '{df[column].dtype}', "
                    f"expected '{rules['dtype']}'"
                )
            results.append(True)

        if rules.get("unique"):
            duplicates = int(df[column].duplicated().sum())
            if duplicates:
                raise ValueError(f"Column '{column}' contains {duplicates} duplicate values")
            results.append(True)

    if not results:
        raise ValueError("No validation rules were evaluated")
    return all(results)
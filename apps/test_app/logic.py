"""Pure Python rules for test_app. No Snowflake imports, so it is unit-tested offline."""
import pandas as pd

EDITABLE = ["RESULT", "TESTED_ON"]


def env_from_db(app_db: str) -> str:
    """'<ENV>_STREAMLIT_DB' -> '<ENV>'. Strips quotes, upper-cases."""
    name = app_db.strip('"').upper()
    if "_" not in name:
        raise ValueError(f"Unexpected app database name: {app_db!r}")
    return name.split("_", 1)[0]


def gold_table(env: str, schema: str = "QUALITY", table: str = "ENV_CHECK") -> str:
    """Gold source for an environment: '<ENV>_GOLD_ENRICHED.<schema>.<table>'."""
    return f"{env.upper()}_GOLD_ENRICHED.{schema}.{table}"


def changed_rows(original: pd.DataFrame, edited: pd.DataFrame, cols=EDITABLE) -> pd.DataFrame:
    """Rows of `edited` where any editable column differs from `original` (same row order)."""
    a = original[cols].astype(str).reset_index(drop=True)
    b = edited[cols].astype(str).reset_index(drop=True)
    return edited.reset_index(drop=True)[(a != b).any(axis=1)]
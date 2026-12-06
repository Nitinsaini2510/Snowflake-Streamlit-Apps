"""Offline tests for test_app/logic.py (no Snowflake needed)."""
import importlib.util
import pathlib

import pandas as pd
import pytest

APP = pathlib.Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("test_app_logic", APP / "logic.py")
logic = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(logic)


@pytest.mark.parametrize(
    "db, env",
    [("DEV_STREAMLIT_DB", "DEV"), ('"TEST_STREAMLIT_DB"', "TEST"), ("prod_streamlit_db", "PROD")],
)
def test_env_from_db(db, env):
    assert logic.env_from_db(db) == env


def test_env_from_db_rejects_bad_name():
    with pytest.raises(ValueError):
        logic.env_from_db("NOUNDERSCORE")


def test_gold_table():
    assert logic.gold_table("test") == "TEST_GOLD_ENRICHED.QUALITY.ENV_CHECK"


def test_changed_rows_only_returns_edits():
    orig = pd.DataFrame(
        {"BATCH_ID": ["B1", "B2"], "RESULT": ["PASS", "FAIL"], "TESTED_ON": ["2026-12-01", "2026-12-02"]}
    )
    edit = orig.copy()
    edit.loc[1, "RESULT"] = "PASS"
    out = logic.changed_rows(orig, edit)
    assert out["BATCH_ID"].tolist() == ["B2"]


def test_changed_rows_none():
    orig = pd.DataFrame({"BATCH_ID": ["B1"], "RESULT": ["PASS"], "TESTED_ON": ["2026-12-01"]})
    assert logic.changed_rows(orig, orig.copy()).empty
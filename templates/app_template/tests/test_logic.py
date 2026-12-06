"""Template tests. Rename the module name below when you copy the template."""
import importlib.util
import pathlib

APP = pathlib.Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("app_template_logic", APP / "logic.py")
logic = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(logic)


def test_env_from_db():
    assert logic.env_from_db("DEV_STREAMLIT_DB") == "DEV"

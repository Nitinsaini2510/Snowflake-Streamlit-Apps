"""Structural checks every app must pass."""
import pathlib
import re

APP = pathlib.Path(__file__).resolve().parents[1]
BANNED = re.compile(r"\b(DEV|TEST|PROD)_[A-Z_]*(DB|ENRICHED)\b", re.IGNORECASE)


def test_required_files_exist():
    for f in ("snowflake.yml", "streamlit_app.py", "environment.yml"):
        assert (APP / f).exists(), f"missing {f}"


def test_snowflake_yml_is_parameterised():
    txt = (APP / "snowflake.yml").read_text(encoding="utf-8")
    assert "ctx.env.SF_DB" in txt and "ctx.env.SF_SCHEMA" in txt


def test_every_python_module_is_shipped():
    txt = (APP / "snowflake.yml").read_text(encoding="utf-8")
    for py in APP.glob("*.py"):
        assert py.name in txt, f"{py.name} missing from snowflake.yml artifacts"


def test_no_hardcoded_environment_databases():
    hits = [
        f"{f.name}:{n}"
        for f in [*APP.glob("*.py"), *APP.glob("sql/*.sql")]
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1)
        if BANNED.search(line)
    ]
    assert not hits, f"Hardcoded environment DB names at {hits}"
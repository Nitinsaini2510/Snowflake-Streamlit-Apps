"""Pure Python rules for this app. Keep Snowflake calls out of here so it tests offline."""


def env_from_db(app_db: str) -> str:
    """'<ENV>_STREAMLIT_DB' -> '<ENV>'."""
    return app_db.strip('"').upper().split("_", 1)[0]

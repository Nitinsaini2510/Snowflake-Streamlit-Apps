"""New app. Copy templates/app_template to apps/<your_app>/ (lower_snake_case folder name).

Rules:
- never name a database; the app runs inside <ENV>_STREAMLIT_DB.APPS
- writeback tables go in sql/ and live in APPS; gold is read-only
"""
import streamlit as st
from snowflake.snowpark.context import get_active_session

from logic import env_from_db

session = get_active_session()
env = env_from_db(session.get_current_database())

st.title("New App")
st.metric("Environment", env)

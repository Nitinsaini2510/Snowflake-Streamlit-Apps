"""CI/CD + security test app.

1) Override: read gold, edit in the app, save to the APPS schema (should SUCCEED).
2) Gold protection: try to UPDATE gold from the app (should be BLOCKED).

No database names in code: the app runs inside <ENV>_STREAMLIT_DB.APPS and derives
the gold source from the env prefix (see logic.py).
"""
import streamlit as st
from snowflake.snowpark.context import get_active_session

from logic import changed_rows, env_from_db, gold_table

VERSION = "v1"

session = get_active_session()
env = env_from_db(session.get_current_database())
gold = gold_table(env)

st.title(f"CI/CD Test App STREAMLIT  - {VERSION}")
c1, c2 = st.columns(2)
c1.metric("Environment", env)
c2.metric("Signed in as", session.sql("SELECT CURRENT_USER()").collect()[0][0])

# ---------------------------------------------------------------- 1) override
st.subheader("1. Override data (saved to APPS, gold untouched)")
merged = session.sql(f"""
    WITH latest AS (
        SELECT * FROM ENV_CHECK_OVERRIDE
        QUALIFY ROW_NUMBER() OVER (PARTITION BY BATCH_ID ORDER BY SAVED_AT DESC) = 1
    )
    SELECT g.ENV_LABEL, g.BATCH_ID,
           COALESCE(o.RESULT, g.RESULT)       AS RESULT,
           COALESCE(o.TESTED_ON, g.TESTED_ON) AS TESTED_ON,
           o.BATCH_ID IS NOT NULL             AS OVERRIDDEN
    FROM {gold} g
    LEFT JOIN latest o ON o.BATCH_ID = g.BATCH_ID
    ORDER BY g.BATCH_ID
""").to_pandas()

edited = st.data_editor(
    merged,
    hide_index=True,
    disabled=["ENV_LABEL", "BATCH_ID", "OVERRIDDEN"],
    column_config={"RESULT": st.column_config.SelectboxColumn(options=["PASS", "FAIL", "HOLD"])},
)
if st.button("Save overrides", type="primary"):
    changed = changed_rows(merged, edited)
    for r in changed.itertuples():
        session.sql(
            "INSERT INTO ENV_CHECK_OVERRIDE (ENV_LABEL, BATCH_ID, RESULT, TESTED_ON, SAVED_BY) "
            "VALUES (?, ?, ?, ?, CURRENT_USER())",
            params=[r.ENV_LABEL, r.BATCH_ID, r.RESULT, str(r.TESTED_ON)],
        ).collect()
    if len(changed):
        st.success(f"Saved {len(changed)} override(s) to APPS.ENV_CHECK_OVERRIDE")
        st.rerun()
    else:
        st.info("No changes")

# ---------------------------------------------------------------- 2) gold protection
st.subheader("2. Gold protection test")
st.caption(f"Tries to UPDATE {gold} from inside the app. Expected: blocked.")
if st.button("Try to change gold"):
    try:
        session.sql(f"UPDATE {gold} SET RESULT = 'HACKED' WHERE 1 = 0").collect()
        st.error("NOT PROTECTED: the app was allowed to update gold. Check grants.")
    except Exception as e:  # expected: insufficient privileges
        st.success("Protected: gold cannot be changed from the app.")
        st.code(str(e).splitlines()[0])
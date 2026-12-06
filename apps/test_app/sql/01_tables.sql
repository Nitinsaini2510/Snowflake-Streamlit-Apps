-- Writeback table in the app's own schema (<ENV>_STREAMLIT_DB.APPS).
-- Same columns as <ENV>_GOLD_ENRICHED.QUALITY.ENV_CHECK + audit columns. Gold is never edited.
-- CI runs this before each deploy; IF NOT EXISTS keeps existing overrides.
CREATE TABLE IF NOT EXISTS <% db %>.<% schema %>.ENV_CHECK_OVERRIDE (
    ENV_LABEL VARCHAR,
    BATCH_ID VARCHAR,
    RESULT VARCHAR,
    TESTED_ON DATE,
    SAVED_BY VARCHAR,
    SAVED_AT TIMESTAMP_LTZ DEFAULT CURRENT_TIMESTAMP()
);
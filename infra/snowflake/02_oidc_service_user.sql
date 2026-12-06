-- =====================================================================
-- 02_oidc_service_user.sql  (Platform, one-time per account)
-- One service user per GitHub Environment (test / prod). No passwords or keys.
-- DEV has no service user: developers build there in Snowsight; CI never deploys to DEV.
-- SUBJECT = GitHub immutable format: repo:<owner>@<owner_id>/<repo>@<repo_id>:environment:<env>
--   owner_id 319374825, repo_id 1483479541  (api.github.com/repos/Nitinsaini2510/Snowflake-Streamlit-Apps)
-- If a run fails with error 394729, the message shows the real subject:
--   ALTER USER <user> SET WORKLOAD_IDENTITY = (TYPE = OIDC
--     ISSUER = 'https://token.actions.githubusercontent.com' SUBJECT = '<subject from error>');
-- Run as ACCOUNTADMIN.
-- =====================================================================
USE ROLE ACCOUNTADMIN;

CREATE USER IF NOT EXISTS SVC_STREAMLIT_CICD_TEST
  TYPE = SERVICE
  DEFAULT_ROLE = STREAMLIT_DEPLOY_NONPROD
  DEFAULT_WAREHOUSE = STREAMLIT_NONPROD_WH
  WORKLOAD_IDENTITY = (
    TYPE = OIDC
    ISSUER = 'https://token.actions.githubusercontent.com'
    SUBJECT = 'repo:Nitinsaini2510@319374825/Snowflake-Streamlit-Apps@1483479541:environment:test'
  )
  COMMENT = 'GitHub Actions -> TEST';

CREATE USER IF NOT EXISTS SVC_STREAMLIT_CICD_PROD
  TYPE = SERVICE
  DEFAULT_ROLE = STREAMLIT_DEPLOY_PROD
  DEFAULT_WAREHOUSE = STREAMLIT_PROD_WH
  WORKLOAD_IDENTITY = (
    TYPE = OIDC
    ISSUER = 'https://token.actions.githubusercontent.com'
    SUBJECT = 'repo:Nitinsaini2510@319374825/Snowflake-Streamlit-Apps@1483479541:environment:prod'
  )
  COMMENT = 'GitHub Actions -> PROD';

-- DEFAULT_ROLE does not grant the role
GRANT ROLE STREAMLIT_DEPLOY_NONPROD TO USER SVC_STREAMLIT_CICD_TEST;
GRANT ROLE STREAMLIT_DEPLOY_PROD    TO USER SVC_STREAMLIT_CICD_PROD;

-- Check:
-- DESC USER SVC_STREAMLIT_CICD_TEST;  DESC USER SVC_STREAMLIT_CICD_PROD;

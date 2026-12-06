# Combined guide

## 1. How it works
```
Snowsight Git workspace (DEV)        GitHub                                   Snowflake
build + run app in DEV               
feature/CP-<id>-<desc>  --push-->  PR to dev  (CI, review only - no deploy)
                                   PR dev->main "CP-<id>" (CI)  --merge-->  Actions --> TEST_STREAMLIT_DB.APPS
                                                                     --approve--> PROD_STREAMLIT_DB.APPS
```
- **DEV** is where developers build and run the app (Snowsight). CI never deploys to DEV.
- **Source data** is read from `<ENV>_GOLD_ENRICHED` and never edited.
- **Writeback / override tables** live in `<ENV>_STREAMLIT_DB.APPS`, defined in `apps/<app>/sql/`.
- **No database names in code.** The app derives `<ENV>` from the database it runs in. CI injects DB/schema per environment.
- **Login is OIDC.** No passwords or keys in GitHub. There is one service user per GitHub Environment.

## 2. Who owns what
| Area | Owner |
|---|---|
| `.github/`, `infra/`, `scripts/`, `templates/` | Platform |
| `apps/<app>/` | Use-case team for that app |

## 3. Roles
| Role | Used by | Can do |
|---|---|---|
| `STREAMLIT_DEPLOY_NONPROD` | Developers (Snowsight DEV), `SVC_STREAMLIT_CICD_TEST` | Create apps/tables in DEV + TEST `APPS`; read DEV/TEST gold |
| `STREAMLIT_DEPLOY_PROD` | `SVC_STREAMLIT_CICD_PROD` | Create apps/tables in PROD `APPS`; read PROD gold |
| `DATA_ANALYST_NONPROD` / `_PROD` | App users | Open apps, read gold |

Apps run with **owner's rights** (the deploy role), so users don't need direct table grants to write back.

## 4. GitHub Environments
Settings > Environments. The names must be exactly these (they are part of the OIDC subject).

| Variable | `test` | `prod` |
|---|---|---|
| `SNOWFLAKE_ACCOUNT` | `GRSYMJM-YR37702` | same |
| `SF_DB` | `TEST_STREAMLIT_DB` | `PROD_STREAMLIT_DB` |
| `SF_SCHEMA` | `APPS` | `APPS` |
| `SF_WH` | `STREAMLIT_NONPROD_WH` | `STREAMLIT_PROD_WH` |
| `SF_ROLE` | `STREAMLIT_DEPLOY_NONPROD` | `STREAMLIT_DEPLOY_PROD` |
| Protection | Deployment branch `main` | Branch `main` + **Required reviewers** |

No `dev` environment is needed: nothing deploys to DEV from GitHub.

## 5. Branch protection
| Branch | Rules |
|---|---|
| `dev` | Require PR, required status check `CI / checks` |
| `main` | Require PR, `CI / checks`, Code Owners review, linear history |

## 6. Executive brief (3 slides)
**Slide 1: The problem.** Streamlit apps are built in Snowsight DEV but promoted by hand. There is no review, no audit trail and no rollback, and DB names are hardcoded per environment.

**Slide 2: The solution.** Develop in Snowsight DEV on a feature branch, then PR to `dev` (review), then a `CP-` PR to `main`. GitHub Actions deploys with the Snowflake CLI and OIDC: `main` to TEST, then PROD after approval. One parameterised codebase serves all environments. Gold stays read-only, and overrides go to the app schema.

**Slide 3: Controls and next steps.** Controls: CI gates (lint, tests, hardcoded-DB scan, secret scan), CP- naming, Code Owners, PROD approval, rollback by commit/tag, and secretless login. Next: onboard the Grocery Planner, and replicate the infra SQL in the Blackmores account.

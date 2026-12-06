# snowflake-streamlit-apps

Streamlit in Snowflake apps: develop in **Snowsight (DEV)**, review in **GitHub**, deploy to **TEST / PROD** with GitHub Actions, the Snowflake CLI and OIDC.

```
Snowsight DEV (feature/*) --PR--> dev (review only) --PR "CP-<id>"--> main --> TEST --approve--> PROD
```

Full guide: [docs/GUIDE.md](docs/GUIDE.md)

## Repo layout
| Path | Purpose |
|---|---|
| `apps/<app>/` | One folder per app: `snowflake.yml`, `environment.yml`, `streamlit_app.py`, `logic.py`, `sql/`, `tests/` |
| `templates/app_template/` | Copy to `apps/<new_app>/` to onboard a new app |
| `infra/snowflake/` | One-time Snowflake bootstrap (environments, roles, OIDC users) |
| `.github/workflows/ci.yml` | PR checks. Never touches Snowflake |
| `.github/workflows/deploy.yml` | Detects changed apps; merge to `main` deploys TEST, then PROD after approval |
| `.github/workflows/_deploy_app.yml` | Deploys one app to one environment |
| `scripts/deploy_local.ps1` | Deploy an app to a DEV sandbox from your laptop |

## Day-to-day
1. Snowsight > Workspaces > your Git workspace > **Changes** > branch **dev** > **Pull**.
2. **+ New** branch `feature/CP-<id>-<desc>`.
3. Build and run the app in DEV (your working copy in `DEV_STREAMLIT_DB.APPS`). Writeback tables go in `apps/<app>/sql/`, and in DEV you create them once with role `STREAMLIT_DEPLOY_NONPROD`.
4. **Changes > Commit message > Push**.
5. GitHub: open a PR from your feature branch to `dev`. When CI is green, merge. Nothing deploys; `dev` holds reviewed code.
6. When ready to release, open a PR from `dev` to `main` titled `CP-<id> ...` and merge it. This deploys to **TEST**, then **Review deployments > Approve** deploys to **PROD**.

## New app
Copy `templates/app_template/` to `apps/<lower_snake_name>/`, rename the template's test module, and follow the day-to-day steps above. The pipeline picks up the new folder automatically.

## Rollback
**Actions > Deploy > Run workflow** on branch `main`. Set `app` to the folder name and `ref` to the last good commit SHA or tag. TEST redeploys, then approve PROD when prompted.

Tag PROD releases as `<app>-vX.Y.Z` so you can roll back by tag.

## Hotfix
Branch `hotfix/CP-<id>-<desc>` from `main`, open a PR to `main` titled `CP-<id>`, merge and approve PROD. Then open a PR from `main` back to `dev` so the branches stay in sync.

## Troubleshooting
| Symptom | Fix |
|---|---|
| Error **394729** (subject not recognised) | Copy the subject from the error, then `ALTER USER SVC_STREAMLIT_CICD_<ENV> SET WORKLOAD_IDENTITY = (TYPE=OIDC ISSUER='https://token.actions.githubusercontent.com' SUBJECT='<value>');` |
| `Insufficient privileges` on deploy | Re-run the grants in `infra/snowflake/01_env_objects_and_roles.sql` |
| App can't write to its table | The table must be owned by the deploy role. Create it via `sql/` (CI) or with `STREAMLIT_DEPLOY_NONPROD` (DEV), never with ACCOUNTADMIN |
| Deploy didn't run after merge | Only changes under `apps/**` trigger it. Use **Run workflow** instead |
| PROD didn't wait for approval | The `prod` environment is missing **Required reviewers** |

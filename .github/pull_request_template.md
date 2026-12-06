## What changed
<!-- One or two lines. Which app? -->

App folder: `apps/<app>/`

## Checklist
- [ ] Built and tested in Snowsight DEV (feature branch)
- [ ] No hardcoded database names (`DEV_/TEST_/PROD_...`) in code or SQL
- [ ] New tables/views are in `sql/` and idempotent (`CREATE ... IF NOT EXISTS` / `CREATE OR REPLACE VIEW`)
- [ ] Writeback tables live in the app schema (`APPS`), never in `*_GOLD_ENRICHED`
- [ ] `logic.py` changes have tests in `tests/`
- [ ] Promotion PR to `main`: title starts with `CP-<id>` and source branch is `dev`

## How to verify
<!-- Steps a reviewer can follow in DEV/TEST -->

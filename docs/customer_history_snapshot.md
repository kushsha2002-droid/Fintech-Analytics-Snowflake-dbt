# Customer history — SCD Type 2 snapshot lab

Status: implementation committed; live Snowflake execution pending.

An opt-in source view reads the original customer dimension and simulates a tier change for customer C0001. A separate dbt snapshot uses the check strategy and customer_id as its unique key, comparing country, customer_tier and signup_date. No original seeds, fact tables or dashboard relations are modified.

The synthetic source lacks a reliable update timestamp. The snapshot timestamps represent observed state at execution time, not actual customer event times. The snapshot cannot recover changes between runs and this lab does not simulate hard deletes.

## Expected results

| Phase | Versions | Distinct customers | Current | Historical |
| --- | ---: | ---: | ---: | ---: |
| Baseline | 500 | 500 | 500 | 0 |
| Upgrade | 501 | 500 | 500 | 1 |
| Replay upgrade | 501 | 500 | 500 | 1 |

C0001 changes from standard to premium; the old version's dbt_valid_to equals the new version's dbt_valid_from. The new version has NULL dbt_valid_to. The test checks counts, version uniqueness, one current row per customer, current attributes, contiguous validity windows and the specific tier change.

## Execution

Run against the existing development target with its original customer dimension populated. Enable only the snapshot lab. The snapshot must not already contain history for the initial baseline; if rerunning an already completed lab, inspect the existing history before attempting to reset. Snapshots preserve history and are not reset by --full-refresh.

```powershell
dbt build --select tag:snapshot_lab --profiles-dir "$HOME\.dbt-fintech" --vars "{enable_snapshot_lab: true, snapshot_lab_phase: baseline}"
dbt build --select tag:snapshot_lab --profiles-dir "$HOME\.dbt-fintech" --vars "{enable_snapshot_lab: true, snapshot_lab_phase: upgrade}"
dbt build --select tag:snapshot_lab --profiles-dir "$HOME\.dbt-fintech" --vars "{enable_snapshot_lab: true, snapshot_lab_phase: upgrade}"
```

Run each command separately and verify the test before continuing. Warehouse compute is consumed. Do not return the simulated source to baseline after the upgrade unless intentionally demonstrating a third version.

Reference: https://docs.getdbt.com/docs/build/snapshots

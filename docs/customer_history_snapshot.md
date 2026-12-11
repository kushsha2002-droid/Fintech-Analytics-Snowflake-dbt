# Customer history — SCD Type 2 snapshot validation

Validated in Snowflake on December 11, 2026.

An opt-in source view reads the original customer dimension and simulates a tier change for customer C0001. A separate dbt snapshot uses the check strategy and customer_id as its unique key, comparing country, customer_tier and signup_date. No original seeds, fact tables or dashboard relations are modified.

The synthetic source lacks a reliable update timestamp. The snapshot timestamps represent observed state at execution time, not actual customer event times. The snapshot cannot recover changes between runs and hard deletes are outside the validation scope.

## Validated results

| Phase | Versions | Distinct customers | Current | Historical |
| --- | ---: | ---: | ---: | ---: |
| Baseline | 500 | 500 | 500 | 0 |
| Upgrade | 501 | 500 | 500 | 1 |
| Replay upgrade | 501 | 500 | 500 | 1 |

C0001 changes from standard to premium; the old version's dbt_valid_to equals the new version's dbt_valid_from. The new version has NULL dbt_valid_to. The test checks counts, version uniqueness, one current row per customer, current attributes, contiguous validity windows and the specific tier change.

## Execution

Run against the existing development target with its original customer dimension populated. The selector enables only the isolated snapshot and its reconciliation test. The snapshot must not already contain history for the initial baseline; if rerunning an existing snapshot, inspect the existing history before attempting to reset. Snapshots preserve history and are not reset by --full-refresh.

```powershell
dbt build --select tag:snapshot_lab --profiles-dir "$HOME\.dbt-fintech" --vars "{enable_snapshot_lab: true, snapshot_lab_phase: baseline}"
dbt build --select tag:snapshot_lab --profiles-dir "$HOME\.dbt-fintech" --vars "{enable_snapshot_lab: true, snapshot_lab_phase: upgrade}"
dbt build --select tag:snapshot_lab --profiles-dir "$HOME\.dbt-fintech" --vars "{enable_snapshot_lab: true, snapshot_lab_phase: upgrade}"
```

Each build must pass reconciliation before the next source state is applied. Warehouse compute is consumed. Do not return the simulated source to baseline after the upgrade unless intentionally demonstrating a third version.

## Recorded execution evidence

Environment: dbt Core 1.13.0-b1, Snowflake adapter 1.12.6, Python 3.12.10, development target. Each targeted build passed the source view, snapshot and reconciliation test with no warnings or errors.

| Build | Total dbt execution time | Components passed |
| --- | ---: | ---: |
| Baseline | 22.52 s | 3/3 |
| Upgrade | 48.35 s | 3/3 |
| Replay upgrade | 53.61 s | 3/3 |

The replay reported SUCCESS 0 for the snapshot and passed reconciliation again.

A read-only query through dbt independently displayed the two customer versions:

```sql
select customer_id, customer_tier, dbt_valid_from, dbt_valid_to,
       case when dbt_valid_to is null then 'Current'
            else 'Historical' end as record_status
from FINTECH_ANALYTICS.DEV.CUSTOMER_HISTORY_SNAPSHOT_LAB
where customer_id = 'C0001'
order by dbt_valid_from;
```

| Customer | Tier | Valid from (displayed minute) | Valid to (displayed minute) | Status |
| --- | --- | --- | --- | --- |
| C0001 | standard | 2026-12-11 11:04 | 2026-12-11 11:06 | Historical |
| C0001 | premium | 2026-12-11 11:06 | NULL | Current |

These timestamps are transcribed to minute precision from the terminal preview, which truncated the remaining digits and did not display a timezone. The passing reconciliation test separately confirms the exact validity-window boundary equality. The original six-model build, customer dimension and dashboards remain separate.

Reference: https://docs.getdbt.com/docs/build/snapshots

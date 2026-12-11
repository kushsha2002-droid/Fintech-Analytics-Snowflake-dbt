# Incremental transaction processing and replay validation

Validated in Snowflake on December 11, 2026.

The original six dbt models, 24 recorded tests, seed data and dashboard relations are unchanged. The isolated incremental model is disabled unless explicitly enabled with a project variable. It reads the validated fact table and writes a separate relation, `FCT_TRANSACTIONS_INCREMENTAL_LAB`.

## Design

The validation scenario simulates an insert and a pending-to-completed update in a synthetic source batch. dbt's incremental materialization uses Snowflake MERGE with transaction_id as the unique key. On incremental runs, a set difference compares candidate rows with the current target and passes only new or changed rows to the merge. There is no reliable ingestion/update timestamp in the original CSV, so transaction_date is not used as a change watermark. This correctly detects the deliberately backdated insert. The comparison still scans the source and target; it is not a claim of source-scan savings or production CDC. Hard deletes are not handled. The candidate relies on the validated baseline's unique, non-null transaction IDs.

## Controlled test cases — validated

| Scenario | Rows | Completed | Failed | Pending | Volume USD | Fee revenue USD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Baseline | 5000 | 4359 | 442 | 199 | 4401594.04 | 66024.17 |
| Apply delta | 5001 | 4361 | 442 | 198 | 4402331.05 | 66035.23 |
| Replay identical delta | 5001 | 4361 | 442 | 198 | 4402331.05 | 66035.23 |

- Insert LAB_TX_0001: 2025-01-15, customer C0311, completed card, $100 volume and $1.50 fee.
- Update T03837: existing pending card for $637.01 becomes completed, fee $9.56.
- Replay: no new rows or financial changes. The candidate EXCEPT target should produce zero rows.
- The singular dbt test reconciles integer cents, counts, uniqueness, unchanged baseline rows and both delta records.

## Execution

Use the existing local dbt environment and project profile, not the dashboard's read-only analytics role. Confirm the target is the intended development schema with the existing fact table. The selector targets the incremental model and its reconciliation test without rebuilding upstream relations.

```powershell
dbt build --select fct_transactions_incremental_lab --full-refresh --profiles-dir "$HOME\.dbt-fintech" --vars "{enable_incremental_lab: true, incremental_lab_phase: baseline}"
dbt build --select fct_transactions_incremental_lab --profiles-dir "$HOME\.dbt-fintech" --vars "{enable_incremental_lab: true, incremental_lab_phase: delta}"
dbt build --select fct_transactions_incremental_lab --profiles-dir "$HOME\.dbt-fintech" --vars "{enable_incremental_lab: true, incremental_lab_phase: delta}"
```

The first full-refresh affects only the isolated relation. The subsequent runs use MERGE. Do not run baseline without full-refresh after the delta: the incremental model intentionally does not implement hard deletes. Existing profile credentials remain local. Warehouse compute is consumed during these builds.

## Recorded execution evidence

Environment: dbt Core 1.13.0-b1, Snowflake adapter 1.12.6, Python 3.12.10, development target. All three targeted builds passed both the model and reconciliation test, with zero warnings and errors.

| Build | Total dbt execution time | Model and test |
| --- | ---: | --- |
| Baseline | 4.84 s | 2/2 passed |
| First delta | 5.77 s | 2/2 passed |
| Replay | 5.20 s | 2/2 passed |

Snowflake query history independently confirmed:

| MERGE | Inserted | Updated | Deleted | SQL execution time |
| --- | ---: | ---: | ---: | ---: |
| First delta | 1 | 1 | 0 | 1,186 ms |
| Replay | 0 | 0 | 0 | 1,152 ms |

[Original query-history CSV export](evidence/incremental_merge_history.csv). The SQL execution times are not the full dbt build times and do not establish a performance benchmark.

The exported results were obtained using the following read-only query under an authorized administrative role. Account Usage history can have ingestion latency; adjust the time range for subsequent verification.

```sql
select start_time, query_type, execution_status,
       rows_inserted, rows_updated, rows_deleted,
       total_elapsed_time as execution_ms
from snowflake.account_usage.query_history
where query_type = 'MERGE'
  and query_text ilike '%FCT_TRANSACTIONS_INCREMENTAL_LAB%'
  and start_time >= dateadd(hour, -2, current_timestamp())
order by start_time desc;
```

The reconciliation test confirms that the incremental relation contains 5,001 unique transactions after the delta and replay, with the expected integer-cent totals and unchanged baseline records outside the simulated update. Query history separately establishes that the replay affected zero rows. The original six-model build and dashboards remain separate.

Reference: https://docs.getdbt.com/docs/build/incremental-models

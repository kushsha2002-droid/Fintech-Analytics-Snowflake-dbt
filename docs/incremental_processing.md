# Incremental transaction processing — isolated lab

Status: implementation committed; live dbt execution pending.

The original six dbt models, 24 recorded tests, seed data and dashboard relations are unchanged. This optional lab is disabled unless explicitly enabled with a project variable. It reads the validated fact table and writes a separate relation, `FCT_TRANSACTIONS_INCREMENTAL_LAB`.

## Design

The lab simulates an insert and a pending-to-completed update in a synthetic source batch. dbt's incremental materialization uses Snowflake MERGE with transaction_id as the unique key. On incremental runs, a set difference compares candidate rows with the current target and passes only new or changed rows to the merge. There is no reliable ingestion/update timestamp in the original CSV, so transaction_date is not used as a change watermark. This correctly detects the deliberately backdated insert. The comparison still scans the source and target; it is not a claim of source-scan savings or production CDC. Hard deletes are not handled. The candidate relies on the validated baseline's unique, non-null transaction IDs.

## Controlled test cases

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

Use the existing local dbt environment and project profile, not the dashboard's read-only analytics role. Confirm the target is the intended development schema with the existing fact table. Run only the lab selector (no leading or trailing plus).

```powershell
dbt build --select fct_transactions_incremental_lab --full-refresh --vars "{enable_incremental_lab: true, incremental_lab_phase: baseline}"
dbt build --select fct_transactions_incremental_lab --vars "{enable_incremental_lab: true, incremental_lab_phase: delta}"
dbt build --select fct_transactions_incremental_lab --vars "{enable_incremental_lab: true, incremental_lab_phase: delta}"
```

The first full-refresh affects only the lab relation. The subsequent runs use MERGE. Do not run baseline without full-refresh after the delta: the lab intentionally does not implement hard deletes. Existing profile credentials remain local. Warehouse compute is consumed during these builds.

Use Snowflake query history to inspect the generated MERGE and affected row counts: first delta should insert one and update one; replay should insert/update zero. A passing data test alone establishes output consistency, not actual affected row counts.

Reference: https://docs.getdbt.com/docs/build/incremental-models

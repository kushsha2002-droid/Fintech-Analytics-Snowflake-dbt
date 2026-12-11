{{ config(enabled=var('enable_incremental_lab', false), tags=['incremental_lab']) }}
{% set phase = var('incremental_lab_phase', 'baseline') %}

with actual as (
    select * from {{ ref('fct_transactions_incremental_lab') }}
),
baseline as (
    select * from {{ ref('fct_transactions') }}
),
totals as (
    select count(*) as n, count(distinct transaction_id) as distinct_n,
        count_if(status = 'completed') as completed,
        count_if(status = 'failed') as failed,
        count_if(status = 'pending') as pending,
        sum(completed_volume_cents) as volume_cents,
        sum(revenue_cents) as revenue_cents
    from actual
),
unchanged_missing as (
    select * from baseline
    {% if phase == 'delta' %} where transaction_id <> 'T03837' {% endif %}
    except
    select * from actual
),
unexpected_rows as (
    select * from actual
    {% if phase == 'delta' %} where transaction_id not in ('T03837', 'LAB_TX_0001') {% endif %}
    except
    select * from baseline
)
select 'row_count_or_financial_reconciliation' as failure
from totals
where n <> {{ 5001 if phase == 'delta' else 5000 }}
   or distinct_n <> n
   or completed <> {{ 4361 if phase == 'delta' else 4359 }}
   or failed <> 442
   or pending <> {{ 198 if phase == 'delta' else 199 }}
   or volume_cents <> {{ 440233105 if phase == 'delta' else 440159404 }}
   or revenue_cents <> {{ 6603523 if phase == 'delta' else 6602417 }}

union all
select 'baseline_rows_missing_or_changed' from unchanged_missing
union all
select 'unexpected_rows' from unexpected_rows

{% if phase == 'delta' %}
union all
select 'updated_pending_transaction_missing_or_incorrect'
where not exists (
    select 1 from actual where transaction_id = 'T03837'
      and customer_id = 'C0311' and status = 'completed'
      and amount_usd_cents = 63701 and fee_usd_cents = 956
      and completed_volume_cents = 63701 and revenue_cents = 956
)
union all
select 'late_arrival_missing_or_incorrect'
where not exists (
    select 1 from actual where transaction_id = 'LAB_TX_0001'
      and customer_id = 'C0311' and transaction_date = '2025-01-15'
      and transaction_month = '2025-01' and transaction_type = 'card'
      and status = 'completed' and amount_usd_cents = 10000
      and fee_usd_cents = 150 and completed_volume_cents = 10000 and revenue_cents = 150
)
{% endif %}

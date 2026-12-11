{{ config(
    enabled=var('enable_incremental_lab', false),
    materialized='incremental',
    incremental_strategy='merge',
    unique_key='transaction_id',
    on_schema_change='fail',
    tags=['incremental_lab']
) }}

{% set phase = var('incremental_lab_phase', 'baseline') %}
{% if phase not in ['baseline', 'delta'] %}
    {{ exceptions.raise_compiler_error("incremental_lab_phase must be baseline or delta") }}
{% endif %}

-- An isolated simulation over the already-validated fact table.
-- The source has no reliable ingestion/update timestamp, so compare row values.
with baseline as (
    select * from {{ ref('fct_transactions') }}
),
candidate as (
    select
        transaction_id, customer_id, country, customer_tier,
        transaction_date, transaction_month, transaction_type,
        {% if phase == 'delta' %}
        case when transaction_id = 'T03837' then 'completed' else status end as status,
        amount_usd_cents,
        case when transaction_id = 'T03837' then 956 else fee_usd_cents end as fee_usd_cents,
        case when transaction_id = 'T03837' then amount_usd_cents else completed_volume_cents end as completed_volume_cents,
        case when transaction_id = 'T03837' then 956 else revenue_cents end as revenue_cents
        {% else %}
        status, amount_usd_cents, fee_usd_cents, completed_volume_cents, revenue_cents
        {% endif %}
    from baseline

    union all

    -- New synthetic transaction, deliberately backdated to test late arrivals.
    select
        cast('LAB_TX_0001' as varchar) as transaction_id,
        customer_id, country, customer_tier,
        '2025-01-15' as transaction_date, '2025-01' as transaction_month,
        'card' as transaction_type, 'completed' as status,
        10000 as amount_usd_cents, 150 as fee_usd_cents,
        10000 as completed_volume_cents, 150 as revenue_cents
    from baseline
    where transaction_id = 'T03837'
      {% if phase == 'baseline' %} and 1 = 0 {% endif %}
)

select * from candidate
{% if is_incremental() %}
-- EXCEPT finds new or changed rows without relying on event-date watermarks.
-- dbt MERGE inserts or updates by transaction_id; unchanged rows are not sent.
except
select transaction_id, customer_id, country, customer_tier,
       transaction_date, transaction_month, transaction_type, status,
       amount_usd_cents, fee_usd_cents, completed_volume_cents, revenue_cents
from {{ this }}
{% endif %}

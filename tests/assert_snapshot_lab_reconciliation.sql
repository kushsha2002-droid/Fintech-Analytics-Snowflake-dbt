{{ config(enabled=var('enable_snapshot_lab', false), tags=['snapshot_lab']) }}
{% set phase = var('snapshot_lab_phase', 'baseline') %}

with history as (
    select * from {{ ref('customer_history_snapshot_lab') }}
),
expected_current as (
    select customer_id, country, customer_tier, signup_date
    from {{ ref('customer_snapshot_source_lab') }}
),
current_rows as (
    select customer_id, country, customer_tier, signup_date
    from history where dbt_valid_to is null
),
totals as (
    select count(*) as n, count(distinct customer_id) as customers,
           coalesce(count_if(dbt_valid_to is null), 0) as active,
           coalesce(count_if(dbt_valid_to is not null), 0) as historical,
           count(distinct dbt_scd_id) as unique_versions
    from history
),
missing_current as (
    select * from expected_current
    except
    select * from current_rows
),
unexpected_current as (
    select * from current_rows
    except
    select * from expected_current
),
ordered_history as (
    select *, lead(dbt_valid_from) over (
        partition by customer_id order by dbt_valid_from, dbt_scd_id
    ) as next_valid_from
    from history
)
select 'invalid_snapshot_totals' as failure
from totals
where n <> {{ 501 if phase == 'upgrade' else 500 }}
   or customers <> 500 or active <> 500
   or historical <> {{ 1 if phase == 'upgrade' else 0 }}
   or unique_versions <> n
union all
select 'missing_current_record' from missing_current
union all
select 'unexpected_current_record' from unexpected_current
union all
select 'not_exactly_one_current_version'
from history group by customer_id
having coalesce(count_if(dbt_valid_to is null), 0) <> 1
union all
select 'invalid_or_overlapping_validity_window'
from ordered_history
where dbt_valid_from is null
   or (dbt_valid_to is not null and dbt_valid_to <= dbt_valid_from)
   or (next_valid_from is not null and
       (dbt_valid_to is null or dbt_valid_to <> next_valid_from))
   or (next_valid_from is null and dbt_valid_to is not null)
union all
select 'invalid_c0001_history'
where not exists (
    select 1 from history
    where customer_id = 'C0001' and country = 'US'
      and customer_tier = 'standard' and signup_date = '2024-05-20'
      {% if phase == 'upgrade' %} and dbt_valid_to is not null
      {% else %} and dbt_valid_to is null {% endif %}
)
{% if phase == 'upgrade' %}
union all
select 'missing_c0001_upgrade'
where not exists (
    select 1 from history
    where customer_id = 'C0001' and country = 'US'
      and customer_tier = 'premium' and signup_date = '2024-05-20'
      and dbt_valid_to is null
)
{% endif %}

{{ config(enabled=var('enable_snapshot_lab', false), materialized='view', tags=['snapshot_lab']) }}

{% set phase = var('snapshot_lab_phase', 'baseline') %}
{% if phase not in ['baseline', 'upgrade'] %}
    {{ exceptions.raise_compiler_error("snapshot_lab_phase must be baseline or upgrade") }}
{% endif %}

-- Simulated customer state; the original dimension is not modified.
select customer_id, country,
    {% if phase == 'upgrade' %}
    case when customer_id = 'C0001' then 'premium' else customer_tier end as customer_tier,
    {% else %}
    customer_tier,
    {% endif %}
    signup_date
from {{ ref('dim_customers') }}

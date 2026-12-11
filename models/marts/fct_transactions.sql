select t.transaction_id, t.customer_id, c.country, c.customer_tier,
    t.transaction_date, substr(t.transaction_date, 1, 7) as transaction_month,
    t.transaction_type, t.status, t.amount_usd_cents, t.fee_usd_cents,
    case when t.status = 'completed' then t.amount_usd_cents else 0 end as completed_volume_cents,
    case when t.status = 'completed' then t.fee_usd_cents else 0 end as revenue_cents
from {{ ref('stg_transactions') }} t
left join {{ ref('dim_customers') }} c on t.customer_id = c.customer_id

select c.customer_id, c.country, c.customer_tier,
    count(t.transaction_id) as transaction_count,
    sum(case when t.status = 'completed' then 1 else 0 end) as completed_count,
    round(coalesce(sum(t.completed_volume_cents),0)/100.0,2) as completed_volume_usd,
    round(coalesce(sum(t.revenue_cents),0)/100.0,2) as revenue_usd
from {{ ref('dim_customers') }} c
left join {{ ref('fct_transactions') }} t on c.customer_id = t.customer_id
group by c.customer_id, c.country, c.customer_tier

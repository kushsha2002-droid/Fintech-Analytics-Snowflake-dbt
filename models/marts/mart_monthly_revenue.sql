select transaction_month, country, count(*) as transaction_count,
    sum(case when status = 'completed' then 1 else 0 end) as completed_count,
    sum(case when status = 'failed' then 1 else 0 end) as failed_count,
    sum(case when status = 'pending' then 1 else 0 end) as pending_count,
    count(distinct case when status = 'completed' then customer_id end) as active_customers,
    round(100.0 * sum(case when status = 'completed' then 1 else 0 end)/count(*), 2) as success_rate_pct,
    round(sum(completed_volume_cents)/100.0, 2) as completed_volume_usd,
    round(sum(revenue_cents)/100.0, 2) as revenue_usd
from {{ ref('fct_transactions') }}
group by transaction_month, country

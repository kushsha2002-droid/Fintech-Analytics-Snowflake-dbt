-- Run compiled statements individually or replace refs with schema-qualified names in Snowsight.
select country, sum(revenue_usd) as revenue_usd from {{ ref('mart_monthly_revenue') }} group by country order by revenue_usd desc;
select transaction_month, sum(revenue_usd) as revenue_usd from {{ ref('mart_monthly_revenue') }} group by transaction_month order by transaction_month;
select customer_id, revenue_usd, completed_volume_usd from {{ ref('mart_customer_value') }} order by revenue_usd desc, customer_id limit 10;
select transaction_type, count(*) as attempts, round(100.0 * sum(case when status='failed' then 1 else 0 end)/count(*),2) as failure_rate_pct from {{ ref('fct_transactions') }} group by transaction_type order by failure_rate_pct desc;

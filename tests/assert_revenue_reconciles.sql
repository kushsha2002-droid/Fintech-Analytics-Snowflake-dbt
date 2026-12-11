with fact as (select coalesce(sum(revenue_cents),0) as cents from {{ ref('fct_transactions') }}),
monthly as (select coalesce(sum(round(revenue_usd * 100,0)),0) as cents from {{ ref('mart_monthly_revenue') }}),
customers as (select coalesce(sum(round(revenue_usd * 100,0)),0) as cents from {{ ref('mart_customer_value') }})
select fact.cents from fact cross join monthly cross join customers
where abs(fact.cents - monthly.cents) > 0.01 or abs(fact.cents - customers.cents) > 0.01

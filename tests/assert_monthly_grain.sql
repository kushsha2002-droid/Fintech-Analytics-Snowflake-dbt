select transaction_month, country from {{ ref('mart_monthly_revenue') }}
group by transaction_month, country having count(*) > 1

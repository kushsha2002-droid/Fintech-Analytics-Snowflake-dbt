select customer_id, upper(country) as country, lower(customer_tier) as customer_tier, signup_date
from {{ ref('raw_customers') }}

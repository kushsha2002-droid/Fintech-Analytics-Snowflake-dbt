select customer_id, country, customer_tier, signup_date
from {{ ref('stg_customers') }}

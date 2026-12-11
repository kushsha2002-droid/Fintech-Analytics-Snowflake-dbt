-- Only exact duplicates are removed; conflicting IDs are flagged by the unique test.
select distinct transaction_id, customer_id, transaction_date,
    lower(transaction_type) as transaction_type, lower(status) as status,
    amount_usd_cents, fee_usd_cents
from {{ ref('raw_transactions') }}

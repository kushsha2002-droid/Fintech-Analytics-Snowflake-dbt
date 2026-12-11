select * from {{ ref('stg_transactions') }}
where amount_usd_cents <= 0 or fee_usd_cents < 0 or fee_usd_cents > amount_usd_cents
   or (status <> 'completed' and fee_usd_cents <> 0)

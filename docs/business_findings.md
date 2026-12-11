# Fintech Customer & Transaction Performance — 2025

## Executive summary

This report evaluates the synthetic transaction dataset committed to the repository. Results were independently recalculated from the two CSV seeds using the same normalization, deduplication, customer mapping and completed-transaction definitions as the dbt models. These are seed-derived analytical findings, not a new Snowflake execution. The original live build and its 24 successful tests are documented in the [README](../README.md).

| KPI | Result |
| --- | ---: |
| Customers | 500 |
| Raw transaction rows | 5,025 |
| Distinct transactions | 5,000 |
| Exact duplicate rows removed | 25 |
| Completed transactions | 4,359 |
| Failed transactions | 442 |
| Pending transactions | 199 |
| Completed transaction volume | $4,401,594.04 |
| Simulated fee revenue | $66,024.17 |
| Success rate | 87.18% |
| Failure rate | 8.84% |
| Pending rate | 3.98% |

## Revenue by customer country

| Country | Attempts | Completed | Simulated fee revenue |
| --- | ---: | ---: | ---: |
| Colombia | 1,156 | 1,012 | $15,083.85 |
| Brazil | 982 | 852 | $13,242.47 |
| Mexico | 975 | 839 | $13,002.41 |
| Canada | 942 | 825 | $12,664.41 |
| US | 945 | 831 | $12,031.03 |
| **Total** | **5,000** | **4,359** | **$66,024.17** |

Colombia leads by fee revenue and transaction attempts. Country is the customer's country, not necessarily the location of transaction execution. Higher fee revenue does not establish higher profitability.

## Monthly fee revenue

| Month | Attempts | Completed | Simulated fee revenue |
| --- | ---: | ---: | ---: |
| Jan | 432 | 380 | $5,858.49 |
| Feb | 401 | 347 | $5,072.89 |
| Mar | 429 | 370 | $5,626.79 |
| Apr | 397 | 346 | $5,144.98 |
| May | 447 | 392 | $5,904.37 |
| Jun | 381 | 331 | $4,998.56 |
| Jul | 446 | 368 | $5,725.68 |
| Aug | 380 | 324 | $4,999.18 |
| Sep | 405 | 353 | $5,307.13 |
| Oct | 444 | 396 | $6,025.79 |
| Nov | 403 | 366 | $5,541.35 |
| Dec | 435 | 386 | $5,818.96 |
| **Total** | **5,000** | **4,359** | **$66,024.17** |

October has the highest monthly fee revenue; June has the lowest. One synthetic year cannot establish seasonality.

## Transaction type performance

| Transaction type | Attempts | Completed | Failed | Pending | Failure rate | Simulated fee revenue |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Card | 1,667 | 1,458 | 155 | 54 | 9.30% | $22,762.77 |
| Exchange | 1,676 | 1,464 | 142 | 70 | 8.47% | $21,977.54 |
| Transfer | 1,657 | 1,437 | 145 | 75 | 8.75% | $21,283.86 |
| **Total** | **5,000** | **4,359** | **442** | **199** | **8.84%** | **$66,024.17** |

Card has the highest observed failure rate and fee revenue. Failure counts and rates can guide investigation, but the dataset does not include failure causes or operational diagnostic fields.

## Top five customers

| Customer ID | Attempts | Completed | Completed volume | Simulated fee revenue |
| --- | ---: | ---: | ---: | ---: |
| C0331 | 22 | 20 | $24,298.81 | $364.48 |
| C0357 | 17 | 17 | $21,229.83 | $318.44 |
| C0268 | 18 | 17 | $18,669.62 | $280.06 |
| C0453 | 15 | 15 | $18,513.89 | $277.72 |
| C0414 | 15 | 14 | $17,802.98 | $267.05 |

Customer value represents observed fee revenue in 2025, not lifetime value or profitability.

## Metric definitions

| Metric | Definition |
| --- | --- |
| Transaction attempts | Count of deduplicated transaction records, including completed, failed and pending statuses |
| Completed volume | Sum of amount_usd_cents for completed transactions divided by 100 |
| Fee revenue | Sum of fee_usd_cents for completed transactions divided by 100 |
| Success rate | Completed count divided by all attempts × 100 |
| Failure rate | Failed count divided by all attempts × 100 |
| Pending rate | Pending count divided by all attempts × 100 |
| Monthly active customers | Distinct customers with a completed transaction within each month-country group |
| Customer value | Total observed fee revenue per customer within the dataset period |

Fees are modeled at 1.5% of completed transaction volume and rounded at transaction level. Summing the stored fee cents avoids differences from applying the fee rate to aggregate volume. Active customer counts are not additive across months.

## Potential business applications

- Monitor transaction completion and investigate elevated failure rates by type, country and period.
- Reconcile modeled fee revenue across transactional and reporting datasets.
- Compare transaction volume and fee revenue to prioritize further customer and market analysis.

These are potential uses of the pipeline, not recommendations based on real customer behavior.

## Sources and reproducibility

- [Customer seed](../seeds/raw_customers.csv)
- [Transaction seed](../seeds/raw_transactions.csv)
- [Staging transaction model](../models/staging/stg_transactions.sql)
- [Transaction fact model](../models/marts/fct_transactions.sql)
- [Monthly revenue mart](../models/marts/mart_monthly_revenue.sql)
- [Customer value mart](../models/marts/mart_customer_value.sql)
- [Business analysis queries](../analyses/business_questions.sql)
- [Revenue reconciliation test](../tests/assert_revenue_reconciles.sql)

All records are synthetic. No real financial information, causal inference or production-scale performance claims are implied.

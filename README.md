# Fintech Customer & Transaction Analytics

**Snowflake · dbt Core · SQL · Git · Dimensional Modeling · Data Quality**

An analytics engineering portfolio project that transforms synthetic financial transaction and customer records into governed-by-tests, analysis-ready datasets on Snowflake. The pipeline standardizes and deduplicates transaction data, builds customer and transaction models, and publishes monthly revenue and customer value marts.

> **Data disclosure:** All customer and transaction records are synthetic. The project is independent and is not affiliated with any financial institution.

## Project results

| Data engineering | Result | Business analytics | Result |
| --- | ---: | --- | ---: |
| Raw transaction records | 5,025 | Completed transactions | 4,359 |
| Distinct transactions | 5,000 | Completed transaction volume | $4,401,594.04 |
| Exact duplicate rows removed | 25 | Simulated fee revenue | $66,024.17 |
| Customer records | 500 | Overall success rate | 87.18% |
| dbt SQL models | 6 | Failed transactions | 442 |
| Live dbt data tests | 24/24 passed | Pending transactions | 199 |

Business KPIs were independently recalculated from the committed synthetic seeds using the existing model definitions. The historical Snowflake build results are evidenced separately below. Fee revenue is not transaction volume, profit or actual company revenue.

[Read the business performance report](docs/business_findings.md) · [Explore business SQL](analyses/business_questions.sql)

## Data architecture

```mermaid
flowchart LR
    subgraph Seeds["Raw CSV seeds"]
        C[raw_customers]
        T[raw_transactions]
    end
    subgraph Staging["Staging views"]
        SC[stg_customers]
        ST[stg_transactions]
    end
    subgraph Dimensional["Dimensional tables"]
        D[dim_customers]
        F[fct_transactions]
    end
    subgraph Marts["Analytical marts"]
        M[mart_monthly_revenue]
        V[mart_customer_value]
    end
    C --> SC --> D --> F
    T --> ST --> F
    F --> M
    F --> V
    D --> V
```

| Model | Materialization | Grain | Purpose |
| --- | --- | --- | --- |
| [stg_customers](models/staging/stg_customers.sql) | View | Customer | Normalize country and tier |
| [stg_transactions](models/staging/stg_transactions.sql) | View | Transaction | Normalize status and type; deduplicate |
| [dim_customers](models/marts/dim_customers.sql) | Table | Customer | Customer attributes |
| [fct_transactions](models/marts/fct_transactions.sql) | Table | Transaction | Enrich transactions and calculate completed volume and revenue |
| [mart_monthly_revenue](models/marts/mart_monthly_revenue.sql) | Table | Month × country | Transaction counts, active customers, success rates, volume and fees |
| [mart_customer_value](models/marts/mart_customer_value.sql) | Table | Customer | Period-level transaction volume and fee revenue, including customers without transactions |

The two raw seeds contain 500 customers and 5,025 transaction records across five countries and 12 months of 2025. Exact duplicate records are removed in staging; conflicting transaction IDs fail uniqueness checks rather than being silently resolved. Integer USD cents preserve financial precision through the fact model.

## Live Snowflake execution

The historical build was executed using dbt Core against a Snowflake trial account with RSA key-pair authentication and a dedicated project role.

| Build result | Count |
| --- | ---: |
| Seeds loaded | 2 |
| SQL table models | 4 |
| SQL view models | 2 |
| Data tests passed | 24/24 |
| Successful operations | 32/32 |
| Warnings / errors / skipped | 0 / 0 / 0 |
| Recorded elapsed time | 9.50 seconds |

![Successful Snowflake dbt build with 32 passing operations](dbt-build-results.png)

### Generated dbt lineage

![dbt lineage showing seeds, staging models, dimensional tables, analytical marts and singular tests](dbt-lineage-graph.png)

The screenshots capture the original successful build and generated dbt documentation. The reported runtime is specific to that execution and is not a production performance benchmark.

## Data quality

The project defines 21 generic tests in [models/schema.yml](models/schema.yml) and three custom SQL tests in [tests/](tests/).

| Validation | Coverage |
| --- | --- |
| Uniqueness and required fields | Customer IDs, transaction IDs and analytical keys |
| Referential integrity | Transactions reference valid customers |
| Accepted values | Customer tier and transaction status |
| Amount integrity | Positive transaction amounts, valid fees and zero fees on non-completed transactions |
| Mart grain | Unique month-country combinations |
| Financial reconciliation | Fee revenue reconciles from the fact model to both analytical marts |

The original live build passed all 24 tests.

## Business findings

- **Transaction performance:** 87.18% of 5,000 distinct transaction attempts completed; 8.84% failed and 3.98% remained pending.
- **Fee revenue:** $66,024.17 on $4.40M of completed transaction volume.
- **Geography:** Colombia contributed the highest simulated fee revenue ($15,083.85).
- **Monthly performance:** October 2025 led with $6,025.79 in simulated fees.
- **Customer value:** C0331 led with $364.48 in period fee revenue.

The [business performance report](docs/business_findings.md) includes the complete monthly, geographic and transaction-type breakdowns, definitions and analytical limitations.

## Reproducibility

The committed project includes both CSV seeds, the dbt project configuration, SQL models, test definitions and business analysis queries.

Prerequisites: Python, compatible dbt Core and dbt-snowflake versions supporting the project's `data_tests.arguments` syntax, and a Snowflake account with a warehouse and writable development schema. The exact package versions of the historical run are not recorded. Configure a local dbt profile named `fintech_analytics` using your own account and approved authentication method; the original execution used RSA key-pair authentication.

```bash
dbt debug
dbt build
dbt docs generate
dbt docs serve
```

Run from the repository root after installing the adapter and configuring the profile. Use an isolated development schema: a build creates or replaces project relations and consumes Snowflake compute credits. Keep credentials, private keys, local profiles and generated artifacts outside version control.

Reference: [dbt Snowflake connection configuration](https://docs.getdbt.com/docs/core/connect-data-platform/snowflake-setup).

## Scope and limitations

- Financial metrics are based on simulated fees (1.5% of completed volume, rounded to cents), not real revenue or profitability.
- Success rate uses all transaction attempts, including pending transactions. Aggregate using counts rather than averaging country or monthly percentages.
- Customer value is limited to the dataset period and is not predictive lifetime value.
- The project demonstrates batch analytics engineering, not live ingestion, fraud detection or a production deployment.
- The portfolio contains SQL models, dbt documentation and execution evidence. A standalone BI dashboard is not currently included.

## Repository structure

```text
.
├── dbt_project.yml
├── seeds/
├── models/
│   ├── staging/
│   ├── marts/
│   └── schema.yml
├── tests/
├── analyses/
│   └── business_questions.sql
├── docs/
│   └── business_findings.md
├── dbt-build-results.png
├── dbt-lineage-graph.png
└── README.md
```

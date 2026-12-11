# Fintech Customer & Transaction Analytics

[![Portfolio CI](https://github.com/kushsha2002-droid/Fintech-Analytics-Snowflake-dbt/actions/workflows/portfolio-ci.yml/badge.svg)](https://github.com/kushsha2002-droid/Fintech-Analytics-Snowflake-dbt/actions/workflows/portfolio-ci.yml)

**Snowflake · dbt Core · SQL · Python · Streamlit · Plotly · Git · GitHub Actions · Dimensional Modeling**

An analytics engineering case study that transforms synthetic financial transaction and customer records into tested, analysis-ready datasets on Snowflake. The pipeline standardizes and deduplicates transaction data, builds customer and transaction models, and publishes monthly revenue and customer value marts.

> **Data disclosure:** All customer and transaction records are synthetic. The project is independent and is not affiliated with any financial institution.

## Interactive financial dashboard

[**Launch Fintech Transaction Intelligence →**](https://fintech-transaction-intelligence.streamlit.app)

The public Streamlit application provides six financial KPI cards, seven interactive charts, dynamic executive insights, a customer leaderboard and filtered CSV downloads. Users can select customer countries, a contiguous month range and transaction types, or reset the filters to the full year.

The application reproduces the existing dbt metric definitions from the committed synthetic CSV seeds using pandas. It is deliberately independent of the Snowflake warehouse, so the public demonstration does not require Snowflake credentials or consume warehouse compute credits. The separately built native Snowflake dashboard queries the actual dbt tables.

## Project results

| Data engineering | Result | Business analytics | Result |
| --- | ---: | --- | ---: |
| Raw transaction records | 5,025 | Completed transactions | 4,359 |
| Distinct transactions | 5,000 | Completed transaction volume | $4,401,594.04 |
| Exact duplicate rows removed | 25 | Simulated fee revenue | $66,024.17 |
| Customer records | 500 | Overall success rate | 87.18% |
| dbt SQL models | 6 | Failed transactions | 442 |
| Live dbt data tests | 24/24 passed | Pending transactions | 199 |

Business KPIs were independently recalculated from the committed synthetic seeds using the existing model definitions, and the full-year KPIs were subsequently verified against live Snowflake queries and the Streamlit application. The historical Snowflake dbt build results are evidenced separately below. Fee revenue is not transaction volume, profit or actual company revenue.

[Read the business performance report](docs/business_findings.md) · [Explore business SQL](analyses/business_questions.sql)

## Data architecture

The core reporting pipeline is shown below. Incremental processing and customer-history validation use isolated relations outside the reporting pipeline.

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
    F --> N[Native Snowflake dashboard]
    M --> N
    C --> P[Public Streamlit app: pandas and Plotly]
    T --> P
    F -.-> I[Incremental MERGE validation]
    D -.-> S[Optional snapshot source view]
    S --> H[SCD Type 2 snapshot]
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

The original pipeline defines 21 generic tests in [models/schema.yml](models/schema.yml) and three custom SQL tests in [tests/](tests/).

| Validation | Coverage |
| --- | --- |
| Uniqueness and required fields | Customer IDs, transaction IDs and analytical keys |
| Referential integrity | Transactions reference valid customers |
| Accepted values | Customer tier and transaction status |
| Amount integrity | Positive transaction amounts, valid fees and zero fees on non-completed transactions |
| Mart grain | Unique month-country combinations |
| Financial reconciliation | Fee revenue reconciles from the fact model to both analytical marts |

The original live build passed all 24 tests. Two additional reconciliation tests cover the isolated incremental and snapshot models; both passed in their respective three live validation runs.

## Business findings

- **Transaction performance:** 87.18% of 5,000 distinct transaction attempts completed; 8.84% failed and 3.98% remained pending.
- **Fee revenue:** $66,024.17 on $4.40M of completed transaction volume.
- **Geography:** Colombia contributed the highest simulated fee revenue ($15,083.85).
- **Monthly performance:** October 2025 led with $6,025.79 in simulated fees.
- **Customer value:** C0331 led with $364.48 in period fee revenue.

The [business performance report](docs/business_findings.md) includes the complete monthly, geographic and transaction-type breakdowns, definitions and analytical limitations.

## Business intelligence & access control

The native Snowflake dashboard, **Fintech Transaction Intelligence — 2025**, contains six KPI scorecards, seven SQL-backed visualizations and country/month filters. Customer rankings are recomputed from filtered fact rows; success and failure rates are calculated from counts.

A dedicated `FINTECH_ANALYST_ROLE` was configured with warehouse/database/schema usage and SELECT access on the four analytical tables. The separate `FINTECH_DBT_ROLE` owns the transformation objects. Dashboard queries were executed using the analytics role and dedicated warehouse. The native dashboard remains private.

### Recorded dashboard validation

| Selection | Attempts | Completed volume | Fee revenue | Success rate | Transacting customers | Failed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All 2025 | 5,000 | $4,401,594.04 | $66,024.17 | 87.18% | 500 | 442 |
| Colombia, all months | 1,156 | $1,005,569.25 | $15,083.85 | 87.54% | 117 | 102 |
| All countries, October | 444 | $401,717.14 | $6,025.79 | 89.19% | 295 | 31 |

All three selections were observed in the native Snowflake dashboard, with exact dollar figures reconciled to the committed seeds where the native cards display rounded units. Full-year and Colombia results also matched the deployed original Streamlit version. The revised Streamlit interface also passed a combined Colombia / October / Card filter test (23 attempts, 22 customers, $26,516.53 completed volume, $397.78 fee revenue, 86.96% success, 3 failures) and a reset test returning all six full-year KPIs.

## Incremental processing and idempotency

A separate, opt-in [dbt incremental merge model](models/marts/fct_transactions_incremental_lab.sql) and [reconciliation test](tests/assert_incremental_lab_reconciliation.sql) demonstrate a controlled insert, a pending-to-completed update, a backdated arrival and an identical-batch replay. The original fact table and dashboard relations are unchanged. The incremental model was successfully executed on December 11, 2026. All three targeted builds passed reconciliation (5,000 baseline rows → 5,001 after the delta → 5,001 after replay). Snowflake query history independently confirmed one insert and one update on the first MERGE and zero affected rows on replay. See the [incremental processing documentation](docs/incremental_processing.md) and [Snowflake execution evidence](docs/evidence/incremental_merge_history.csv). The six-model and 24-test results above refer to the original validated build.

## Customer history and SCD Type 2

An isolated, opt-in [dbt snapshot](snapshots/customer_history_snapshot_lab.yml) uses the check strategy to preserve customer attribute history (SCD Type 2). A simulated standard-to-premium tier change and replay are validated by a separate reconciliation test. The original customer dimension, seeds and reporting tables are unchanged. Live Snowflake execution on December 11, 2026 confirmed 500 baseline versions, 501 versions after the upgrade and 501 after replay, with 500 current customers throughout. All three targeted builds passed reconciliation. A read-only query independently displayed the historical Standard and current Premium versions of customer C0001. See the [customer history documentation](docs/customer_history_snapshot.md) for the design, commands and recorded execution evidence.

## Continuous integration

GitHub Actions validates the base dbt project and isolated validation models using a credential-free parse-only profile, checks synthetic seed integrity and exact financial totals, and runs automated Streamlit regression tests for the full-year KPIs, combined filters, reset and empty selections. Both jobs passed in the [first workflow run](https://github.com/kushsha2002-droid/Fintech-Analytics-Snowflake-dbt/actions/runs/48771298528) on December 11, 2026. CI does not connect to Snowflake or deploy warehouse objects; live build and reconciliation evidence is recorded separately. See [CI documentation](docs/continuous_integration.md).

## Reproducibility

### Public dashboard

Use Python 3.11 and the pinned dependencies:

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

No account credentials or external dataset are required. The dependency file is for the dashboard only; dbt Core and its Snowflake adapter are installed separately.

### Snowflake and dbt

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
- The native dashboard queries the private Snowflake warehouse; the public Streamlit app is a CSV-backed demonstration of equivalent business metrics. Historical dbt test results shown in the app are not rerun by the app.

## Repository structure

```text
.
├── streamlit_app.py
├── requirements.txt
├── .github/
│   ├── workflows/portfolio-ci.yml
│   └── ci/                     # Offline validation scripts and profile
├── .streamlit/config.toml
├── dbt_project.yml
├── seeds/
├── models/
│   ├── staging/
│   ├── marts/
│   └── schema.yml
├── snapshots/                 # Isolated SCD Type 2 snapshot
├── tests/
├── analyses/
│   └── business_questions.sql
├── docs/
│   ├── business_findings.md
│   ├── incremental_processing.md
│   ├── customer_history_snapshot.md
│   ├── continuous_integration.md
│   └── evidence/
├── dbt-build-results.png
├── dbt-lineage-graph.png
└── README.md
```

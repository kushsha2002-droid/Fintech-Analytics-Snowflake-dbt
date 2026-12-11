# Fintech Customer & Transaction Analytics

A learning portfolio project for analytics engineering using dbt Core, Snowflake, SQL and Git. All data is synthetic; no real financial or customer data is used. This is not an ARQ dataset or affiliated project.

## Live Snowflake execution and dbt lineage

The project was run against a Snowflake trial account using dbt Core with RSA key-pair authentication and a dedicated project role. The live `dbt build` completed successfully in 9.50 seconds.

| Build result | Count |
| --- | ---: |
| Seed datasets | 2 |
| SQL table models | 4 |
| SQL view models | 2 |
| Automated data quality tests passed | 24 / 24 |
| Successful build operations | 32 / 32 |
| Warnings / errors / skipped operations | 0 / 0 / 0 |

### dbt build results

![Live dbt build: 32 successful operations, including 24 passing data quality tests](dbt-build-results.png)

### Interactive dbt lineage

![Generated dbt lineage graph showing raw seeds, staging, dimensional models, analytical marts and custom tests](dbt-lineage-graph.png)

The documentation was generated with `dbt docs generate` and reviewed in the interactive lineage graph served locally with `dbt docs serve`. The screenshots document an actual successful run, rather than an illustrative diagram. All transaction and customer data is synthetic.

## Automated Windows setup (original starter bundle)

The setup launcher and helper scripts described below belong to the original local starter bundle and are not part of this repository's committed files. The completed live run used manual dbt configuration with key-pair authentication.
1. Extract this ZIP to a normal folder (not inside the ZIP viewer). Install Python 3.11 or 3.12 from https://www.python.org/downloads/windows/ if needed; enable the launcher or PATH during installation.
2. Double-click `START_WINDOWS.cmd`. Or open PowerShell in the extracted project and run `py -3.12 setup_project.py` (use `-3.11` if installed instead).
3. Confirm this is your own Snowflake trial. Enter the Snowflake account identifier (`organization-account`, not the Snowsight URL) and username. In Snowsight, find account details from the account menu; copy the account identifier. See https://docs.snowflake.com/en/user-guide/admin-account-identifier.
4. Choose username/password with MFA (default), or browser SSO only if your Snowflake account supports it. Enter credentials only locally; finish official authentication prompts. Multiple MFA prompts may occur. Never send credentials to a chat or put them in Git. If authentication fails, stop and resolve it through Snowflake; do not weaken MFA or other security settings.
5. The launcher creates the project warehouse/database/schema if needed, installs dbt into `.venv`, loads the CSV seeds, builds models, runs tests and generates documentation. It stops at the first failed command. No shared dbt profile is changed. Re-running can update project objects with matching names; it does not remove failed or partially created objects. Use only your own trial account. Existing warehouse settings are not overwritten.
6. If asked, optionally initialize a local Git repository. The script does not commit or upload files. Review and publish manually after checking for secrets.

Authentication details are read from the local terminal and passed to dbt through process environment variables; the temporary profile contains environment variable references only. Snowflake's connector may cache official authentication tokens on your computer according to its settings. No new paid subscription is initiated. Installing packages and connecting to Snowflake require Internet access. The original Windows launcher was not used for the verified live run; the pipeline was executed directly with dbt Core. The alternative manual setup below is for troubleshooting or customization.

## Scope
500 customers, 5,000 distinct transactions, 25 intentionally duplicated rows; five countries, 12 months of 2025. Values are USD cents, not original local currencies. Fee revenue is simulated (1.5% of completed volume, rounded to cents); it is not profit or transaction volume. Pending transactions count in the success-rate denominator. The customer value mart covers the dataset period, not lifetime value.

## Model lineage
```mermaid
flowchart LR
  raw_customers --> stg_customers --> dim_customers --> fct_transactions
  raw_transactions --> stg_transactions --> fct_transactions
  fct_transactions --> mart_monthly_revenue
  fct_transactions --> mart_customer_value
  dim_customers --> mart_customer_value
```
Staging views normalize categorical fields and remove exact duplicates; marts are tables. Conflicting duplicate IDs fail uniqueness tests rather than being silently resolved. Seeds act as the raw inputs and are referenced via dbt `ref`.

## Run on Windows (PowerShell)
1. Create a Snowflake trial account at https://signup.snowflake.com/ if you do not have one. Trial compute consumes credits; the X-Small warehouse suspends after 60 seconds. Do not convert to paid without checking terms.
2. Open Snowsight, create a SQL worksheet and execute `setup/snowflake_setup.sql` as SYSADMIN. This is a personal sandbox; for a shared account ask an administrator for a least-privilege development role instead.
3. Install Python 3.11 or 3.12 and Git for Windows if needed. In PowerShell, navigate to the extracted project directory. Run:
   ```powershell
   py -3.11 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   New-Item -ItemType Directory -Force "$HOME\.dbt" | Out-Null
   # Do not overwrite an existing profiles.yml: merge the example profile manually if it exists.
   if (!(Test-Path "$HOME\.dbt\profiles.yml")) { Copy-Item setup\profiles.example.yml "$HOME\.dbt\profiles.yml" }
   $env:SNOWFLAKE_ACCOUNT = Read-Host 'Snowflake account identifier (org-account)'
   $env:SNOWFLAKE_USER = Read-Host 'Snowflake username'
   $cred = Get-Credential -UserName $env:SNOWFLAKE_USER -Message 'Snowflake password (MFA may be requested)'
   $env:SNOWFLAKE_PASSWORD = $cred.GetNetworkCredential().Password
   .\.venv\Scripts\dbt.exe debug
   .\.venv\Scripts\dbt.exe build
   .\.venv\Scripts\dbt.exe docs generate
   .\.venv\Scripts\dbt.exe docs serve
   ```
   Use `py -3.12` instead if that is the version installed. If your Snowflake account uses SSO or key-pair authentication, adapt the sample profile using the official dbt authentication documentation instead of entering a password. Stop docs server with Ctrl+C; then `Remove-Item Env:SNOWFLAKE_PASSWORD`. Never share passwords, keys, MFA codes, or actual profiles.yml.
4. Inspect Snowflake outputs in `FINTECH_ANALYTICS.DEV`. For example:
   ```sql
   select * from FINTECH_ANALYTICS.DEV.MART_MONTHLY_REVENUE order by TRANSACTION_MONTH, COUNTRY;
   select * from FINTECH_ANALYTICS.DEV.MART_CUSTOMER_VALUE order by REVENUE_USD desc limit 10;
   ```
5. Use `analyses/business_questions.sql` as a guide for additional queries. In Snowsight replace dbt refs with schema-qualified table names and run statements individually.
6. Optional Power BI: connect using the Snowflake connector and import both marts. Plot monthly fee revenue, transaction volume and weighted success rate (SUM completed_count / SUM transaction_count). Do not average percentages across countries. The dashboard is not included.

## Git and GitHub
Run `git init`, `git add .`, `git status`, and `git commit -m "Build fintech analytics models and tests"` inside the project. Review staged files before committing. Create an empty GitHub repository, then `git branch -M main`, `git remote add origin <your repo HTTPS URL>`, and `git push -u origin main`. Do not publish credentials. Capture dbt build and lineage screenshots only after your own successful run, and document what you learned and changed.

## Local validation and limitations
`python scripts/validate_local.py` runs portable model SQL and singular tests in an in-memory SQLite database; it is not a dbt compiler or Snowflake integration test. `python scripts/generate_data.py` regenerates the supplied seeds deterministically. The starter was initially validated offline; the Snowflake connection and full dbt build have since been verified in a live trial account, as documented above. A Power BI dashboard is not included.

## Documentation
- https://docs.getdbt.com/guides/snowflake
- https://docs.getdbt.com/docs/local/connect-data-platform/snowflake-setup
- https://docs.snowflake.com/en/user-guide/admin-trial-account

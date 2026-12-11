# Continuous integration

The workflow validates changes on pushes to main, pull requests targeting main, and manual dispatch. It uses standard GitHub-hosted Linux runners with read-only repository permissions and no Snowflake secrets.

Two independent jobs:
- dbt project parsing with an explicitly fictitious profile. Validate the base graph (six models, 24 tests, two seeds) and both optional labs enabled (eight models, 26 tests, two seeds, one snapshot) in baseline and change configurations. Check incremental and snapshot materialization settings.
- Python/Streamlit regression: verify committed synthetic CSV integrity, exact integer-cent financial totals, six full-year KPIs, combined Colombia/October/Card filter, reset, and empty selection using Streamlit AppTest.

The CI dbt versions match the recorded local Snowflake lab environment, including the Core prerelease. The public dashboard uses its own pinned requirements. No actual Snowflake connection, SQL execution, dbt data-test execution or deployment is performed by CI. Live warehouse build results are documented separately. This is continuous integration, not automated warehouse deployment.

Status: implementation prepared; verify the first workflow run before claiming successful CI.

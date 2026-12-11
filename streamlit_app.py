from pathlib import Path
from html import escape

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent
BLUE, TEAL, RED, AMBER, GREEN = "#60A5FA", "#2DD4BF", "#FB7185", "#FBBF24", "#34D399"
MARKETS = {"COLOMBIA": BLUE, "BRAZIL": TEAL, "MEXICO": "#A78BFA", "CANADA": AMBER, "US": RED}
STATUS = {"Completed": GREEN, "Failed": RED, "Pending": AMBER}

st.set_page_config(page_title="Fintech Transaction Intelligence", layout="wide")
st.markdown("""
<style>
.block-container {max-width: 1440px; padding-top: 2.2rem; padding-bottom: 2rem;}
[data-testid="stMetric"] {background:#152237;border:1px solid #2A3B52;border-radius:13px;padding:18px 20px;min-height:115px;}
[data-testid="stMetricLabel"] {color:#AAB9CD;}
[data-testid="stMetricValue"] {font-weight:650;font-size:clamp(1.4rem,2.1vw,2.05rem);}
h1,h2,h3 {letter-spacing:-0.035em;}
.kpi-card {background:#152237;border:1px solid #2A3B52;border-radius:12px;padding:16px 18px;min-height:130px;margin-bottom:5px;}
.kpi-label {color:#B4C3D7;font-size:0.80rem;font-weight:600;letter-spacing:.045em;text-transform:uppercase;}
.kpi-value {font-weight:700;font-size:clamp(1.6rem,2.6vw,2.6rem);line-height:1.35;font-variant-numeric:tabular-nums;}
.kpi-detail {color:#AAB9CD;font-size:.83rem;}
.insight {background:#152237;border-radius:8px;padding:13px 16px;min-height:108px;}
.insight-label {font-size:.78rem;color:#AAB9CD;text-transform:uppercase;letter-spacing:.04em;}
.insight-value {font-size:1.13rem;font-weight:650;color:#E2E8F0;margin:4px 0;}
.insight-detail {font-size:.82rem;color:#B4C3D7;}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {gap:.7rem;}

.kpi-card.accent-blue {border-top:3px solid #60A5FA;}
.kpi-card.accent-blue .kpi-value {color:#60A5FA;}
.insight.accent-blue {border-left:3px solid #60A5FA;}
.kpi-card.accent-teal {border-top:3px solid #2DD4BF;}
.kpi-card.accent-teal .kpi-value {color:#2DD4BF;}
.insight.accent-teal {border-left:3px solid #2DD4BF;}
.kpi-card.accent-red {border-top:3px solid #FB7185;}
.kpi-card.accent-red .kpi-value {color:#FB7185;}
.insight.accent-red {border-left:3px solid #FB7185;}
.kpi-card.accent-amber {border-top:3px solid #FBBF24;}
.kpi-card.accent-amber .kpi-value {color:#FBBF24;}
.insight.accent-amber {border-left:3px solid #FBBF24;}
.kpi-card.accent-green {border-top:3px solid #34D399;}
.kpi-card.accent-green .kpi-value {color:#34D399;}
.insight.accent-green {border-left:3px solid #34D399;}
.kpi-card.accent-purple {border-top:3px solid #A78BFA;}
.kpi-card.accent-purple .kpi-value {color:#A78BFA;}
.insight.accent-purple {border-left:3px solid #A78BFA;}
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    customers = pd.read_csv(ROOT / "seeds/raw_customers.csv", dtype={"customer_id": str})
    tx = pd.read_csv(ROOT / "seeds/raw_transactions.csv", dtype={"transaction_id": str, "customer_id": str})
    customers["country"] = customers["country"].str.upper()
    customers["customer_tier"] = customers["customer_tier"].str.lower()
    for col in ["status", "transaction_type"]:
        tx[col] = tx[col].str.lower()
    raw_count = len(tx)
    tx = tx.drop_duplicates().copy()
    if tx["transaction_id"].duplicated().any():
        raise ValueError("Conflicting transaction IDs detected.")
    fact = tx.merge(customers[["customer_id", "country", "customer_tier"]],
                    on="customer_id", how="left", validate="many_to_one")
    if fact["country"].isna().any():
        raise ValueError("Unmatched customer IDs detected.")
    fact["month"] = pd.to_datetime(fact["transaction_date"]).dt.to_period("M").astype(str)
    fact["completed"] = fact["status"].eq("completed").astype(int)
    fact["failed"] = fact["status"].eq("failed").astype(int)
    fact["revenue_cents"] = fact["fee_usd_cents"].where(fact["completed"].eq(1), 0)
    fact["volume_cents"] = fact["amount_usd_cents"].where(fact["completed"].eq(1), 0)
    return fact, raw_count


def aggregate(data, key):
    result = data.groupby(key, as_index=False).agg(
        attempts=("transaction_id", "size"), completed=("completed", "sum"),
        failed=("failed", "sum"), revenue_cents=("revenue_cents", "sum"),
        volume_cents=("volume_cents", "sum"),
    )
    result["fee_revenue_usd"] = result["revenue_cents"] / 100
    result["completed_volume_usd"] = result["volume_cents"] / 100
    result["success_rate"] = result["completed"] / result["attempts"]
    result["failure_rate"] = result["failed"] / result["attempts"]
    return result


def money(value):
    return "$" + f"{value:,.2f}"


def compact_money(value):
    if abs(value) >= 1_000_000:
        return "$" + f"{value / 1_000_000:,.2f}M"
    if abs(value) >= 1_000:
        return "$" + f"{value / 1_000:,.2f}K"
    return money(value)


ACCENT_NAMES = {"#60A5FA":"blue","#2DD4BF":"teal","#FB7185":"red","#FBBF24":"amber","#34D399":"green","#A78BFA":"purple"}


def kpi_card(label, value, detail, color):
    st.markdown(
        f'<div class="kpi-card accent-{ACCENT_NAMES[color]}">'
        f'<div class="kpi-label">{escape(label)}</div>'
        f'<div class="kpi-value">{escape(value)}</div>'
        f'<div class="kpi-detail">{escape(detail)}</div></div>',
        unsafe_allow_html=True,
    )


def insight_card(label, value, detail, color):
    st.markdown(
        f'<div class="insight accent-{ACCENT_NAMES[color]}">'
        f'<div class="insight-label">{escape(label)}</div>'
        f'<div class="insight-value">{escape(value)}</div>'
        f'<div class="insight-detail">{escape(detail)}</div></div>',
        unsafe_allow_html=True,
    )


def polish(fig, height=320):
    fig.update_layout(
        template="plotly_dark", height=height,
        paper_bgcolor="#152237", plot_bgcolor="#152237",
        font={"family": "Arial, sans-serif", "color": "#D9E4F2", "size": 12},
        margin={"l": 18, "r": 26, "t": 24, "b": 25},
        legend={"orientation": "h", "y": -0.18},
        hoverlabel={"bgcolor": "#24364D", "font_color": "#FFFFFF"},
    )
    fig.update_xaxes(gridcolor="#26354A", zeroline=False, title=None)
    fig.update_yaxes(gridcolor="#26354A", zeroline=False, title=None)
    return fig


def show(fig):
    st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})


def trend(data, metric, color, percent=False):
    fig = go.Figure(go.Scatter(
        x=pd.to_datetime(data["month"] + "-01"), y=data[metric],
        mode="lines+markers", line={"color": color, "width": 3}, marker={"size": 7},
        hovertemplate="%{x|%b %Y}<br>" + ("%{y:.2%}" if percent else "$%{y:,.2f}") + "<extra></extra>",
    ))
    polish(fig)
    fig.update_xaxes(tickformat="%b", dtick="M1")
    low, high = float(data[metric].min()), float(data[metric].max())
    if percent:
        pad = max((high - low) * 0.25, 0.02)
        lower, upper = max(0.0, low - pad), min(1.0, high + pad)
        fig.update_yaxes(tickformat=".1%", range=[lower, upper])
    else:
        pad = max((high - low) * 0.25, high * 0.04, 1.0)
        fig.update_yaxes(tickformat="$,.0f", range=[max(0.0, low - pad), high + pad])
    if len(data) == 1:
        fig.update_xaxes(tickmode="array", tickvals=pd.to_datetime(data["month"] + "-01"))
    return fig


def ranking(data, category, metric, percent=False, height=320):
    ordered = data.sort_values([metric, category], ascending=[True, False])
    colors = [RED if percent else MARKETS.get(x, BLUE) for x in ordered[category]]
    if category == "customer_id" and colors:
        colors[-1] = TEAL
    labels = [f"{v:.2%}" if percent else money(v) for v in ordered[metric]]
    fig = go.Figure(go.Bar(
        x=ordered[metric], y=ordered[category], orientation="h",
        marker={"color": colors}, text=labels, textposition="outside", cliponaxis=False,
        hovertemplate="%{y}<br>" + ("%{x:.2%}" if percent else "$%{x:,.2f}") + "<extra></extra>",
    ))
    polish(fig, height)
    fig.update_xaxes(tickformat=".0%" if percent else "$,.0f",
                     range=[0, max(ordered[metric].max() * 1.30, 0.01 if percent else 1)])
    return fig


fact, raw_count = load_data()
st.sidebar.title("Analysis filters")
st.sidebar.caption("Choose markets, an inclusive month range and transaction types.")
countries = sorted(fact["country"].unique())
months = sorted(fact["month"].unique())
types = sorted(fact["transaction_type"].unique())
def reset_filters():
    st.session_state["filter_revision"] += 1


if "filter_revision" not in st.session_state:
    st.session_state["filter_revision"] = 0
revision = st.session_state["filter_revision"]
st.sidebar.button("Reset all filters", on_click=reset_filters, use_container_width=True)
chosen_countries = st.sidebar.multiselect(
    "Customer country", countries, default=countries, key=f"countries_{revision}",
)
start, end = st.sidebar.select_slider(
    "Transaction month range", options=months, value=(months[0], months[-1]),
    format_func=lambda value: pd.Timestamp(value + "-01").strftime("%b %Y"),
    key=f"months_{revision}",
)
chosen_months = [month for month in months if start <= month <= end]
chosen_types = st.sidebar.multiselect(
    "Transaction type", types, default=types, format_func=str.title,
    key=f"types_{revision}",
)
st.sidebar.divider()
st.sidebar.caption("Source: committed synthetic CSV seeds. No Snowflake connection or credentials are required.")
st.title("Fintech Transaction Intelligence")
st.caption("2025 FINANCIAL PERFORMANCE  /  SNOWFLAKE · DBT · PYTHON · STREAMLIT")
st.markdown("Portfolio by **Kushal Sharma** · [Source repository](https://github.com/kushsha2002-droid/Fintech-Analytics-Snowflake-dbt)")
st.info("Synthetic financial dataset. This public application reproduces the existing dbt metric definitions from the committed seeds; it is not a live Snowflake connection.")
data = fact.loc[fact["country"].isin(chosen_countries)
                & fact["month"].isin(chosen_months)
                & fact["transaction_type"].isin(chosen_types)].copy()
if data.empty:
    st.warning("No transactions match these selections. Select at least one value in each filter.")
    st.stop()

attempts = len(data)
completed = int(data["completed"].sum())
failed = int(data["failed"].sum())
pending = attempts - completed - failed
volume = data["volume_cents"].sum() / 100
revenue = data["revenue_cents"].sum() / 100
kpis = [
    ("Completed volume", compact_money(volume), money(volume) + " · USD", BLUE),
    ("Simulated fee revenue", compact_money(revenue), money(revenue) + " · USD", TEAL),
    ("Transaction attempts", f"{attempts:,}", f"{completed:,} completed · {pending:,} pending", "#A78BFA"),
    ("Success rate", f"{completed / attempts:.2%}", f"{completed:,} completed attempts", GREEN),
    ("Transacting customers", f"{data['customer_id'].nunique():,}", "Distinct customers in selection", AMBER),
    ("Failed transactions", f"{failed:,}", f"{failed / attempts:.2%} of all attempts", RED),
]
for offset in [0, 3]:
    for col, (label, value, detail, color) in zip(st.columns(3), kpis[offset:offset + 3]):
        with col:
            kpi_card(label, value, detail, color)
st.caption(f"Scope: {len(chosen_countries)} market(s) · {len(chosen_months)} month(s) · {len(chosen_types)} transaction type(s)")
monthly = aggregate(data, "month").sort_values("month")
geographic = aggregate(data, "country")
by_type = aggregate(data, "transaction_type")
by_type["transaction_type"] = by_type["transaction_type"].str.title()
customers = aggregate(data, "customer_id").sort_values(
    ["fee_revenue_usd", "customer_id"], ascending=[False, True]).head(10)

st.subheader("Executive insights")
market = geographic.sort_values(["fee_revenue_usd", "country"], ascending=[False, True]).iloc[0]
peak = monthly.sort_values(["fee_revenue_usd", "month"], ascending=[False, True]).iloc[0]
risk = by_type.sort_values(["failure_rate", "transaction_type"], ascending=[False, True]).iloc[0]
market_ties = int(geographic["revenue_cents"].eq(market["revenue_cents"]).sum())
month_ties = int(monthly["revenue_cents"].eq(peak["revenue_cents"]).sum())
risk_ties = int(by_type["failure_rate"].sub(risk["failure_rate"]).abs().lt(1e-12).sum())
a, b, c = st.columns(3)
with a:
    insight_card("Leading market" + (" (tie)" if market_ties > 1 else ""),
                 str(market["country"]).title() if market["country"] != "US" else "US",
                 money(market["fee_revenue_usd"]) + " simulated fees", BLUE)
with b:
    insight_card("Peak revenue month" + (" (tie)" if month_ties > 1 else ""),
                 pd.Timestamp(peak["month"] + "-01").strftime("%B %Y"),
                 money(peak["fee_revenue_usd"]) + " simulated fees", TEAL)
with c:
    insight_card("Highest failure rate" + (" (tie)" if risk_ties > 1 else ""),
                 str(risk["transaction_type"]),
                 f"{risk['failure_rate']:.2%} · {int(risk['failed']):,} of {int(risk['attempts']):,} attempts", RED)
st.caption("Descriptive findings for the current selection; no causal inference or future prediction is implied.")

st.subheader("Revenue & market performance")
left, right = st.columns(2)
with left:
    st.markdown("**Monthly fee revenue**")
    show(trend(monthly, "fee_revenue_usd", BLUE))
with right:
    st.markdown("**Fee revenue by customer country**")
    show(ranking(geographic, "country", "fee_revenue_usd"))
left, right = st.columns(2)
with left:
    st.markdown("**Completed volume by country**")
    show(ranking(geographic, "country", "completed_volume_usd"))
with right:
    st.markdown("**Monthly transaction success rate**")
    show(trend(monthly, "success_rate", TEAL, percent=True))
st.caption("Trend axes are zoomed to the observed range for readability and may start above zero. Only months with matching transactions are plotted.")

st.subheader("Transaction quality")
left, right = st.columns(2)
with left:
    st.markdown("**Transaction status distribution**")
    fig = go.Figure(go.Pie(
        labels=list(STATUS), values=[completed, failed, pending], hole=0.69,
        marker={"colors": list(STATUS.values())}, sort=False, texttemplate="%{percent:.2%}",
        hovertemplate="%{label}: %{value:,} (%{percent})<extra></extra>",
    ))
    polish(fig)
    fig.add_annotation(text=f"<b>{attempts:,}</b><br>attempts", showarrow=False, font_size=17)
    show(fig)
with right:
    st.markdown("**Failure rate by transaction type**")
    show(ranking(by_type, "transaction_type", "failure_rate", percent=True))
st.caption("Success and failure rates use all transaction attempts, including pending transactions.")

st.subheader("Customer value")
st.markdown("**Top 10 customers by simulated fee revenue**")
show(ranking(customers, "customer_id", "fee_revenue_usd", height=400))
display = customers[["customer_id", "attempts", "completed", "completed_volume_usd", "fee_revenue_usd"]].copy()
display.insert(0, "rank", range(1, len(display) + 1))
st.dataframe(display, hide_index=True, use_container_width=True, column_config={
    "rank": st.column_config.NumberColumn("Rank", format="%d"),
    "customer_id": "Customer ID", "attempts": "Attempts", "completed": "Completed",
    "completed_volume_usd": st.column_config.NumberColumn("Completed volume (USD)", format="$%.2f"),
    "fee_revenue_usd": st.column_config.NumberColumn("Fee revenue (USD)", format="$%.2f"),
})
st.download_button("Download filtered transactions (CSV)", data=data.to_csv(index=False).encode("utf-8"),
                   file_name="fintech_filtered_transactions.csv", mime="text/csv")
st.divider()
st.subheader("Project architecture & data quality")
st.caption("Full-dataset pipeline evidence · independent of dashboard filters")
for col, (label, value, detail, color) in zip(st.columns(3), [
    ("Historical dbt tests", "24/24", "Passed in the recorded Snowflake build", GREEN),
    ("dbt SQL models", "6", "2 staging views · 4 analytical tables", BLUE),
    ("Distinct transactions", f"{len(fact):,}", f"{raw_count - len(fact):,} duplicate seed rows removed", TEAL),
]):
    with col:
        kpi_card(label, value, detail, color)
st.html("""
<div style="background:#152237;border:1px solid #2A3B52;border-radius:12px;padding:18px;margin:12px 0;">
<div style="color:#94A3B8;font-size:.8rem;text-transform:uppercase;letter-spacing:.06em;">Data architecture</div>
<div style="text-align:center;margin:12px auto;padding:10px;border:1px solid #60A5FA;border-radius:8px;max-width:280px;">Synthetic CSV seeds</div>
<div style="display:flex;gap:12px;flex-wrap:wrap;">
<div style="flex:1;min-width:220px;text-align:center;line-height:1.8;padding:12px;background:#0B1424;border-radius:8px;">
<div style="color:#60A5FA;font-weight:600;">Private warehouse path</div>
↓<br>Snowflake staging<br>↓<br>dbt fact and dimension models<br>↓<br>Analytical marts<br>↓<br><strong>Native Snowflake BI</strong>
</div>
<div style="flex:1;min-width:220px;text-align:center;line-height:1.8;padding:12px;background:#0B1424;border-radius:8px;">
<div style="color:#2DD4BF;font-weight:600;">Public demonstration path</div>
↓<br>Committed CSV seeds<br>↓<br>pandas transformation<br>↓<br>Equivalent metric definitions<br>↓<br><strong>Streamlit + Plotly</strong>
</div>
</div>
</div>
""")
st.markdown("""
**Warehouse reporting path:** Synthetic CSV seeds → Snowflake staging views → dbt customer dimension and transaction fact → analytical marts → native Snowflake dashboard.

**Public demonstration path:** Committed CSV seeds → equivalent pandas normalization and financial metric logic → interactive Streamlit charts. This path does not query Snowflake.

The historical dbt checks cover uniqueness, required fields, referential integrity, accepted values, amount integrity, mart grain and financial reconciliation. They are recorded build results, not tests executed by this app.
""")
st.markdown("[dbt build evidence](https://github.com/kushsha2002-droid/Fintech-Analytics-Snowflake-dbt/blob/main/dbt-build-results.png) · [dbt lineage](https://github.com/kushsha2002-droid/Fintech-Analytics-Snowflake-dbt/blob/main/dbt-lineage-graph.png) · [Business report](https://github.com/kushsha2002-droid/Fintech-Analytics-Snowflake-dbt/blob/main/docs/business_findings.md)")
st.markdown("#### Advanced data engineering & automated validation")
st.caption("Recorded Snowflake lab and GitHub Actions results · independent of dashboard filters")
for col, (label, value, detail, color) in zip(st.columns(3), [
    ("Incremental MERGE", "5,001 rows", "1 insert + 1 update; replay affected 0 rows", BLUE),
    ("SCD Type 2 snapshot", "501 versions", "500 current customers + 1 historical version", TEAL),
    ("GitHub Actions CI", "2/2 jobs", "First verified workflow run passed", GREEN),
]):
    with col:
        kpi_card(label, value, detail, color)
st.markdown("""
**Incremental processing:** A separate dbt fact model simulates a backdated transaction and a pending-to-completed update. Snowflake query history verifies one insert, one update and zero affected rows on replay.

**Customer history:** A separate check-strategy dbt snapshot preserves the previous Standard tier and the current Premium tier for a simulated customer upgrade. Reconciliation tests verify validity boundaries and exactly one current version per customer.

**Continuous integration:** GitHub Actions checks dbt project configuration, synthetic seed integrity and Streamlit dashboard regressions without connecting to Snowflake. The public app does not execute the labs, and their simulated changes are not included in its financial KPIs.
""")
st.markdown("[Incremental lab](https://github.com/kushsha2002-droid/Fintech-Analytics-Snowflake-dbt/blob/main/docs/incremental_processing.md) · [Snapshot lab](https://github.com/kushsha2002-droid/Fintech-Analytics-Snowflake-dbt/blob/main/docs/customer_history_snapshot.md) · [CI evidence](https://github.com/kushsha2002-droid/Fintech-Analytics-Snowflake-dbt/actions/runs/48771298528)")
st.caption(f"Data provenance: {raw_count:,} raw transaction rows, {len(fact):,} distinct rows. "
           "Financial amounts are aggregated in integer cents before conversion to USD. "
           "Fee revenue is simulated, not profit; customer value covers the selected period.")

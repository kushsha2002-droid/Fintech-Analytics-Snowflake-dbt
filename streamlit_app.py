from pathlib import Path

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
        fill="tozeroy", fillcolor="rgba(96,165,250,0.10)" if not percent else "rgba(45,212,191,0.10)",
        hovertemplate="%{x|%b %Y}<br>" + ("%{y:.2%}" if percent else "$%{y:,.2f}") + "<extra></extra>",
    ))
    polish(fig)
    fig.update_xaxes(tickformat="%b", dtick="M1")
    fig.update_yaxes(tickformat=".0%" if percent else "$,.0f", rangemode="tozero")
    if percent:
        fig.update_yaxes(range=[0, 1])
    return fig


def ranking(data, category, metric, percent=False, height=320):
    ordered = data.sort_values([metric, category], ascending=[True, False])
    colors = [RED if percent else MARKETS.get(x, BLUE) for x in ordered[category]]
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
st.sidebar.caption("Select one or multiple values in each filter.")
countries = sorted(fact["country"].unique())
months = sorted(fact["month"].unique())
types = sorted(fact["transaction_type"].unique())
chosen_countries = st.sidebar.multiselect("Customer country", countries, default=countries)
chosen_months = st.sidebar.multiselect("Transaction month", months, default=months)
chosen_types = st.sidebar.multiselect("Transaction type", types, default=types, format_func=str.title)
st.sidebar.divider()
st.sidebar.caption("Source: committed synthetic CSV seeds. No Snowflake connection or credentials are required.")
st.title("Fintech Transaction Intelligence")
st.caption("2025 PERFORMANCE ANALYTICS  /  SNOWFLAKE + DBT PORTFOLIO")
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
kpis = [
    ("Completed volume", money(data["volume_cents"].sum() / 100)),
    ("Simulated fee revenue", money(data["revenue_cents"].sum() / 100)),
    ("Transaction attempts", f"{attempts:,}"),
    ("Success rate", f"{completed / attempts:.2%}"),
    ("Transacting customers", f"{data['customer_id'].nunique():,}"),
    ("Failed transactions", f"{failed:,}"),
]
for offset in [0, 3]:
    for col, (label, value) in zip(st.columns(3), kpis[offset:offset + 3]):
        col.metric(label, value)
st.caption(f"Scope: {len(chosen_countries)} countries · {len(chosen_months)} months · {len(chosen_types)} transaction types")
monthly = aggregate(data, "month").sort_values("month")
geographic = aggregate(data, "country")
by_type = aggregate(data, "transaction_type")
by_type["transaction_type"] = by_type["transaction_type"].str.title()
customers = aggregate(data, "customer_id").sort_values(
    ["fee_revenue_usd", "customer_id"], ascending=[False, True]).head(10)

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

st.subheader("Transaction quality")
left, right = st.columns(2)
with left:
    st.markdown("**Transaction status distribution**")
    fig = go.Figure(go.Pie(
        labels=list(STATUS), values=[completed, failed, pending], hole=0.69,
        marker={"colors": list(STATUS.values())}, sort=False, textinfo="percent",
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
display = customers[["customer_id", "attempts", "completed", "completed_volume_usd", "fee_revenue_usd"]]
st.dataframe(display, hide_index=True, use_container_width=True, column_config={
    "customer_id": "Customer ID", "attempts": "Attempts", "completed": "Completed",
    "completed_volume_usd": st.column_config.NumberColumn("Completed volume (USD)", format="$%.2f"),
    "fee_revenue_usd": st.column_config.NumberColumn("Fee revenue (USD)", format="$%.2f"),
})
st.download_button("Download filtered transactions (CSV)", data=data.to_csv(index=False).encode("utf-8"),
                   file_name="fintech_filtered_transactions.csv", mime="text/csv")
st.divider()
st.caption(f"Data provenance: {raw_count:,} raw transaction rows, {len(fact):,} distinct rows. "
           "Financial amounts are aggregated in integer cents before conversion to USD. "
           "Fee revenue is simulated, not profit; customer value covers the selected period.")

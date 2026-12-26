import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(
    page_title="Zippto Night Owl Dashboard",
    page_icon="🦉",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Cached Data Loader (loads once, handles 317K+ rows smoothly) ---
@st.cache_data(show_spinner="Loading Zippto dataset...")
def load_data(path: str = "zippto_dashboard_data.parquet") -> pd.DataFrame:
    df = pd.read_parquet(path)
    df["order_date"] = pd.to_datetime(df["order_date"])
    return df

df = load_data()

# --- Sidebar Filters ---
st.sidebar.header("Filters")

cities = sorted(df["city"].dropna().unique().tolist())
sel_cities = st.sidebar.multiselect("City", options=cities, default=cities)

bands = sorted(df["hour_band"].dropna().unique().tolist())
sel_bands = st.sidebar.multiselect("Hour Band", options=bands, default=bands)

weeks = sorted(df["week_num"].dropna().unique().tolist())
sel_weeks = st.sidebar.slider(
    "Week Number",
    min_value=int(min(weeks)),
    max_value=int(max(weeks)),
    value=(int(min(weeks)), int(max(weeks))),
)

exp_groups = sorted(df["experiment_group"].dropna().unique().tolist())
sel_exp = st.sidebar.multiselect("Experiment Group", options=exp_groups, default=exp_groups)

# Apply filters
mask = (
    df["city"].isin(sel_cities)
    & df["hour_band"].isin(sel_bands)
    & df["week_num"].between(sel_weeks[0], sel_weeks[1])
    & df["experiment_group"].isin(sel_exp)
)
f = df.loc[mask]

st.title("🦉 Zippto Night Owl — Operations & Unit Economics")
st.caption(
    f"Showing **{len(f):,}** delivered orders "
    f"(Weeks {sel_weeks[0]}–{sel_weeks[1]} | "
    f"{', '.join(sel_cities) if sel_cities else 'None'})"
)

if f.empty:
    st.warning("No orders match the current filter selection. Try widening your filters.")
    st.stop()

# --- KPI Row ---
total_orders = len(f)
total_gmv = float(f["gmv"].sum())
aov = total_gmv / total_orders if total_orders > 0 else 0.0
margin_per_order = float(f["contribution_margin"].mean())
on_time_pct = float(f["on_time"].mean() * 100.0)

# Repeat rate: % of unique customers in the filtered view with 2+ orders
cust_counts = f.groupby("customer_id")["order_id"].count()
repeat_rate = float((cust_counts >= 2).mean() * 100.0) if len(cust_counts) > 0 else 0.0

k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric("Delivered Orders", f"{total_orders:,}")
k2.metric("GMV (INR)", f"₹{total_gmv/1e6:,.2f}M")
k3.metric("AOV (INR)", f"₹{aov:,.2f}")
k4.metric("Margin / Order", f"₹{margin_per_order:,.2f}")
k5.metric("Repeat Rate", f"{repeat_rate:,.2f}%")
k6.metric("On-Time %", f"{on_time_pct:,.2f}%")

st.divider()

# --- Visuals Row 1: Weekly Trend + City Comparison ---
c1, c2 = st.columns(2)

with c1:
    st.subheader("Weekly Orders & Margin Trend")
    wk = (
        f.groupby(["week_num", "hour_band"], as_index=False)
        .agg(orders=("order_id", "count"), avg_cm=("contribution_margin", "mean"))
    )
    fig_wk = px.line(
        wk, x="week_num", y="orders", color="hour_band", markers=True,
        labels={"week_num": "Week", "orders": "Delivered Orders", "hour_band": "Hour Band"},
    )
    fig_wk.update_layout(height=360, legend_title_text="")
    st.plotly_chart(fig_wk, use_container_width=True)

with c2:
    st.subheader("Contribution Margin per Order by City")
    city_cm = (
        f.groupby(["city", "hour_band"], as_index=False)
        .agg(avg_cm=("contribution_margin", "mean"), orders=("order_id", "count"))
    )
    fig_city = px.bar(
        city_cm, x="city", y="avg_cm", color="hour_band", barmode="group",
        labels={"city": "City", "avg_cm": "Avg CM / Order (INR)", "hour_band": "Hour Band"},
        text_auto=".1f",
    )
    fig_city.add_hline(y=0, line_dash="dash", line_color="red")
    fig_city.update_layout(height=360, legend_title_text="")
    st.plotly_chart(fig_city, use_container_width=True)

# --- Visuals Row 2: Experiment & On-Time ---
c3, c4 = st.columns(2)

with c3:
    st.subheader("Margin per Order by Experiment Group")
    exp_df = (
        f.groupby(["experiment_group", "hour_band"], as_index=False)
        .agg(avg_cm=("contribution_margin", "mean"), orders=("order_id", "count"))
    )
    fig_exp = px.bar(
        exp_df, x="experiment_group", y="avg_cm", color="hour_band", barmode="group",
        labels={"experiment_group": "Group", "avg_cm": "Avg CM / Order (INR)", "hour_band": "Hour Band"},
        text_auto=".1f",
    )
    fig_exp.add_hline(y=0, line_dash="dash", line_color="red")
    fig_exp.update_layout(height=340, legend_title_text="")
    st.plotly_chart(fig_exp, use_container_width=True)

with c4:
    st.subheader("On-Time % by Hour of Day")
    hr_df = (
        f.groupby("order_hour", as_index=False)
        .agg(on_time_pct=("on_time", lambda s: s.mean() * 100), orders=("order_id", "count"))
    )
    fig_hr = px.line(
        hr_df, x="order_hour", y="on_time_pct", markers=True,
        labels={"order_hour": "Hour (IST)", "on_time_pct": "On-Time %"},
    )
    fig_hr.update_layout(height=340, yaxis_range=[0, 100])
    st.plotly_chart(fig_hr, use_container_width=True)

st.divider()

# --- Drill-Down Table ---
st.subheader("Drill-Down Explorer")
drill_dim = st.selectbox(
    "Group drill-down table by:",
    options=["city", "store_id", "hour_band", "week_num", "experiment_group"],
    index=0,
)

drill = (
    f.groupby(drill_dim, as_index=False)
    .agg(
        orders=("order_id", "count"),
        unique_customers=("customer_id", "nunique"),
        gmv=("gmv", "sum"),
        aov=("gmv", "mean"),
        net_revenue=("net_revenue", "mean"),
        avg_rider_cost=("rider_cost", "mean"),
        avg_store_cost=("store_cost", "mean"),
        cm_per_order=("contribution_margin", "mean"),
        total_cm=("contribution_margin", "sum"),
        on_time_pct=("on_time", lambda s: s.mean() * 100),
    )
    .sort_values("orders", ascending=False)
)

st.dataframe(
    drill.style.format({
        "orders": "{:,}",
        "unique_customers": "{:,}",
        "gmv": "₹{:,.0f}",
        "aov": "₹{:,.2f}",
        "net_revenue": "₹{:,.2f}",
        "avg_rider_cost": "₹{:,.2f}",
        "avg_store_cost": "₹{:,.2f}",
        "cm_per_order": "₹{:,.2f}",
        "total_cm": "₹{:,.0f}",
        "on_time_pct": "{:.2f}%",
    }),
    use_container_width=True,
    height=380,
)

st.caption("Note: Day store_cost is ₹0.00 per cost_sheet.json (fixed ₹2,300/store-night applies only to night-enabled stores since launch).")
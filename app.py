"""
Air Operations Analytics Dashboard — Streamlit app
Run locally:   streamlit run app.py
Deploy free:   share.streamlit.io (see docs/Deployment_Guide.md)
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Air Operations Analytics",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------
# Theme
# ---------------------------------------------------------------
PRIMARY = "#0F6E56"
ACCENT = "#378ADD"
DANGER = "#D85A30"
WARNING = "#BA7517"
NEUTRAL = "#5F5E5A"
BG = "#0E1117"

st.markdown(
    """
    <style>
    .metric-card {
        background: #161A23;
        border: 1px solid #262B36;
        border-radius: 12px;
        padding: 18px 20px;
    }
    .metric-label { font-size: 13px; color: #9CA3AF; margin-bottom: 6px; }
    .metric-value { font-size: 28px; font-weight: 600; color: #FAFAFA; }
    .metric-delta-up { font-size: 13px; color: #2ECC71; }
    .metric-delta-down { font-size: 13px; color: #E74C3C; }
    section[data-testid="stSidebar"] { background-color: #10131A; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------
# Data
# ---------------------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv(
        "data/air_operations.csv",
        parse_dates=["flight_date", "scheduled_departure", "actual_departure",
                     "scheduled_arrival", "actual_arrival"],
    )
    df["month"] = df["flight_date"].dt.to_period("M").dt.to_timestamp()
    df["day_of_week"] = df["flight_date"].dt.day_name()
    df["hour"] = df["scheduled_departure"].dt.hour
    return df

df = load_data()

# ---------------------------------------------------------------
# Sidebar filters
# ---------------------------------------------------------------
st.sidebar.title("✈️ Air Operations")
st.sidebar.caption("Filters")

airlines = st.sidebar.multiselect("Airline", sorted(df["airline"].unique()), default=None)
origins = st.sidebar.multiselect("Origin airport", sorted(df["origin"].unique()), default=None)
date_range = st.sidebar.date_input(
    "Date range",
    value=(df["flight_date"].min().date(), df["flight_date"].max().date()),
)

filtered = df.copy()
if airlines:
    filtered = filtered[filtered["airline"].isin(airlines)]
if origins:
    filtered = filtered[filtered["origin"].isin(origins)]
if len(date_range) == 2:
    filtered = filtered[
        (filtered["flight_date"].dt.date >= date_range[0])
        & (filtered["flight_date"].dt.date <= date_range[1])
    ]

st.sidebar.divider()
st.sidebar.caption(f"{len(filtered):,} of {len(df):,} flights in view")

# ---------------------------------------------------------------
# Header + KPI row
# ---------------------------------------------------------------
st.title("Air Operations Analytics Dashboard")
st.caption("On-time performance · delay root-cause · gate utilization — single source of truth for operations leadership")

completed = filtered[filtered["status"] == "Completed"]
total_flights = len(filtered)
otp_pct = completed["on_time_flag"].mean() * 100 if len(completed) else 0
cancel_pct = (filtered["status"] == "Cancelled").mean() * 100 if len(filtered) else 0
avg_arr_delay = completed["arrival_delay_min"].mean() if len(completed) else 0
avg_turnaround = filtered["gate_turnaround_min"].mean() if len(filtered) else 0

c1, c2, c3, c4, c5 = st.columns(5)
metrics = [
    (c1, "Total flights", f"{total_flights:,}"),
    (c2, "On-time performance", f"{otp_pct:.1f}%"),
    (c3, "Cancellation rate", f"{cancel_pct:.1f}%"),
    (c4, "Avg arrival delay", f"{avg_arr_delay:.1f} min"),
    (c5, "Avg gate turnaround", f"{avg_turnaround:.1f} min"),
]
for col, label, value in metrics:
    col.markdown(
        f"""<div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
        </div>""",
        unsafe_allow_html=True,
    )

st.write("")

# ---------------------------------------------------------------
# Row 2: OTP trend + delay root cause
# ---------------------------------------------------------------
row2a, row2b = st.columns([1.3, 1])

with row2a:
    st.subheader("On-time performance trend")
    monthly = (
        filtered[filtered["status"] == "Completed"]
        .groupby("month")["on_time_flag"]
        .mean()
        .mul(100)
        .reset_index()
    )
    fig = px.line(monthly, x="month", y="on_time_flag", markers=True)
    fig.update_traces(line_color=ACCENT, marker=dict(size=7))
    fig.update_layout(
        template="plotly_dark", plot_bgcolor=BG, paper_bgcolor=BG,
        yaxis_title="OTP %", xaxis_title=None, height=340, margin=dict(t=10),
    )
    st.plotly_chart(fig, use_container_width=True)

with row2b:
    st.subheader("Delay root causes")
    causes = (
        filtered[filtered["delay_cause"] != "None"]["delay_cause"]
        .value_counts()
        .reset_index()
    )
    causes.columns = ["cause", "count"]
    fig = px.bar(causes.sort_values("count"), x="count", y="cause", orientation="h")
    fig.update_traces(marker_color=DANGER)
    fig.update_layout(
        template="plotly_dark", plot_bgcolor=BG, paper_bgcolor=BG,
        xaxis_title="Delay events", yaxis_title=None, height=340, margin=dict(t=10),
    )
    st.plotly_chart(fig, use_container_width=True)

# ---------------------------------------------------------------
# Row 3: Gate utilization + OTP heatmap by day/hour
# ---------------------------------------------------------------
row3a, row3b = st.columns(2)

with row3a:
    st.subheader("Busiest gates — avg turnaround")
    gate_summary = (
        filtered.groupby("gate")
        .agg(flights=("flight_id", "count"), avg_turnaround=("gate_turnaround_min", "mean"))
        .sort_values("flights", ascending=False)
        .head(12)
        .reset_index()
    )
    fig = px.bar(gate_summary, x="gate", y="avg_turnaround", color="flights",
                 color_continuous_scale=["#123", PRIMARY])
    fig.update_layout(
        template="plotly_dark", plot_bgcolor=BG, paper_bgcolor=BG,
        yaxis_title="Avg turnaround (min)", xaxis_title=None, height=340, margin=dict(t=10),
    )
    st.plotly_chart(fig, use_container_width=True)

with row3b:
    st.subheader("OTP heatmap — day of week × hour")
    heat = (
        filtered[filtered["status"] == "Completed"]
        .groupby(["day_of_week", "hour"])["on_time_flag"]
        .mean()
        .mul(100)
        .reset_index()
    )
    day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    heat["day_of_week"] = pd.Categorical(heat["day_of_week"], categories=day_order, ordered=True)
    pivot = heat.pivot(index="day_of_week", columns="hour", values="on_time_flag")
    fig = go.Figure(data=go.Heatmap(
        z=pivot.values, x=pivot.columns, y=pivot.index,
        colorscale="RdYlGn", zmin=60, zmax=100,
    ))
    fig.update_layout(
        template="plotly_dark", plot_bgcolor=BG, paper_bgcolor=BG,
        height=340, margin=dict(t=10),
    )
    st.plotly_chart(fig, use_container_width=True)

# ---------------------------------------------------------------
# Row 4: Route table
# ---------------------------------------------------------------
st.subheader("Top routes by volume")
routes = (
    filtered[filtered["status"] == "Completed"]
    .groupby(["origin", "destination"])
    .agg(
        flights=("flight_id", "count"),
        avg_arr_delay=("arrival_delay_min", "mean"),
        on_time_rate=("on_time_flag", "mean"),
    )
    .sort_values("flights", ascending=False)
    .head(10)
    .reset_index()
)
routes["avg_arr_delay"] = routes["avg_arr_delay"].round(1)
routes["on_time_rate"] = (routes["on_time_rate"] * 100).round(1)
st.dataframe(
    routes.rename(columns={
        "origin": "Origin", "destination": "Destination", "flights": "Flights",
        "avg_arr_delay": "Avg arrival delay (min)", "on_time_rate": "On-time rate (%)",
    }),
    use_container_width=True, hide_index=True,
)

st.caption("Data: synthetic Air Operations dataset · generate_data.py")

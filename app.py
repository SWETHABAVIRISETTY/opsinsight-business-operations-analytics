from pathlib import Path
import sqlite3
from datetime import date

import pandas as pd
import plotly.express as px
import streamlit as st

BASE_DIR = Path(__file__).parent
DATA_PATH = BASE_DIR / "data" / "sample_operations_data.csv"
DB_PATH = BASE_DIR / "data" / "opsinsight.db"
REQUIRED_COLUMNS = [
    "case_id", "date", "process", "region", "agent", "priority", "status",
    "resolution_hours", "sla_hours", "customer_rating", "rework", "channel"
]

st.set_page_config(page_title="OpsInsight | Business Operations Analytics", page_icon="📊", layout="wide")

@st.cache_data
def load_sample_data():
    df = pd.read_csv(DATA_PATH)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    return df


def validate_data(df):
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        return False, f"Missing required columns: {', '.join(missing)}"
    return True, "Data structure looks good."


def prepare_data(df):
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    for col in ["resolution_hours", "sla_hours", "customer_rating"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["rework"] = df["rework"].astype(str).str.lower().isin(["true", "1", "yes", "y"])
    df["status"] = df["status"].astype(str).str.title()
    df["priority"] = df["priority"].astype(str).str.title()
    df["sla_breached"] = df["resolution_hours"] > df["sla_hours"]
    df["within_sla"] = ~df["sla_breached"]
    return df.dropna(subset=["date", "resolution_hours", "sla_hours"])


def save_to_database(df):
    with sqlite3.connect(DB_PATH) as conn:
        df.to_sql("cases", conn, if_exists="replace", index=False)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_cases_date ON cases(date)")


def metric_delta(current, previous, suffix=""):
    if previous == 0 or pd.isna(previous):
        return None
    return f"{((current - previous) / abs(previous)) * 100:+.1f}%{suffix} vs previous period"

st.title("📊 OpsInsight")
st.subheader("Business Operations Analytics Platform")
st.caption("A practical operations dashboard for monitoring service quality, SLA performance, productivity and customer experience.")

with st.sidebar:
    st.header("Data & Filters")
    uploaded = st.file_uploader("Upload operations CSV", type=["csv"], help="Use the sample CSV as a template. Required columns are listed in the README.")
    if uploaded is not None:
        try:
            raw_df = pd.read_csv(uploaded)
            valid, message = validate_data(raw_df)
            if not valid:
                st.error(message)
                raw_df = load_sample_data()
            else:
                st.success("Uploaded file loaded.")
        except Exception as exc:
            st.error(f"Could not read file: {exc}")
            raw_df = load_sample_data()
    else:
        raw_df = load_sample_data()

    df_all = prepare_data(raw_df)
    if df_all.empty:
        st.error("No usable records found. Check date and numeric columns.")
        st.stop()

    min_date = df_all["date"].min().date()
    max_date = df_all["date"].max().date()
    date_range = st.date_input("Date range", value=(min_date, max_date), min_value=min_date, max_value=max_date)
    processes = st.multiselect("Process", sorted(df_all["process"].dropna().unique()), default=sorted(df_all["process"].dropna().unique()))
    regions = st.multiselect("Region", sorted(df_all["region"].dropna().unique()), default=sorted(df_all["region"].dropna().unique()))
    priorities = st.multiselect("Priority", sorted(df_all["priority"].dropna().unique()), default=sorted(df_all["priority"].dropna().unique()))
    st.divider()
    if st.button("Save current dataset to SQLite", use_container_width=True):
        save_to_database(df_all)
        st.success("Dataset saved to data/opsinsight.db")

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

filtered = df_all[
    df_all["date"].dt.date.between(start_date, end_date)
    & df_all["process"].isin(processes)
    & df_all["region"].isin(regions)
    & df_all["priority"].isin(priorities)
].copy()

if filtered.empty:
    st.warning("No records match the selected filters. Adjust the filters in the sidebar.")
    st.stop()

# KPI calculations
case_count = len(filtered)
closed = filtered[filtered["status"].eq("Closed")]
resolution_rate = len(closed) / case_count * 100
sla_rate = filtered["within_sla"].mean() * 100
avg_resolution = filtered["resolution_hours"].mean()
avg_rating = filtered["customer_rating"].mean()
rework_rate = filtered["rework"].mean() * 100

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total cases", f"{case_count:,}")
c2.metric("Resolution rate", f"{resolution_rate:.1f}%")
c3.metric("Within SLA", f"{sla_rate:.1f}%")
c4.metric("Avg. resolution", f"{avg_resolution:.1f} hrs")
c5.metric("Customer rating", f"{avg_rating:.2f}/5")

st.divider()
tab_overview, tab_process, tab_agents, tab_data = st.tabs(["Overview", "Process Analysis", "Team Performance", "Data Explorer"])

with tab_overview:
    left, right = st.columns(2)
    with left:
        daily = filtered.groupby(filtered["date"].dt.date).size().reset_index(name="cases")
        daily.columns = ["date", "cases"]
        fig = px.line(daily, x="date", y="cases", markers=True, title="Daily case volume")
        fig.update_layout(xaxis_title="Date", yaxis_title="Cases")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        status_counts = filtered["status"].value_counts().rename_axis("status").reset_index(name="cases")
        fig = px.pie(status_counts, names="status", values="cases", hole=0.48, title="Case status mix")
        st.plotly_chart(fig, use_container_width=True)

    left, right = st.columns(2)
    with left:
        priority_data = filtered.groupby("priority").size().reset_index(name="cases")
        fig = px.bar(priority_data, x="priority", y="cases", color="priority", title="Cases by priority")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        channel_data = filtered.groupby("channel").size().reset_index(name="cases")
        fig = px.bar(channel_data, x="channel", y="cases", title="Cases by intake channel")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Automated operational observations")
    observations = []
    process_sla = filtered.groupby("process")["within_sla"].mean().sort_values()
    if len(process_sla):
        observations.append(f"**SLA watch:** {process_sla.index[0]} has the lowest within-SLA rate ({process_sla.iloc[0]*100:.1f}%). Review its workload, hand-offs and escalation process.")
    region_volume = filtered.groupby("region").size().sort_values(ascending=False)
    if len(region_volume):
        observations.append(f"**Workload:** {region_volume.index[0]} has the highest case volume ({region_volume.iloc[0]} cases). Check whether staffing matches demand.")
    if rework_rate > 10:
        observations.append(f"**Quality:** Rework is {rework_rate:.1f}%. Review recurring error reasons and consider a short refresher for the affected process.")
    else:
        observations.append(f"**Quality:** Rework is {rework_rate:.1f}%. Continue monitoring repeat cases and common error patterns.")
    if avg_rating < 3.5:
        observations.append(f"**Customer experience:** Average rating is {avg_rating:.2f}/5. Review low-rated cases and response quality.")
    else:
        observations.append(f"**Customer experience:** Average rating is {avg_rating:.2f}/5. Identify practices from highly rated cases that can be repeated.")
    for item in observations:
        st.markdown(f"- {item}")

with tab_process:
    process_summary = filtered.groupby("process").agg(
        Cases=("case_id", "count"),
        Avg_Resolution_Hours=("resolution_hours", "mean"),
        SLA_Compliance=("within_sla", "mean"),
        Rework_Rate=("rework", "mean"),
        Avg_Customer_Rating=("customer_rating", "mean")
    ).reset_index()
    process_summary["SLA_Compliance"] *= 100
    process_summary["Rework_Rate"] *= 100
    st.dataframe(process_summary.style.format({"Avg_Resolution_Hours": "{:.2f}", "SLA_Compliance": "{:.1f}%", "Rework_Rate": "{:.1f}%", "Avg_Customer_Rating": "{:.2f}"}), use_container_width=True, hide_index=True)
    fig = px.bar(process_summary, x="process", y="SLA_Compliance", color="process", title="SLA compliance by process", range_y=[0, 100])
    st.plotly_chart(fig, use_container_width=True)
    scatter_data = filtered.copy()
    scatter_data["rework_flag"] = scatter_data["rework"].astype(int) + 1
    fig = px.scatter(scatter_data, x="resolution_hours", y="customer_rating", color="process", size="rework_flag", hover_data=["case_id", "priority", "region"], title="Resolution time vs customer rating")
    st.plotly_chart(fig, use_container_width=True)

with tab_agents:
    agent_summary = filtered.groupby("agent").agg(
        Cases_Handled=("case_id", "count"),
        Closed_Cases=("status", lambda s: (s == "Closed").sum()),
        SLA_Compliance=("within_sla", "mean"),
        Avg_Resolution_Hours=("resolution_hours", "mean"),
        Avg_Customer_Rating=("customer_rating", "mean")
    ).reset_index()
    agent_summary["SLA_Compliance"] *= 100
    st.dataframe(agent_summary.style.format({"SLA_Compliance": "{:.1f}%", "Avg_Resolution_Hours": "{:.2f}", "Avg_Customer_Rating": "{:.2f}"}), use_container_width=True, hide_index=True)
    fig = px.bar(agent_summary.sort_values("Cases_Handled", ascending=False), x="agent", y="Cases_Handled", title="Cases handled by team member")
    st.plotly_chart(fig, use_container_width=True)
    st.caption("This is an operational comparison view, not a standalone employee appraisal. Interpret results alongside case complexity and shift allocation.")

with tab_data:
    st.markdown("#### Filtered case records")
    st.dataframe(filtered[REQUIRED_COLUMNS + ["sla_breached"]], use_container_width=True, hide_index=True)
    csv = filtered[REQUIRED_COLUMNS].to_csv(index=False).encode("utf-8")
    st.download_button("Download filtered records (CSV)", csv, file_name="opsinsight_filtered_cases.csv", mime="text/csv")
    st.markdown("#### Data quality checks")
    quality = pd.DataFrame({
        "Check": ["Duplicate case IDs", "Missing customer ratings", "Negative resolution hours", "SLA hours less than or equal to zero"],
        "Count": [filtered["case_id"].duplicated().sum(), filtered["customer_rating"].isna().sum(), (filtered["resolution_hours"] < 0).sum(), (filtered["sla_hours"] <= 0).sum()]
    })
    st.dataframe(quality, use_container_width=True, hide_index=True)

st.divider()
st.caption("OpsInsight is a portfolio demonstration using synthetic sample records. Replace the sample file with authorized, anonymized operational data before using it for real business decisions.")

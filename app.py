import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from scipy import stats

# ── Page config ──────────────────────────────────────────
st.set_page_config(
    page_title="Claims Anomaly Detection",
    page_icon="🏥",
    layout="wide"
)

# ── Generate synthetic CMS-style claims data ─────────────
@st.cache_data
def generate_claims_data():
    np.random.seed(42)
    n = 500

    provider_ids = [f"NPI{str(i).zfill(7)}" for i in range(1, 51)]
    cpt_codes = ["99213", "99214", "72148", "93306", "83036", "71046", "73721", "99232"]
    icd10_codes = ["M54.5", "E11.65", "I10", "J18.9", "M23.201", "I24.9", "E78.5", "M51.16"]
    states = ["IL", "TX", "NY", "CA", "WA", "FL", "OH", "PA"]

    data = {
        "claim_id": [f"CLM{str(i).zfill(6)}" for i in range(1, n+1)],
        "provider_id": np.random.choice(provider_ids, n),
        "cpt_code": np.random.choice(cpt_codes, n),
        "icd10_code": np.random.choice(icd10_codes, n),
        "state": np.random.choice(states, n),
        "claim_amount": np.random.lognormal(mean=5.5, sigma=0.8, size=n).round(2),
        "service_date": pd.date_range(start="2024-01-01", periods=n, freq="12h").strftime("%Y-%m-%d"),
        "units_billed": np.random.choice([1, 2, 3, 4, 5], n, p=[0.6, 0.2, 0.1, 0.05, 0.05]),
        "claim_status": np.random.choice(["Approved", "Pending", "Denied"], n, p=[0.75, 0.15, 0.10])
    }

    df = pd.DataFrame(data)

    # Inject anomalies — 5% of claims
    anomaly_idx = np.random.choice(df.index, size=25, replace=False)
    df.loc[anomaly_idx, "claim_amount"] = df.loc[anomaly_idx, "claim_amount"] * np.random.uniform(4, 8, size=25)
    df.loc[anomaly_idx, "units_billed"] = 5

    return df

# ── Anomaly detection ─────────────────────────────────────
def detect_anomalies(df):
    # Z-score method — flag claims more than 2.5 std devs from mean
    df = df.copy()
    z_scores = np.abs(stats.zscore(df["claim_amount"]))
    df["z_score"] = z_scores.round(2)
    df["is_anomaly"] = z_scores > 2.5

    # Flag reason
    mean_amt = df["claim_amount"].mean()
    df["flag_reason"] = df.apply(
        lambda row: (
            "High claim amount (>2.5σ from mean)" if row["z_score"] > 2.5 and row["claim_amount"] > mean_amt
            else "Unusual units billed" if row["units_billed"] == 5
            else "Normal"
        ), axis=1
    )
    return df

# ── Main app ──────────────────────────────────────────────
def main():
    # Header
    st.title("🏥 Healthcare Claims Anomaly Detection")
    st.markdown("**Interactive dashboard for identifying billing anomalies in CMS-style claims data**")
    st.markdown("---")

    # Load and process data
    df_raw = generate_claims_data()
    df = detect_anomalies(df_raw)

    # ── Sidebar filters ───────────────────────────────────
    st.sidebar.header("🔍 Filters")

    selected_states = st.sidebar.multiselect(
        "State", options=sorted(df["state"].unique()), default=sorted(df["state"].unique())
    )
    selected_status = st.sidebar.multiselect(
        "Claim Status", options=df["claim_status"].unique(), default=df["claim_status"].unique()
    )
    show_anomalies_only = st.sidebar.checkbox("Show anomalies only", value=False)

    # Apply filters
    df_filtered = df[
        (df["state"].isin(selected_states)) &
        (df["claim_status"].isin(selected_status))
    ]
    if show_anomalies_only:
        df_filtered = df_filtered[df_filtered["is_anomaly"]]

    # ── KPI metrics ───────────────────────────────────────
    col1, col2, col3, col4 = st.columns(4)
    total_claims = len(df_filtered)
    total_anomalies = df_filtered["is_anomaly"].sum()
    anomaly_rate = (total_anomalies / total_claims * 100) if total_claims > 0 else 0
    total_amount = df_filtered["claim_amount"].sum()

    col1.metric("Total Claims", f"{total_claims:,}")
    col2.metric("Anomalies Detected", f"{total_anomalies:,}")
    col3.metric("Anomaly Rate", f"{anomaly_rate:.1f}%")
    col4.metric("Total Billed", f"${total_amount:,.0f}")

    st.markdown("---")

    # ── Charts ────────────────────────────────────────────
    col_left, col_right = st.columns(2)

    with col_left:
        st.subheader("📊 Claim Amount Distribution")
        fig1 = px.histogram(
            df_filtered, x="claim_amount", color="is_anomaly",
            color_discrete_map={True: "#ef4444", False: "#3b82f6"},
            labels={"claim_amount": "Claim Amount ($)", "is_anomaly": "Anomaly"},
            nbins=40
        )
        fig1.update_layout(height=350)
        st.plotly_chart(fig1, use_container_width=True)

    with col_right:
        st.subheader("🗺️ Anomalies by State")
        state_summary = df_filtered.groupby("state")["is_anomaly"].sum().reset_index()
        state_summary.columns = ["state", "anomaly_count"]
        fig2 = px.bar(
            state_summary, x="state", y="anomaly_count",
            color="anomaly_count", color_continuous_scale="Reds",
            labels={"anomaly_count": "Anomaly Count", "state": "State"}
        )
        fig2.update_layout(height=350)
        st.plotly_chart(fig2, use_container_width=True)

    col_left2, col_right2 = st.columns(2)

    with col_left2:
        st.subheader("💊 Top CPT Codes by Anomaly")
        cpt_anomalies = df_filtered[df_filtered["is_anomaly"]].groupby("cpt_code").size().reset_index()
        cpt_anomalies.columns = ["cpt_code", "count"]
        cpt_anomalies = cpt_anomalies.sort_values("count", ascending=True)
        fig3 = px.bar(
            cpt_anomalies, x="count", y="cpt_code", orientation="h",
            color="count", color_continuous_scale="Oranges",
            labels={"count": "Anomaly Count", "cpt_code": "CPT Code"}
        )
        fig3.update_layout(height=350)
        st.plotly_chart(fig3, use_container_width=True)

    with col_right2:
        st.subheader("📈 Claims Over Time")
        df_filtered["service_date"] = pd.to_datetime(df_filtered["service_date"])
        time_series = df_filtered.groupby(["service_date", "is_anomaly"]).size().reset_index()
        time_series.columns = ["date", "is_anomaly", "count"]
        fig4 = px.line(
            time_series, x="date", y="count", color="is_anomaly",
            color_discrete_map={True: "#ef4444", False: "#3b82f6"},
            labels={"count": "Claims", "date": "Date", "is_anomaly": "Anomaly"}
        )
        fig4.update_layout(height=350)
        st.plotly_chart(fig4, use_container_width=True)

    # ── Flagged claims table ──────────────────────────────
    st.markdown("---")
    st.subheader("🚨 Flagged Claims")

    flagged = df_filtered[df_filtered["is_anomaly"]][[
        "claim_id", "provider_id", "cpt_code", "icd10_code",
        "state", "claim_amount", "units_billed", "z_score", "flag_reason"
    ]].sort_values("z_score", ascending=False)

    st.dataframe(
        flagged.style.format({"claim_amount": "${:,.2f}", "z_score": "{:.2f}"}),
        use_container_width=True,
        height=300
    )

    # Download button
    csv = flagged.to_csv(index=False)
    st.download_button(
        label="⬇️ Download Flagged Claims CSV",
        data=csv,
        file_name="flagged_claims.csv",
        mime="text/csv"
    )

    st.markdown("---")
    st.caption("Built by Neha Pannala | AI Engineer | Healthcare & Consulting Domain")

if __name__ == "__main__":
    main()
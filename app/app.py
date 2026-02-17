import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import os

# Page Configuration
st.set_page_config(
    page_title="Customer Segmentation Dashboard",
    layout="wide"
)

sns.set_theme(style="whitegrid")

# Load Data
@st.cache_data
def load_data():
    base_path = os.path.dirname(__file__)
    file_path = os.path.join(base_path, "segment_summary.csv")
    return pd.read_csv(file_path)

df = load_data()

# Strategy Mapping
strategy_map = {
    "champions": "Protect & retain through VIP programs, exclusive offers, referral incentives, and personalized rewards.",
    "loyal_customers": "Upsell via bundles, loyalty tier upgrades, and cross-sell recommendations.",
    "at_risk": "Launch targeted win-back campaigns with time-sensitive personalized incentives.",
    "potential_loyalists": "Encourage repeat purchases through engagement emails and loyalty enrollment prompts.",
    "new_customers": "Convert to repeat buyers using welcome campaigns and first-repeat discounts.",
    "need_attention": "Re-engage through reminder campaigns and moderate promotional offers.",
    "about_to_sleep": "Prevent churn using urgency-driven notifications and limited-time offers.",
    "promising": "Increase engagement with light promotions and product discovery emails.",
    "hibernating": "Run low-cost automated reactivation campaigns."
}

# Sidebar Navigation
page = st.sidebar.radio(
    "Navigation",
    ["Executive Overview", "Segmentation Insights", "Revenue Concentration"]
)

# Executive Overview
if page == "Executive Overview":

    st.title("Executive Overview")

    total_customers = df["Customers"].sum()
    total_revenue = df["Revenue"].sum()
    top_segment = df.sort_values(by="% Revenue", ascending=False).iloc[0]

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Customers", f"{int(total_customers):,}")
    col2.metric("Total Revenue", f"{total_revenue:,.0f}")
    col3.metric("Top Revenue Segment", top_segment["Segment"].title())

    st.markdown("---")

    st.markdown(
        """
        Revenue concentration analysis reveals that a small proportion of customers
        drive the majority of business performance. Strategic retention focus
        on high-value segments is critical for revenue stability.
        """
    )

# Segmentation Insights
elif page == "Segmentation Insights":

    st.title("Segmentation Insights")

    # Customer Distribution
    st.subheader("Customer Distribution by Segment")

    df_sorted_customers = df.sort_values(by="% Customers", ascending=False)

    fig1, ax1 = plt.subplots(figsize=(9,5))
    bars1 = ax1.bar(
        df_sorted_customers["Segment"],
        df_sorted_customers["% Customers"],
        color="#6BAED6"
    )

    ax1.set_ylabel("% Customers")
    ax1.set_xticklabels(df_sorted_customers["Segment"], rotation=40)

    for bar in bars1:
        height = bar.get_height()
        ax1.text(
            bar.get_x() + bar.get_width()/2,
            height + 0.5,
            f"{height:.1f}%",
            ha='center',
            fontsize=9
        )

    plt.tight_layout()
    st.pyplot(fig1)

    # Revenue Distribution
    st.subheader("Revenue Contribution by Segment")

    df_sorted_revenue = df.sort_values(by="% Revenue", ascending=False)

    fig2, ax2 = plt.subplots(figsize=(9,5))
    bars2 = ax2.bar(
        df_sorted_revenue["Segment"],
        df_sorted_revenue["% Revenue"],
        color="#08306B"
    )

    ax2.set_ylabel("% Revenue")
    ax2.set_xticklabels(df_sorted_revenue["Segment"], rotation=40)

    for bar in bars2:
        height = bar.get_height()
        ax2.text(
            bar.get_x() + bar.get_width()/2,
            height + 0.5,
            f"{height:.1f}%",
            ha='center',
            fontsize=9
        )

    plt.tight_layout()
    st.pyplot(fig2)

    st.markdown("---")

    # Deep Dive
    st.subheader("Segment Deep Dive")

    selected_segment = st.selectbox(
        "Select a Segment",
        df["Segment"]
    )

    segment_data = df[df["Segment"] == selected_segment].iloc[0]

    col1, col2, col3 = st.columns(3)
    col1.metric("Customers", f"{int(segment_data['Customers']):,}")
    col2.metric("% Revenue", f"{segment_data['% Revenue']:.2f}%")
    col3.metric("Priority Level", segment_data["Priority"])

    st.markdown("### Behavioral Metrics")
    st.write(f"**Avg Recency:** {segment_data['Avg_Recency']:.2f} days")
    st.write(f"**Avg Frequency:** {segment_data['Avg_Frequency']:.2f}")
    st.write(f"**Avg Monetary:** {segment_data['Avg_Monetary']:.2f}")

    st.markdown("### Recommended Strategy")
    st.info(strategy_map.get(selected_segment.lower(), "Strategy not defined."))

    st.markdown("---")
    st.subheader("RFM Behavioral Heatmap")

    # Prepare heatmap data
    heatmap_data = df[["Segment", "Avg_Recency", "Avg_Frequency", "Avg_Monetary"]]
    heatmap_data = heatmap_data.set_index("Segment")

    fig3, ax3 = plt.subplots(figsize=(8,6))
    sns.heatmap(
        heatmap_data,
        annot=True,
        fmt=".0f",
        cmap="YlGnBu",
        ax=ax3
    )

    ax3.set_title("Segment-Level Average RFM Metrics")
    plt.tight_layout()
    st.pyplot(fig3)

# Revenue Concentration
elif page == "Revenue Concentration":

    st.title("Revenue Concentration Analysis")

    # Sort customers by revenue proxy
    df_sorted = df.sort_values(by="Revenue", ascending=False).reset_index(drop=True)

    df_sorted["cumulative_revenue"] = df_sorted["Revenue"].cumsum()
    total_revenue = df_sorted["Revenue"].sum()

    df_sorted["cumulative_revenue_pct"] = (
        df_sorted["cumulative_revenue"] / total_revenue * 100
    )

    df_sorted["customer_pct"] = (
        np.arange(1, len(df_sorted)+1) / len(df_sorted) * 100
    )

    fig, ax = plt.subplots(figsize=(8,5))
    ax.plot(df_sorted["customer_pct"], df_sorted["cumulative_revenue_pct"])
    ax.set_xlabel("Cumulative % of Segments")
    ax.set_ylabel("Cumulative % of Revenue")
    ax.set_title("Pareto Curve")

    plt.tight_layout()
    st.pyplot(fig)

    st.markdown("---")

    # Financial Simulation
    st.subheader("Retention Impact Simulation")

    selected_segment = st.selectbox(
        "Select Segment for Simulation",
        df["Segment"],
        key="simulation"
    )

    segment_data = df[df["Segment"] == selected_segment].iloc[0]

    retention_improvement = st.slider(
        "Retention Improvement (%)",
        0, 10, 2
    )

    revenue_preserved = segment_data["Revenue"] * (retention_improvement / 100)

    st.metric(
        "Estimated Revenue Preserved",
        f"{revenue_preserved:,.0f}"
    )

    st.caption(
        "Even small retention improvements in high-value segments yield significant financial impact."
    )
# Revenue Distribution
    st.subheader("Revenue Contribution by Segment")

    df_sorted_revenue = df.sort_values(by="% Revenue", ascending=False)

    fig2, ax2 = plt.subplots(figsize=(9,5))
    bars2 = ax2.bar(
        df_sorted_revenue["Segment"],
        df_sorted_revenue["% Revenue"],
        color="#08306B"
    )

    ax2.set_ylabel("% Revenue")
    ax2.set_xticklabels(df_sorted_revenue["Segment"], rotation=40)

    for bar in bars2:
        height = bar.get_height()
        ax2.text(
            bar.get_x() + bar.get_width()/2,
            height + 0.5,
            f"{height:.1f}%",
            ha='center',
            fontsize=9
        )

    plt.tight_layout()
    st.pyplot(fig2)

    st.markdown("---")

    # Deep Dive
    st.subheader("Segment Deep Dive")

    selected_segment = st.selectbox(
        "Select a Segment",
        df["Segment"]
    )

    segment_data = df[df["Segment"] == selected_segment].iloc[0]

    col1, col2, col3 = st.columns(3)
    col1.metric("Customers", f"{int(segment_data['Customers']):,}")
    col2.metric("% Revenue", f"{segment_data['% Revenue']:.2f}%")
    col3.metric("Priority Level", segment_data["Priority"])

    st.markdown("### Behavioral Metrics")
    st.write(f"**Avg Recency:** {segment_data['Avg_Recency']:.2f} days")
    st.write(f"**Avg Frequency:** {segment_data['Avg_Frequency']:.2f}")
    st.write(f"**Avg Monetary:** {segment_data['Avg_Monetary']:.2f}")

    st.markdown("### Recommended Strategy")
    st.info(strategy_map.get(selected_segment.lower(), "Strategy not defined."))

# Revenue Concentration
elif page == "Revenue Concentration":

    st.title("Revenue Concentration Analysis")

    # Sort customers by revenue proxy
    df_sorted = df.sort_values(by="Revenue", ascending=False).reset_index(drop=True)

    df_sorted["cumulative_revenue"] = df_sorted["Revenue"].cumsum()
    total_revenue = df_sorted["Revenue"].sum()

    df_sorted["cumulative_revenue_pct"] = (
        df_sorted["cumulative_revenue"] / total_revenue * 100
    )

    df_sorted["customer_pct"] = (
        np.arange(1, len(df_sorted)+1) / len(df_sorted) * 100
    )

    fig, ax = plt.subplots(figsize=(8,5))
    ax.plot(df_sorted["customer_pct"], df_sorted["cumulative_revenue_pct"])
    ax.set_xlabel("Cumulative % of Segments")
    ax.set_ylabel("Cumulative % of Revenue")
    ax.set_title("Pareto Curve")

    plt.tight_layout()
    st.pyplot(fig)

    st.markdown("---")

    # Financial Simulation
    st.subheader("Retention Impact Simulation")

    selected_segment = st.selectbox(
        "Select Segment for Simulation",
        df["Segment"],
        key="simulation"
    )

    segment_data = df[df["Segment"] == selected_segment].iloc[0]

    retention_improvement = st.slider(
        "Retention Improvement (%)",
        0, 10, 2
    )

    revenue_preserved = segment_data["Revenue"] * (retention_improvement / 100)

    st.metric(
        "Estimated Revenue Preserved",
        f"{revenue_preserved:,.0f}"
    )

    st.caption(
        "Even small retention improvements in high-value segments yield significant financial impact."
    )
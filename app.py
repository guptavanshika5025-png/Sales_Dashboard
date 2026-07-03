"""
Sales Dashboard with Sentiment Analysis
----------------------------------------
A Streamlit web app that visualizes sales data with Plotly charts and
performs customer review sentiment analysis using TextBlob.

Run with:
    streamlit run app.py
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from textblob import TextBlob

# --------------------------------------------------------------------------
# Page configuration
# --------------------------------------------------------------------------
st.set_page_config(
    page_title="Sales Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------------------------------------------------------
# Data loading
# --------------------------------------------------------------------------
@st.cache_data
def load_data(path: str = "data/sales_data.csv") -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["Date"])
    return df


@st.cache_data
def add_sentiment(df: pd.DataFrame) -> pd.DataFrame:
    """Use TextBlob to score each review's polarity and label sentiment."""
    df = df.copy()

    def get_polarity(text: str) -> float:
        return TextBlob(str(text)).sentiment.polarity

    def get_label(polarity: float) -> str:
        if polarity > 0.1:
            return "Positive"
        elif polarity < -0.1:
            return "Negative"
        else:
            return "Neutral"

    df["Polarity"] = df["Review"].apply(get_polarity)
    df["Sentiment"] = df["Polarity"].apply(get_label)
    return df


df_raw = load_data()
df = add_sentiment(df_raw)

# --------------------------------------------------------------------------
# Sidebar filters
# --------------------------------------------------------------------------
st.sidebar.header("🔍 Filters")

min_date, max_date = df["Date"].min(), df["Date"].max()
date_range = st.sidebar.date_input(
    "Date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

regions = st.sidebar.multiselect(
    "Region", options=sorted(df["Region"].unique()), default=sorted(df["Region"].unique())
)

categories = st.sidebar.multiselect(
    "Category", options=sorted(df["Category"].unique()), default=sorted(df["Category"].unique())
)

sentiments = st.sidebar.multiselect(
    "Review Sentiment",
    options=["Positive", "Neutral", "Negative"],
    default=["Positive", "Neutral", "Negative"],
)

# Apply filters
if len(date_range) == 2:
    start, end = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
    mask_date = (df["Date"] >= start) & (df["Date"] <= end)
else:
    mask_date = pd.Series(True, index=df.index)

filtered = df[
    mask_date
    & df["Region"].isin(regions)
    & df["Category"].isin(categories)
    & df["Sentiment"].isin(sentiments)
]

st.sidebar.markdown("---")
st.sidebar.caption(f"Showing **{len(filtered)}** of **{len(df)}** orders")

# --------------------------------------------------------------------------
# Header
# --------------------------------------------------------------------------
st.title("📊 Sales Dashboard")
st.caption("Interactive sales analytics with Streamlit, Plotly, and TextBlob sentiment analysis")

if filtered.empty:
    st.warning("No data matches the selected filters. Please adjust your filters.")
    st.stop()

# --------------------------------------------------------------------------
# KPI row
# --------------------------------------------------------------------------
total_sales = filtered["Sales"].sum()
total_orders = filtered["OrderID"].nunique()
total_units = filtered["Units"].sum()
avg_order_value = total_sales / total_orders if total_orders else 0
avg_polarity = filtered["Polarity"].mean()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("💰 Total Sales", f"${total_sales:,.0f}")
k2.metric("🧾 Total Orders", f"{total_orders:,}")
k3.metric("📦 Units Sold", f"{total_units:,}")
k4.metric("🎯 Avg Order Value", f"${avg_order_value:,.2f}")
k5.metric("🙂 Avg Sentiment Score", f"{avg_polarity:+.2f}")

st.markdown("---")

# --------------------------------------------------------------------------
# Row 1: Sales trend + Sales by category
# --------------------------------------------------------------------------
c1, c2 = st.columns((2, 1))

with c1:
    st.subheader("Sales Trend Over Time")
    trend = filtered.groupby(filtered["Date"].dt.to_period("M"))["Sales"].sum().reset_index()
    trend["Date"] = trend["Date"].dt.to_timestamp()
    fig_trend = px.line(
        trend, x="Date", y="Sales", markers=True,
        labels={"Sales": "Sales ($)", "Date": "Month"},
    )
    fig_trend.update_traces(line_color="#636EFA")
    fig_trend.update_layout(hovermode="x unified", margin=dict(t=20))
    st.plotly_chart(fig_trend, use_container_width=True)

with c2:
    st.subheader("Sales by Category")
    cat_sales = filtered.groupby("Category")["Sales"].sum().reset_index().sort_values("Sales")
    fig_cat = px.bar(
        cat_sales, x="Sales", y="Category", orientation="h",
        color="Sales", color_continuous_scale="Blues",
    )
    fig_cat.update_layout(margin=dict(t=20), coloraxis_showscale=False)
    st.plotly_chart(fig_cat, use_container_width=True)

# --------------------------------------------------------------------------
# Row 2: Sales by region + Top products
# --------------------------------------------------------------------------
c3, c4 = st.columns(2)

with c3:
    st.subheader("Sales Distribution by Region")
    region_sales = filtered.groupby("Region")["Sales"].sum().reset_index()
    fig_region = px.pie(
        region_sales, names="Region", values="Sales", hole=0.45,
        color_discrete_sequence=px.colors.sequential.RdBu,
    )
    fig_region.update_layout(margin=dict(t=20))
    st.plotly_chart(fig_region, use_container_width=True)

with c4:
    st.subheader("Top 10 Products by Sales")
    top_products = (
        filtered.groupby("Product")["Sales"].sum().reset_index()
        .sort_values("Sales", ascending=False).head(10)
    )
    fig_top = px.bar(
        top_products, x="Product", y="Sales", color="Sales",
        color_continuous_scale="Teal",
    )
    fig_top.update_layout(margin=dict(t=20), coloraxis_showscale=False, xaxis_tickangle=-30)
    st.plotly_chart(fig_top, use_container_width=True)

st.markdown("---")

# --------------------------------------------------------------------------
# Row 3: Sentiment analysis section
# --------------------------------------------------------------------------
st.header("💬 Customer Review Sentiment Analysis (TextBlob)")

s1, s2 = st.columns((1, 2))

with s1:
    st.subheader("Sentiment Breakdown")
    sentiment_counts = filtered["Sentiment"].value_counts().reset_index()
    sentiment_counts.columns = ["Sentiment", "Count"]
    color_map = {"Positive": "#2ECC71", "Neutral": "#F1C40F", "Negative": "#E74C3C"}
    fig_sent = px.pie(
        sentiment_counts, names="Sentiment", values="Count",
        color="Sentiment", color_discrete_map=color_map, hole=0.4,
    )
    fig_sent.update_layout(margin=dict(t=20))
    st.plotly_chart(fig_sent, use_container_width=True)

with s2:
    st.subheader("Sentiment Polarity Distribution")
    fig_hist = px.histogram(
        filtered, x="Polarity", color="Sentiment", nbins=30,
        color_discrete_map=color_map,
        labels={"Polarity": "Sentiment Polarity (-1 = Negative, +1 = Positive)"},
    )
    fig_hist.update_layout(margin=dict(t=20), bargap=0.05)
    st.plotly_chart(fig_hist, use_container_width=True)

st.subheader("Average Sentiment Polarity by Category")
cat_sentiment = filtered.groupby("Category")["Polarity"].mean().reset_index().sort_values("Polarity")
fig_cat_sent = px.bar(
    cat_sentiment, x="Polarity", y="Category", orientation="h",
    color="Polarity", color_continuous_scale="RdYlGn",
)
fig_cat_sent.update_layout(margin=dict(t=20))
st.plotly_chart(fig_cat_sent, use_container_width=True)

# --------------------------------------------------------------------------
# Row 4: Live sentiment tester
# --------------------------------------------------------------------------
st.markdown("---")
st.subheader("🧪 Try It: Analyze Your Own Review")
user_text = st.text_area(
    "Type a customer review to see its sentiment score",
    placeholder="e.g. The delivery was fast and the product quality is excellent!",
)
if user_text.strip():
    blob = TextBlob(user_text)
    polarity = blob.sentiment.polarity
    subjectivity = blob.sentiment.subjectivity
    label = "Positive 🙂" if polarity > 0.1 else "Negative 🙁" if polarity < -0.1 else "Neutral 😐"

    m1, m2, m3 = st.columns(3)
    m1.metric("Sentiment", label)
    m2.metric("Polarity", f"{polarity:+.2f}")
    m3.metric("Subjectivity", f"{subjectivity:.2f}")

# --------------------------------------------------------------------------
# Row 5: Raw data table
# --------------------------------------------------------------------------
st.markdown("---")
with st.expander("📋 View Filtered Raw Data"):
    st.dataframe(
        filtered[
            ["OrderID", "Date", "Region", "Category", "Product",
             "Units", "UnitPrice", "Sales", "Customer", "Review",
             "Sentiment", "Polarity"]
        ].sort_values("Date", ascending=False),
        use_container_width=True,
    )
    csv = filtered.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Download filtered data as CSV", csv, "filtered_sales_data.csv", "text/csv")

st.markdown("---")
st.caption("Built with Streamlit, Plotly, and TextBlob • Sample project")

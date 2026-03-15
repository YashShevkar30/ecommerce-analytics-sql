"""Interactive BI Dashboard for E-Commerce Analytics."""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from src.data_generator import generate_ecommerce_data, save_to_sqlite
from src.analytics import EcommerceAnalytics

st.set_page_config(page_title="E-Commerce Analytics", layout="wide", page_icon="📈")
st.title("📈 E-Commerce Analytics Dashboard")

os.makedirs("data", exist_ok=True)
if not os.path.exists("data/ecommerce.db"):
    save_to_sqlite()
analytics = EcommerceAnalytics()

# KPIs
summary = analytics.revenue_summary()
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Revenue", f"${summary['total_revenue']:,.0f}")
c2.metric("Total Profit", f"${summary['total_profit']:,.0f}")
c3.metric("Total Orders", f"{summary['total_orders']:,}")
c4.metric("Avg Order Value", f"${summary['avg_order_value']:,.0f}")

st.markdown("---")
col1, col2 = st.columns(2)

with col1:
    trends = analytics.monthly_trends()
    fig = px.line(trends, x="month", y="revenue", title="Monthly Revenue Trend", markers=True)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    segments = analytics.segment_analysis()
    fig = px.bar(segments, x="segment", y="revenue", color="segment", title="Revenue by Segment")
    st.plotly_chart(fig, use_container_width=True)

col3, col4 = st.columns(2)
with col3:
    top = analytics.top_products(10)
    fig = px.bar(top, x="revenue", y="product_name", orientation="h", title="Top 10 Products by Revenue")
    st.plotly_chart(fig, use_container_width=True)

with col4:
    cat = analytics.category_performance()
    fig = px.treemap(cat, path=["category", "sub_category"], values="revenue",
                     color="margin_pct", title="Category Revenue Treemap")
    st.plotly_chart(fig, use_container_width=True)

st.subheader("📊 RFM Customer Segmentation")
rfm = analytics.rfm_segments()
st.dataframe(rfm[["customer_name", "segment", "recency_days", "frequency", "monetary"]].head(20))

import pytest
import os, sys
from src.data_generator import generate_ecommerce_data, save_to_sqlite
from src.analytics import EcommerceAnalytics

@pytest.fixture(scope="module")
def analytics():
    os.makedirs("data", exist_ok=True)
    save_to_sqlite("data/test_ecommerce.db")
    return EcommerceAnalytics("data/test_ecommerce.db")

def test_data_generation():
    c, p, o, i = generate_ecommerce_data(100, 500)
    assert len(c) == 100
    assert len(o) == 500
    assert all(col in o.columns for col in ["order_id", "customer_id", "total_amount"])

def test_revenue_summary(analytics):
    s = analytics.revenue_summary()
    assert s["total_revenue"] > 0
    assert s["total_orders"] > 0

def test_monthly_trends(analytics):
    df = analytics.monthly_trends()
    assert len(df) > 0
    assert "revenue" in df.columns

def test_segment_analysis(analytics):
    df = analytics.segment_analysis()
    assert set(df.segment) <= {"Consumer", "Corporate", "Enterprise"}

def test_rfm(analytics):
    df = analytics.rfm_segments()
    assert "frequency" in df.columns
    assert "monetary" in df.columns

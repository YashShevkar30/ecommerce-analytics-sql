# E-Commerce Analytics with Advanced SQL

[![CI](https://github.com/YashShevkar30/ecommerce-analytics-sql/actions/workflows/ci.yml/badge.svg)](https://github.com/YashShevkar30/ecommerce-analytics-sql/actions)

End-to-end data analytics project with advanced SQL (CTEs, Window Functions, ROLLUP),
RFM segmentation, cohort retention analysis, and interactive Streamlit dashboards.

## 🎯 Business Impact
Provides actionable insights from 15K+ orders across 2K customers, enabling
**data-driven decisions** on customer retention, product strategy, and revenue optimization.

## 📊 SQL Techniques Demonstrated
- **Window Functions**: Running totals, LAG/LEAD, NTILE, moving averages
- **CTEs**: Multi-level recursive queries for RFM and cohort analysis
- **ROLLUP/CUBE**: Hierarchical aggregations for category drill-downs
- **Self-Joins**: Market basket / product affinity analysis
- **Anomaly Detection**: Statistical Z-score based spike/dip detection

## 🏗️ Architecture
```
Star Schema (PostgreSQL) → Python Analytics Engine → Streamlit BI Dashboard
  dim_customers              RFM Segmentation          KPI Cards
  dim_products               Cohort Retention           Revenue Trends
  dim_time                   Category Performance       Treemaps
  fact_orders                Market Basket              Segment Analysis
  fact_order_items
```

## 🚀 Quick Start
```bash
pip install -r requirements.txt
python src/data_generator.py    # Generate sample data
streamlit run dashboard/app.py  # Launch dashboard
```

## 📄 License
MIT License - Yash Shevkar

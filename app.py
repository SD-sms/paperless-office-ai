
import streamlit as st
import pandas as pd
import numpy as np
from datetime import date, timedelta, datetime
from src.utils import coerce_schema, add_time_features, compute_env_savings, paperless_score, format_top_table
from src.model import DemandForecaster
from src.preprocess import summarize
from src.recommender import generate_actions
import os

st.set_page_config(page_title="Paperless Office AI", page_icon="🌿", layout="wide")

st.title("🌿 AI for Paperless Office / College Planning")
st.caption("Analyze printing, forecast demand, and plan targeted paper reduction strategies. Runs offline.")

with st.sidebar:
    st.header("📥 Data")
    use_sample = st.checkbox("Use sample dataset", value=True)
    uploaded = st.file_uploader("Upload print logs CSV", type=["csv"])

    horizon = st.slider("Forecast horizon (days)", 7, 30, 14)
    target_reduction = st.slider("Target reduction (%)", 0, 60, 20)
    st.markdown("---")
    org_name = st.text_input("Organization name", "Your College / Office")
    gen_report = st.button("📝 Generate Markdown Report")

# Load data
if use_sample or (uploaded is None):
    df = pd.read_csv("data/print_logs_sample.csv")
else:
    df = pd.read_csv(uploaded)

# Standardize schema and types
try:
    df = coerce_schema(df)
except Exception as e:
    st.error(f"Schema error: {e}")
    st.stop()

# Summary
stats = summarize(df)
total_pages = stats["total_pages"]
sheets = stats["sheets"]
duplex_rate = stats["duplex_rate"]
color_rate = stats["color_rate"]
daily = stats["daily"]

colA, colB, colC, colD = st.columns(4)
colA.metric("Total pages (period)", f"{total_pages:,}")
colB.metric("Estimated sheets", f"{sheets:,}")
colC.metric("Duplex rate", f"{duplex_rate}%")
colD.metric("Color print rate", f"{color_rate}%")

st.subheader("📈 Printing Trend")
st.line_chart(daily.rename(columns={"date":"index"}).set_index("index"))

# Forecast
features = add_time_features(df)
if len(features) < 30:
    st.warning("Not enough data with lag features to train the model. Using last 14-day average as a simple baseline.")
    recent_mean = int(daily["pages"].tail(14).mean()) if len(daily)>=14 else int(daily["pages"].mean())
    forecast_vals = [recent_mean]*horizon
else:
    model = DemandForecaster()
    model.fit(features)
    forecast_vals = model.forecast(horizon=horizon)

forecast_sum = int(np.sum(forecast_vals))

st.subheader("🔮 Forecast (daily pages)")
st.bar_chart(pd.DataFrame({"day": list(range(1, len(forecast_vals)+1)), "forecast_pages": forecast_vals}).set_index("day"))

# Paperless score
score = paperless_score(total_pages, duplex_rate, color_rate)
st.subheader("📊 Paperless Score")
st.progress(min(100, score)/100.0, text=f"Score: {score}/100")

# Top departments and users
left, right = st.columns(2)
with left:
    st.markdown("### 🏢 Top Departments")
    st.dataframe(stats["by_dept"].head(10))
with right:
    st.markdown("### 👤 Top Users")
    st.dataframe(stats["by_user"].head(10))

# Recommendations
st.subheader("🧩 Recommendations")
top_depts_text = format_top_table(df, "department", n=5)
actions = generate_actions(duplex_rate, color_rate, top_depts_text)
for a in actions:
    st.write("• " + a)

# Scenario planner
st.subheader("🛠 Scenario Planner")
baseline = total_pages + forecast_sum
target_pages = int(baseline * (1 - target_reduction/100.0))
pages_reduced = baseline - target_pages
trees, water, co2 = compute_env_savings(pages_reduced)

m1, m2, m3, m4 = st.columns(4)
m1.metric("Baseline pages (current + forecast)", f"{baseline:,}")
m2.metric("Target pages", f"{target_pages:,}")
m3.metric("Pages reduced", f"{pages_reduced:,}")
m4.metric("Trees saved (est.)", f"{trees}")

st.caption(f"Also saves ~{water:,} liters of water and avoids ~{co2:,} kg CO₂.")

# Report export
if gen_report:
    from pathlib import Path
    tmpl_path = Path("reports/templates/report_template.md")
    content = tmpl_path.read_text(encoding="utf-8")
    content = content.replace("{{ORG_NAME}}", org_name)
    content = content.replace("{{DATE}}", date.today().isoformat())
    content = content.replace("{{TOTAL_PAGES}}", f"{total_pages:,}")
    content = content.replace("{{SHEETS}}", f"{sheets:,}")
    content = content.replace("{{DUPLEX_RATE}}", f"{duplex_rate}")
    content = content.replace("{{COLOR_RATE}}", f"{color_rate}")
    content = content.replace("{{SCORE}}", f"{score}")
    content = content.replace("{{H}}", str(horizon))
    content = content.replace("{{FORECAST_SUM}}", f"{forecast_sum:,}")
    content = content.replace("{{PEAK_DAYS}}", "Weekdays (Mon–Fri)")
    content = content.replace("{{TOP_DEPTS}}", top_depts_text)
    content = content.replace("{{ACTIONS}}", "\n".join([f"- {a}" for a in actions]))
    content = content.replace("{{RED_PAGES}}", f"{pages_reduced:,}")
    content = content.replace("{{TREES}}", str(trees))
    content = content.replace("{{WATER}}", f"{water:,}")
    content = content.replace("{{CO2}}", f"{co2:,}")
    out_dir = Path("reports")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"paperless_report_{date.today().isoformat()}.md"
    out_file.write_text(content, encoding="utf-8")
    st.success(f"Report generated: {out_file}")

st.markdown("---")
st.caption("Tip: Replace the sample CSV with your institution's anonymized print logs to get accurate results.")

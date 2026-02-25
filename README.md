
# AI for Paperless Office / College Planning

A full-fledged **Streamlit** application that analyzes historical printing logs, forecasts printing demand, 
and recommends targeted **paper reduction strategies** to help organizations move towards a **paperless** workflow.

## ✨ Features
- **Data Ingestion**: Upload your own print logs CSV or use the sample dataset.
- **Dashboard**: Trends, top departments/users, and waste hotspots.
- **Forecasting**: ML-based short-term printing demand forecast (daily/weekly).
- **Paperless Score**: Track current status and target.
- **Actionable Recommendations**: Personalized, high-impact tips (duplex defaults, digitization, margin/font tweaks, e-sign).
- **Scenario Planner**: Simulate % reduction and see **trees, water, CO₂** savings.
- **Report Export**: Generate a Markdown report with insights and actions.

## 🗂 Project Structure
```
paperless-office-ai/
├── app.py
├── requirements.txt
├── README.md
├── .streamlit/
│   └── config.toml
├── src/
│   ├── preprocess.py
│   ├── model.py
│   ├── recommender.py
│   └── utils.py
├── data/
│   ├── print_logs_sample.csv
│   └── users_sample.csv
└── reports/
    └── templates/
        └── report_template.md
```

## ▶️ Quickstart (VS Code)
1. **Open folder**: File → Open Folder → `paperless-office-ai`  
2. **Create venv** (recommended):
   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # macOS/Linux
   source .venv/bin/activate
   ```
3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
4. **Run the app**:
   ```bash
   streamlit run app.py
   ```
5. The app opens in your browser. Try with the **sample CSV** in `data/`.

## 📄 Input CSV Format
Minimum columns expected in print logs:
- `date` (YYYY-MM-DD)
- `user`
- `department`
- `pages` (int, pages printed)
- `duplex` (0/1)
- `color` (0/1)
- `printer` (string)
- `doc_type` (e.g., "assignment", "memo", "admin", "invoice", etc.)

> You can map/rename columns inside the app if your field names differ slightly.

## 🧠 Modeling
- Feature engineering: date parts, lags, rolling means.
- Model: **LinearRegression** (simple & reliable). Can be swapped for RandomForest or XGBoost easily.
- Forecast horizon: configurable (default 14 days).

## 🔐 Notes
- No external services required; runs fully offline.
- Compatible with Windows/macOS/Linux.

## 📜 License
MIT

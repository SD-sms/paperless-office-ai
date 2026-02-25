
import pandas as pd
import numpy as np
from datetime import datetime

EMISSION_FACTORS = {
    "pages_per_tree": 8333,    # ~ 8,333 pages per tree (approx for office paper)
    "water_l_per_page": 10,    # liters of water per page (pulp & paper lifecycle rough estimate)
    "co2_kg_per_page": 0.005   # kg CO2 per page (approx lifecycle)
}

def compute_env_savings(pages_reduced: int):
    trees = round(pages_reduced / EMISSION_FACTORS["pages_per_tree"], 3)
    water = round(pages_reduced * EMISSION_FACTORS["water_l_per_page"], 2)
    co2 = round(pages_reduced * EMISSION_FACTORS["co2_kg_per_page"], 2)
    return trees, water, co2

def paperless_score(total_pages:int, duplex_rate:float, color_rate:float):
    # A simple heuristic score out of 100
    # Less pages, higher duplex, lower color => better
    score = 0
    score += max(0, 40 - min(40, total_pages / 1000))         # 0..40
    score += min(40, duplex_rate * 0.4)                       # 0..40
    score += max(0, 20 - min(20, color_rate * 0.2))           # 0..20
    return round(score, 1)

def coerce_schema(df: pd.DataFrame):
    # Try to standardize column names
    rename_map = {}
    cols = [c.lower().strip() for c in df.columns]
    df.columns = cols
    standard = ["date","user","department","pages","duplex","color","printer","doc_type"]
    for s in standard:
        if s not in df.columns:
            # try fuzzy matches
            for c in cols:
                if s.replace("_","") in c.replace("_",""):
                    rename_map[c] = s
    df = df.rename(columns=rename_map)
    # ensure required columns
    required = ["date","user","department","pages"]
    for r in required:
        if r not in df.columns:
            raise ValueError(f"Missing required column: {r}")
    # defaults
    for col, default in {"duplex":0,"color":0,"printer":"UNKNOWN","doc_type":"UNKNOWN"}.items():
        if col not in df.columns:
            df[col] = default
    # types
    df["date"] = pd.to_datetime(df["date"]).dt.date
    df["pages"] = pd.to_numeric(df["pages"], errors="coerce").fillna(0).astype(int)
    for c in ["duplex","color"]:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0).astype(int)
    return df

def add_time_features(df: pd.DataFrame):
    d = df.copy()
    d["date"] = pd.to_datetime(d["date"])
    daily = d.groupby("date")["pages"].sum().reset_index()
    daily["dow"] = daily["date"].dt.dayofweek
    daily["week"] = daily["date"].dt.isocalendar().week.astype(int)
    daily["month"] = daily["date"].dt.month
    daily = daily.sort_values("date")
    # lags
    for lag in [1,7,14]:
        daily[f"lag_{lag}"] = daily["pages"].shift(lag)
    daily["roll7"] = daily["pages"].rolling(7).mean()
    daily = daily.dropna().reset_index(drop=True)
    return daily

def format_top_table(df: pd.DataFrame, by: str, n:int=5):
    tab = df.groupby(by)["pages"].sum().sort_values(ascending=False).head(n)
    lines = []
    for idx, val in tab.items():
        lines.append(f"- {idx}: {int(val)} pages")
    return "\n".join(lines) if lines else "No data"


import pandas as pd

def summarize(df: pd.DataFrame):
    total_pages = int(df["pages"].sum())
    sheets = int((df["pages"] * (1 - df["duplex"]*0.5)).sum())  # duplex halves sheets approximately
    duplex_rate = round(100 * df["duplex"].mean(), 2)
    color_rate = round(100 * df["color"].mean(), 2)
    by_dept = df.groupby("department")["pages"].sum().sort_values(ascending=False).reset_index()
    by_user = df.groupby("user")["pages"].sum().sort_values(ascending=False).reset_index()
    return {
        "total_pages": total_pages,
        "sheets": sheets,
        "duplex_rate": duplex_rate,
        "color_rate": color_rate,
        "by_dept": by_dept,
        "by_user": by_user,
        "daily": df.groupby("date")["pages"].sum().reset_index()
    }

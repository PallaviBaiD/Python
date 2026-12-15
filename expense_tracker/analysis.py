"""analysis.py - turns expenses into an AI-ready table using pandas."""

import pandas as pd  # pandas = table library; 'pd' is the standard nickname


def to_dataframe(expenses):
    """Convert a list of Expense objects into a clean, feature-rich DataFrame."""
    if not expenses:  # an empty list is falsy
        return pd.DataFrame()  # return an empty table
    df = pd.DataFrame([e.to_dict() for e in expenses])  # list of dicts -> table (one row each)
    df["date"] = pd.to_datetime(df["date"])  # text -> real datetime so we can do date maths
    # "Feature engineering": new columns a machine-learning model can learn from
    df["month"] = df["date"].dt.to_period("M").astype(str)  # e.g. "2026-12"
    df["weekday"] = df["date"].dt.day_name()  # e.g. "Tuesday"
    df["is_weekend"] = df["date"].dt.dayofweek >= 5  # Saturday=5, Sunday=6 -> True/False
    return df  # the finished table


def monthly_summary(df):
    return df.groupby("month")["amount"].sum()  # group rows by month, add up amounts


def category_summary(df):
    # group by category, sum, then sort largest first
    return df.groupby("category")["amount"].sum().sort_values(ascending=False)


def find_outliers(df):
    """Flag unusually large expenses (simple anomaly detection, no ML library needed)."""
    if len(df) < 3:  # too little data to judge
        return df.iloc[0:0]  # return an empty slice with the same columns
    median = df["amount"].median()  # the middle value; big purchases barely move it (unlike the mean)
    mad = (df["amount"] - median).abs().median()  # MAD = typical distance from the median
    if mad == 0:  # all amounts nearly identical -> avoid dividing by zero
        return df.iloc[0:0]
    score = 0.6745 * (df["amount"] - median) / mad  # "modified z-score": how far from normal
    return df[score > 3.5]  # 3.5 is the standard cut-off; only unusually HIGH amounts are flagged


def export_csv(df, path="expenses_ai_ready.csv"):
    df.to_csv(path, index=False)  # write table to CSV; index=False skips the row numbers
    return path  # tell the caller where it was saved

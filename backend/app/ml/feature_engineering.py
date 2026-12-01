
from pathlib import Path
import re

import numpy as np
import pandas as pd

from app.core.config import settings


def normalize_market_name(name):
    name = str(name).strip().casefold()

    suffixes = [
        " dedicated economic centre",
        " economic centre",
        " central market",
        " wholesale market",
        " market"
    ]

    for suffix in suffixes:
        if name.endswith(suffix):
            name = name[:-len(suffix)]

    return name.strip()


def make_features(p):
    prediction_date = pd.to_datetime(p["prediction_date"])

    crop = str(p["crop"]).strip()
    category = str(p["crop_category"]).strip()
    market = str(p["region"]).strip()

    dataset_path = Path(settings.dataset_path)

    if not dataset_path.exists():
        raise FileNotFoundError(
            f"Historical dataset not found: {dataset_path}"
        )

    df = pd.read_csv(
        dataset_path,
        encoding="cp1252",
        low_memory=False
    )

    required = [
        "Date", "Category", "Crop", "Market", "Unit",
        "Min_Price", "Max_Price", "Temperature_C",
        "Rainfall_mm", "Relative_Humidity_pct"
    ]

    missing = [col for col in required if col not in df.columns]

    if missing:
        raise ValueError(
            f"Dataset is missing required columns: {missing}"
        )

    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

    numeric_cols = [
        "Min_Price", "Max_Price",
        "Temperature_C", "Rainfall_mm",
        "Relative_Humidity_pct"
    ]

    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df[
        df["Unit"].astype(str).str.strip().str.casefold() == "rs/kg"
    ].copy()

    df["Average_Price"] = (
        df["Min_Price"] + df["Max_Price"]
    ) / 2

    df = df.dropna(subset=[
        "Date", "Category", "Crop", "Market",
        "Average_Price", "Temperature_C",
        "Rainfall_mm", "Relative_Humidity_pct"
    ])

    df = df[df["Average_Price"] > 0].copy()

    history = df[
        (df["Category"].astype(str).str.strip().str.casefold()
         == category.casefold())
        &
        (df["Crop"].astype(str).str.strip().str.casefold()
         == crop.casefold())
        &
        (df["Market"].apply(normalize_market_name)
         == normalize_market_name(market))
        &
        (df["Date"] < prediction_date)
    ].copy()

    if history.empty:
        raise ValueError(
            f"No historical Rs/kg data found for {crop} "
            f"at {market} before {prediction_date.date()}."
        )

    group_cols = ["Category", "Crop", "Market", "Unit"]

    history = (
        history.groupby(group_cols + ["Date"], as_index=False)
        .agg({
            "Average_Price": "mean",
            "Temperature_C": "mean",
            "Rainfall_mm": "mean",
            "Relative_Humidity_pct": "mean"
        })
        .sort_values(group_cols + ["Date"])
        .reset_index(drop=True)
    )

    if len(history) < 30:
        raise ValueError(
            f"Insufficient historical observations for {crop} "
            f"at {market}. At least 30 are required."
        )

    grouped = history.groupby(group_cols)["Average_Price"]

    previous_price = grouped.shift(1)
    lag_7 = grouped.shift(7)
    lag_30 = grouped.shift(30)

    rolling_avg_7 = grouped.transform(
        lambda s: s.shift(1).rolling(7, min_periods=7).mean()
    )

    rolling_avg_30 = grouped.transform(
        lambda s: s.shift(1).rolling(30, min_periods=20).mean()
    )

    rolling_std_7 = grouped.transform(
        lambda s: s.shift(1).rolling(7, min_periods=7).std()
    )

    rolling_std_30 = grouped.transform(
        lambda s: s.shift(1).rolling(30, min_periods=20).std()
    )

    latest = history.iloc[-1]
    month = prediction_date.month

    features = pd.DataFrame([{
        "Category": category,
        "Crop": crop,
        "Market": market,
        "Year": prediction_date.year,
        "Month": month,
        "Day": prediction_date.day,
        "DayOfWeek": prediction_date.dayofweek,
        "Quarter": prediction_date.quarter,
        "Month_Sin": np.sin(2 * np.pi * month / 12),
        "Month_Cos": np.cos(2 * np.pi * month / 12),
        "Temperature_C": p.get("temperature", latest["Temperature_C"]),
        "Rainfall_mm": p.get("rainfall", latest["Rainfall_mm"]),
        "Relative_Humidity_pct": p.get(
            "humidity", latest["Relative_Humidity_pct"]
        ),
        "Previous_Price": previous_price.iloc[-1],
        "Lag_7": lag_7.iloc[-1],
        "Lag_30": lag_30.iloc[-1],
        "Rolling_Avg_7": rolling_avg_7.iloc[-1],
        "Rolling_Avg_30": rolling_avg_30.iloc[-1],
        "Rolling_Std_7": rolling_std_7.iloc[-1],
        "Rolling_Std_30": rolling_std_30.iloc[-1],
        "Previous_Price_Change": (
            previous_price.iloc[-1] - lag_7.iloc[-1]
        )
    }])

    if features.isnull().any().any():
        raise ValueError(
            "Unable to calculate all 21 model features."
        )

    return features

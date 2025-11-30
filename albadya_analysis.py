# albadya_analysis.py
# Albadya Spices – end-to-end analysis for real-world shop improvement
# Author: Farnaz

import os
import sys
from pathlib import Path
from dataclasses import dataclass
from typing import List, Dict
import random
from collections import Counter

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# -----------------------------
# Config
# -----------------------------
OUTPUT_DIR = Path("output")
DATA_DIR = Path("data")
OUTPUT_DIR.mkdir(exist_ok=True)
DATA_DIR.mkdir(exist_ok=True)

POSSIBLE_DATA_FILES = [
    DATA_DIR / "sales.csv",
    DATA_DIR / "orders.csv",
    DATA_DIR / "albadya_spices.csv"
]

RANDOM_SEED = 42
random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)

# -----------------------------
# Sample data generator
# -----------------------------
def generate_sample_data(n_orders: int = 600) -> pd.DataFrame:
    products = [
        ("Shoarma kruiden", "Spice Blends"),
        ("Donerkruiden", "Spice Blends"),
        ("Ras el Hanout", "Spice Blends"),
        ("Sumac", "Single Spice"),
        ("Za’atar", "Spice Blends"),
        ("Paprika Mild", "Single Spice"),
        ("Cumin Seeds", "Single Spice"),
        ("Turmeric", "Single Spice"),
        ("Baharat", "Spice Blends"),
        ("Cinnamon Ground", "Single Spice"),
    ]
    cities = ["Amsterdam", "Rotterdam", "Utrecht", "Eindhoven", "Almere", "The Hague", "Groningen", "Haarlem"]
    customers = ["Ali Reza", "Sara J.", "Mohammad K.", "Layla A.", "Omid S.", "Nina D.", "Yasmin R.", "Saeed T.", "Farhad M.", "Hamed P."]
    base_prices = {p: round(random.uniform(1.5, 6.0), 2) for p, _ in products}

    rows = []
    start = pd.Timestamp("2024-05-01")
    for i in range(n_orders):
        d = start + pd.Timedelta(days=random.randint(0, 180))
        cust = random.choice(customers)
        city = random.choice(cities)
        prod, cat = random.choice(products)
        unit = base_prices[prod]
        is_campaign = random.random() < 0.25
        discount_factor = random.choice([1.0, 0.9, 0.85, 0.75]) if is_campaign else 1.0
        disc_price = round(unit * discount_factor, 2)
        qty = random.choice([1, 1, 2, 2, 3])

        rows.append({
            "Date": d,
            "OrderID": f"ORD-{10000+i}",
            "Customer": cust,
            "Email": f"{cust.split()[0].lower()}@example.com",
            "City": city,
            "Product": prod,
            "Category": cat,
            "UnitPrice": unit,
            "DiscountPrice": disc_price,
            "Quantity": qty
        })
    return pd.DataFrame(rows)

# -----------------------------
# Data loading
# -----------------------------
def load_data() -> pd.DataFrame:
    for path in POSSIBLE_DATA_FILES:
        if path.exists():
            print(f"[OK] Using real data file: {path}")
            return pd.read_csv(path)
    print("[INFO] No real CSV found in data/. Generating sample dataset...")
    df = generate_sample_data(n_orders=800)
    df.to_csv(DATA_DIR / "sales_sample_generated.csv", index=False)
    return df

# -----------------------------
# Cleaning
# -----------------------------
def clean_data(df_raw: pd.DataFrame) -> pd.DataFrame:
    df = df_raw.copy()
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df["Revenue"] = df["DiscountPrice"] * df["Quantity"]
    df["Weekday"] = df["Date"].dt.day_name()
    df["Month"] = df["Date"].dt.to_period("M").astype(str)
    return df

# -----------------------------
# Analyses
# -----------------------------
def summary_kpis(df: pd.DataFrame):
    kpis = {
        "total_orders": int(df["OrderID"].nunique()),
        "total_customers": int(df["Customer"].nunique()),
        "total_revenue": round(float(df["Revenue"].sum()), 2),
        "avg_order_revenue": round(float(df.groupby("OrderID")["Revenue"].sum().mean()), 2),
        "avg_item_price": round(float(df["DiscountPrice"].mean()), 2),
    }
    print("\n[KPIs]")
    for k, v in kpis.items():
        print(f"- {k}: {v}")
    return kpis

def discount_effect(df: pd.DataFrame):
    df["DiscountPct"] = (1 - df["DiscountPrice"] / df["UnitPrice"]).clip(lower=0)
    price_bins = pd.cut(df["DiscountPct"], bins=[0,0.05,0.10,0.20,0.30,1.0],
                        labels=["0–5%","5–10%","10–20%","20–30%","30%+"])
    elasticity = df.groupby(price_bins)["Quantity"].sum().reset_index()
    elasticity.rename(columns={"DiscountPct":"DiscountBand"}, inplace=True)

    plt.figure(figsize=(8,4))
    sns.barplot(data=elasticity, x="DiscountBand", y="Quantity", color="#b5651d")
    plt.title("Units Sold by Discount Band")
    plt.xlabel("Discount band"); plt.ylabel("Units")
    plt.savefig(OUTPUT_DIR / "fig_discount_elasticity.png", dpi=160)
    plt.close()
    print("[OK] Saved figure: output\\fig_discount_elasticity.png")

# -----------------------------
# Runner
# -----------------------------
def run():
    print("=== Albadya Spices Analysis – Starting ===")
    df_raw = load_data()
    df = clean_data(df_raw)
    print(f"[INFO] Rows after cleaning: {len(df)}")

    summary_kpis(df)
    discount_effect(df)

    print("=== Albadya Spices Analysis – Done ===")

if __name__ == "__main__":
    run()

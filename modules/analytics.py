"""
NumPy + Pandas se waste calculate karta hai.
"""
import numpy as np
import pandas as pd


def compute_waste(df):
    """
    Har building ka wasted energy calculate karta hai.
    Waste = jab room Empty ho par bijli kharch ho rahi ho.
    """
    df = df.copy()
    
    # Waste ki condition: Room khali hai aur (AC ON hai ya 2 kWh se zyada bijli lag rahi hai)
    df["is_waste"] = (
        (df["Occupancy_Status"] == "Empty") &
        ((df["AC_Status"] == "ON") | (df["Meter_kWh"] > 2))
    )
    
    # Jahan waste ho raha hai wahan kWh rakho, warna 0
    df["wasted_kwh"] = np.where(df["is_waste"], df["Meter_kWh"], 0)
    
    # Building wise summary nikalna
    summary = df.groupby("Building_ID").agg(
        total_kwh=("Meter_kWh", "sum"),
        wasted_kwh=("wasted_kwh", "sum"),
        waste_hours=("is_waste", "sum"),
        avg_kwh=("Meter_kWh", "mean"),
    ).reset_index()
    
    # Percentage aur cost calculate karna
    summary["waste_percent"] = (
        summary["wasted_kwh"] / summary["total_kwh"].replace(0, np.nan) * 100
    ).round(2).fillna(0)
    
    summary["waste_cost_pkr"] = (summary["wasted_kwh"] * 55).round(0) # 55 PKR per unit
    
    # Sabse zyada waste karne wali building ko upar laana
    summary = summary.sort_values("wasted_kwh", ascending=False).reset_index(drop=True)
    summary["rank"] = summary.index + 1
    
    return df, summary


def what_if_savings(base_waste, ac_limit_c, timer_pct, solar_kw):
    """
    What-If calculator: user settings ke hisab se savings calculate karta hai.
    """
    saving_ac = base_waste * 0.08 * max(0, (ac_limit_c - 18)) / 10
    saving_timer = base_waste * timer_pct / 100
    saving_solar = solar_kw * 4.5 * 30  # 4.5 peak sun hours × 30 days
    
    total_kwh = saving_ac + saving_timer + saving_solar
    total_pkr = total_kwh * 55
    
    return {
        "ac_saving": round(saving_ac, 2),
        "timer_saving": round(saving_timer, 2),
        "solar_saving": round(saving_solar, 2),
        "total_kwh": round(total_kwh, 2),
        "total_pkr": round(total_pkr, 0),
    }
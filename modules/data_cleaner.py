"""
Messy CSV data ko clean karta hai:
- Regex se Building_ID check/fix
- Duplicates hatata hai
- Spikes (999.9, -5) hatata hai
- Blank values fill karta hai
"""
import pandas as pd
import re

ID_PATTERN = r"^BLD-[A-Z]{2}-\d{3}$"
HOSTEL_PATTERN = r"^HOSTEL-[A-Z]-\d{2}$"


def fix_building_id(value):
    """Building ID ko sahi format mein laata hai."""
    if pd.isna(value):
        return None
    v = str(value).replace("_", "-").upper().strip()
    if re.match(ID_PATTERN, v) or re.match(HOSTEL_PATTERN, v):
        return v
    return None


def clean_meter_data(df):
    """
    Input: raw messy DataFrame
    Output: (clean_df, report_dict)
    """
    report = {
        "total": len(df),
        "fixed_id": 0,
        "rejected_id": 0,
        "removed_dup": 0,
        "removed_spike": 0,
        "filled_blank": 0,
        "clean_rows": 0,
    }
    
    df = df.copy()
    
    # 1. IDs fix karo
    original_ids = df["Building_ID"].astype(str)
    df["Building_ID"] = df["Building_ID"].apply(fix_building_id)
    fixed_mask = (df["Building_ID"].notna()) & (original_ids != df["Building_ID"].astype(str))
    report["fixed_id"] = int(fixed_mask.sum())
    report["rejected_id"] = int(df["Building_ID"].isna().sum())
    
    # 2. Invalid ID wali rows hatao
    df = df.dropna(subset=["Building_ID"])
    
    # 3. Duplicates hatao
    before = len(df)
    df = df.drop_duplicates(subset=["Timestamp", "Building_ID"])
    report["removed_dup"] = before - len(df)
    
    # 4. Numeric spikes fix karo
    df["Meter_kWh"] = pd.to_numeric(df["Meter_kWh"], errors="coerce")
    spike_mask = (df["Meter_kWh"] < 0) | (df["Meter_kWh"] > 100)
    report["removed_spike"] = int(spike_mask.sum())
    df.loc[spike_mask, "Meter_kWh"] = None
    
    # 5. Blank values fill karo (median se)
    if df["Meter_kWh"].notna().sum() > 0:
        median_val = df["Meter_kWh"].median()
        blank_count = int(df["Meter_kWh"].isna().sum())
        df["Meter_kWh"] = df["Meter_kWh"].fillna(median_val)
        report["filled_blank"] = blank_count
    
    # 6. Occupancy fix karo
    df["Occupancy_Status"] = df["Occupancy_Status"].astype(str).str.capitalize()
    df["Occupancy_Status"] = df["Occupancy_Status"].replace({"Unknown": "Empty"})
    
    # 7. AC_Status fix karo
    df["AC_Status"] = df["AC_Status"].astype(str).str.upper()
    
    report["clean_rows"] = len(df)
    return df, report
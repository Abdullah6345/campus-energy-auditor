"""
Upgraded Data Generator - Realistic Campus Energy Data
Chalane ke liye: python data/generate_data.py
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

np.random.seed(42)

# Asli jese buildings (IUB style)
buildings = [
    "BLD-EE-101", "BLD-EE-102", "BLD-CS-204", "BLD-CS-205",
    "BLD-ME-305", "BLD-CH-110",
    "HOSTEL-A-01", "HOSTEL-A-02", "HOSTEL-B-01", "HOSTEL-B-02"
]

# Room types: Lab, Classroom, Office, Hostel
room_types_map = {
    "BLD-EE-101": ["Lab", "Classroom", "Office"],
    "BLD-EE-102": ["Lab", "Office"],
    "BLD-CS-204": ["Lab", "Classroom"],
    "BLD-CS-205": ["Lab", "Office"],
    "BLD-ME-305": ["Lab", "Classroom"],
    "BLD-CH-110": ["Lab"],
    "HOSTEL-A-01": ["Hostel"],
    "HOSTEL-A-02": ["Hostel"],
    "HOSTEL-B-01": ["Hostel"],
    "HOSTEL-B-02": ["Hostel"],
}

rows = []
base_time = datetime(2024, 1, 15, 0, 0)

for i in range(400):
    t = base_time + timedelta(hours=i)
    bld = np.random.choice(buildings)
    rtype = np.random.choice(room_types_map[bld])
    
    # Hostel ke liye room number add karo
    if "HOSTEL" in bld:
        room_no = f"Room-{np.random.randint(1, 4)}"
    else:
        room_no = None
    
    kwh = round(np.random.uniform(2, 25), 2)
    occ = np.random.choice(["Occupied", "Empty", "Empty", "Occupied"], p=[0.45, 0.4, 0.1, 0.05])
    ac = np.random.choice(["ON", "OFF"])
    
    # Messy flaws inject karo (testing ke liye)
    if i % 37 == 0: kwh = None
    if i % 41 == 0: kwh = 999.9
    if i % 43 == 0: kwh = -5
    if i % 47 == 0: bld = bld.replace("-", "_")
    if i % 53 == 0: occ = "unknown"
    if i % 59 == 0: bld = "WRONG_ID_XYZ"
    
    rows.append([t, bld, rtype, room_no, kwh, occ, ac])

df = pd.DataFrame(rows, columns=["Timestamp", "Building_ID", "Room_Type", "Room_No", "Meter_kWh", "Occupancy_Status", "AC_Status"])

out_path = os.path.join(os.path.dirname(__file__), "campus_meter_logs.csv")
df.to_csv(out_path, index=False)
print(f"✅ Upgraded Dataset ready: {len(df)} rows → {out_path}")
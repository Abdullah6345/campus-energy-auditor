# 🏫 University Campus & Hostel Energy Waste Auditor

**Course:** CE-303 — Computer Programming in Python  
**Project:** Complex Engineering Problem (CEP) — Project #10  
**University:** The Islamia University of Bahawalpur  
**Department:** Electronic Engineering  

---

## 📋 Overview

An interactive Python data analytics and decision-support dashboard that helps university administrators identify energy-wasting buildings, analyze room-wise consumption, and simulate **"What-If" savings scenarios** using live weather data and cleaned meter logs.

The system fetches real-time weather from Open-Meteo API (with automatic offline caching), cleans messy CSV data using Regex and Pandas, runs fast engineering calculations with NumPy, and displays professional Matplotlib charts inside a modern Streamlit dashboard.

---

## ✨ Key Features

| Feature | Description |
|---------|-------------|
| **Live Weather API** | Fetches real-time temperature and humidity for Bahawalpur via Open-Meteo with automatic offline JSON cache fallback |
| **Data Cleaning Pipeline** | Regex-based Building ID validation, duplicate removal, spike detection (outliers), and blank value imputation using Pandas |
| **NumPy Analytics** | Building-wise waste detection, PKR cost estimation (55 PKR/unit), and percentage rankings |
| **Interactive Dashboard** | 6 Themes (Light, Dark, Ocean Blue, Sunset Orange, Forest Green, Live Animated) with animated boxes, graphs, and tables |
| **Zone-wise Details** | Animated cards for Labs, Offices, and Classrooms (dynamically switches to Room-wise data when a Hostel is selected) |
| **What-If Savings Calculator** | Sliders for AC temperature limit, auto-timer savings %, and solar carport size to estimate monthly savings in kWh and PKR |
| **Custom CSV Upload** | Users can upload their own meter CSV and download the cleaned summary |
| **Edge Case Handling** | Works offline, handles bad CSV files, and never crashes on extreme slider values |

---

##  Project Structure

```text
campus-energy-auditor/
├── app.py                      # Main Streamlit dashboard
├── requirements.txt            # Python dependencies
├── README.md                   # Project documentation
├── .streamlit/
│   └── config.toml             # Streamlit theme config
├── assets/
│   └── logo.png                # IUB Logo
├── data/
│   ├── campus_meter_logs.csv   # Messy dataset (400 rows)
│   ├── generate_data.py        # Dataset generator script
│   └── cache_weather.json      # Auto-generated offline cache
└── modules/
    ├── __init__.py
    ├── data_fetcher.py         # Open-Meteo API + offline fallback
    ├── data_cleaner.py         # Regex + Pandas cleaning
    └── analytics.py            # NumPy waste calculations + What-If logic
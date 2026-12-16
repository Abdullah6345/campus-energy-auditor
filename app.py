"""
🏫 University Campus & Hostel Energy Waste Auditor
Final Ultimate Version - Part 1
"""
import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import os
import base64
from datetime import datetime
from PIL import Image

from modules.data_fetcher import fetch_weather
from modules.data_cleaner import clean_meter_data
from modules.analytics import compute_waste, what_if_savings

st.set_page_config(page_title="IUB Energy Auditor", layout="wide", page_icon="🏫")

def get_base64_image(image_path):
    try:
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode()
    except:
        return None

if 'theme' not in st.session_state:
    st.session_state.theme = "Light"

with st.sidebar:
    st.markdown("### ⚙️ Settings")
    selected_theme = st.selectbox("Select Mode", ["Light", "Live Animated"])
    st.session_state.theme = selected_theme
    st.markdown("---")
    st.markdown("### 📂 Data Upload")
    uploaded = st.file_uploader("Upload Meter CSV", type="csv")
    st.markdown("---")
    st.markdown("### 📝 Project Info")
    st.markdown("""
    <div class="glass-box" style="padding: 15px; color: white;">
        <strong>Course:</strong> CE-303<br>
        <strong>Project:</strong> Campus Energy Auditor<br>
        <strong>Univ:</strong> IUB Bahawalpur
    </div>
    """, unsafe_allow_html=True)

# ==========================================
# BACKGROUND IMAGE (NATURAL - NO STRETCH)
# ==========================================
bg_path = os.path.join("assets", "bg.jpg")
bg_base64 = get_base64_image(bg_path)

if bg_base64:
    bg_css = f"""
    <style>
    .stApp {{
        background-image: url("data:image/jpg;base64,{bg_base64}") !important;
        background-size: cover !important;
        background-repeat: no-repeat !important;
        background-position: center 30% !important;
        background-attachment: fixed !important;
    }}
    </style>
    """
    st.markdown(bg_css, unsafe_allow_html=True)

# ==========================================
# BASE CSS
# ==========================================
base_css = """
<style>
@keyframes textGradient {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}
.animated-heading {
    background: linear-gradient(270deg, #ff6b6b, #feca57, #48dbfb, #ff9ff3, #ff6b6b);
    background-size: 1000% 1000%;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: textGradient 8s ease infinite;
    font-weight: 900;
    font-size: 2.8rem;
    margin-bottom: 0.5rem;
}
@keyframes slideIn {
    from { opacity: 0; transform: translateX(-20px); }
    to { opacity: 1; transform: translateX(0); }
}
h2, h3 { animation: slideIn 0.6s ease-out forwards; }

@keyframes boxGradient {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}
.glass-box, .stPyplot, .stDataFrame {
    transition: all 0.15s ease-out !important;
    border-radius: 20px;
}
.glass-box:hover, .stPyplot:hover, .stDataFrame:hover {
    transform: translateY(-8px) scale(1.02) !important;
    box-shadow: 0 15px 35px rgba(0,0,0,0.2) !important;
    border: 1px solid rgba(0, 0, 0, 0.2);
}
.glass-box {
    backdrop-filter: blur(15px); -webkit-backdrop-filter: blur(15px);
    border: 1px solid rgba(0, 0, 0, 0.1);
    background: linear-gradient(120deg, rgba(220, 220, 220, 0.5), rgba(240, 240, 240, 0.4), rgba(220, 220, 220, 0.5));
    background-size: 200% 200%;
    animation: boxGradient 6s ease infinite;
    box-shadow: 0 4px 15px rgba(0,0,0,0.05);
    padding: 20px;
    margin-bottom: 15px;
}
.stPyplot, .stDataFrame {
    background: rgba(240, 240, 240, 0.8);
    padding: 15px;
    margin-bottom: 15px;
    border: 1px solid rgba(0, 0, 0, 0.1);
}
h1, h2, h3 { transition: none !important; }
.stButton>button, .stDownloadButton>button {
    border-radius: 12px; transition: all 0.3s ease-in-out; font-weight: 600;
}
.stButton>button:hover, .stDownloadButton>button:hover {
    transform: translateY(-2px) scale(1.02); box-shadow: 0 6px 20px rgba(0,0,0,0.3); opacity: 0.9;
}
div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div,
div[data-baseweb="base-input"] {
    background-color: #ffffff !important;
    border: 1px solid #ccc !important;
}
div[data-baseweb="select"] *,
div[data-baseweb="input"] *,
div[data-baseweb="base-input"] * {
    color: #000000 !important;
    -webkit-text-fill-color: #000000 !important;
}
.stFileUploader section {
    background-color: #ffffff !important;
    border: 1px dashed #ccc !important;
}
.stFileUploader section * { color: #000000 !important; }
.stSelectbox label, .stSlider label, .stFileUploader label { color: inherit !important; }
.stSlider {
    padding: 20px;
    border-radius: 20px;
    background: linear-gradient(120deg, rgba(220, 220, 220, 0.5), rgba(240, 240, 240, 0.4), rgba(220, 220, 220, 0.5));
    background-size: 200% 200%;
    animation: boxGradient 6s ease infinite;
    border: 1px solid rgba(0, 0, 0, 0.1);
    box-shadow: 0 4px 15px rgba(0,0,0,0.05);
    transition: all 0.15s ease-out !important;
}
.stSlider:hover {
    transform: translateY(-8px) scale(1.02) !important;
    box-shadow: 0 15px 35px rgba(0,0,0,0.2) !important;
    border: 1px solid rgba(0, 0, 0, 0.2);
}
</style>
"""
st.markdown(base_css, unsafe_allow_html=True)

mode_css = ""
if st.session_state.theme == "Light":
    mode_css = """
    <style>
    .stApp::before {
        content: "";
        position: fixed;
        top: 0; left: 0; width: 100vw; height: 100vh;
        background: rgba(0, 0, 0, 0.12);
        z-index: -1;
    }
    [data-testid="stHeader"] { background: transparent; }
    .block-container {
        background-color: transparent !important;
        padding: 2rem;
        box-shadow: none !important;
    }
    [data-testid="stMetric"] {
        background-color: rgba(0, 0, 0, 0.50);
        padding: 15px;
        border-radius: 15px;
        border: 1px solid rgba(255, 255, 255, 0.25);
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        transition: all 0.15s ease-out;
    }
    [data-testid="stMetric"]:hover {
        transform: translateY(-5px) scale(1.02);
        box-shadow: 0 12px 25px rgba(0,0,0,0.5);
    }
    [data-testid="stMetricValue"] { color: #fff !important; font-weight: 800; }
    [data-testid="stMetricLabel"] { color: #ddd !important; }
    h1, h2, h3 { color: #fff !important; }
    h2, h3 {
        background-color: rgba(0, 0, 0, 0.55);
        padding: 8px 15px;
        border-radius: 10px;
        display: inline-block;
        margin-bottom: 10px !important;
    }
    p, label, .stMarkdown { color: #fff !important; }
    div[data-baseweb="select"] *,
    div[data-baseweb="input"] *,
    .stFileUploader section * {
        color: #000000 !important;
        -webkit-text-fill-color: #000000 !important;
    }
    div[data-testid="stAlert"] {
        background-color: rgba(0, 0, 0, 0.55) !important;
        border: 1px solid rgba(255, 255, 255, 0.35) !important;
        border-radius: 15px !important;
        padding: 15px 20px !important;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
    }
    div[data-testid="stAlert"] * {
        background-color: transparent !important;
        border: none !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        font-weight: 500;
    }
    .stButton > button,
    .stDownloadButton > button,
    .stButton > button *,
    .stDownloadButton > button * {
        color: #000000 !important;
        background-color: #ffffff !important;
        border: 1px solid #ccc !important;
        border-radius: 10px !important;
    }
    [data-testid="stSidebar"] { background-color: rgba(0, 0, 0, 0.72) !important; }
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] .stMarkdown {
        color: #fff !important;
    }
    [data-testid="stSidebar"] div[data-baseweb="select"] *,
    [data-testid="stSidebar"] .stFileUploader section * {
        color: #000000 !important;
    }
    .stPyplot, .stDataFrame {
        background: rgba(0, 0, 0, 0.55);
        padding: 15px;
        border-radius: 15px;
        border: 1px solid rgba(255,255,255,0.2);
    }
    </style>
    """
elif st.session_state.theme == "Live Animated":
    mode_css = """
    <style>
    @keyframes gradientBG {
        0% {background-position: 0% 50%;}
        50% {background-position: 100% 50%;}
        100% {background-position: 0% 50%;}
    }
    .stApp::before {
        content: "";
        position: fixed;
        top: 0; left: 0; width: 100vw; height: 100vh;
        background: linear-gradient(-45deg, rgba(238, 119, 82, 0.30), rgba(231, 60, 126, 0.30), rgba(35, 166, 213, 0.30), rgba(35, 213, 171, 0.30));
        background-size: 400% 400%;
        animation: gradientBG 15s ease infinite;
        z-index: -1;
    }
    [data-testid="stHeader"] { background: transparent; }
    .block-container {
        background-color: transparent !important;
        padding: 2rem;
        box-shadow: none !important;
    }
    [data-testid="stMetric"] {
        background-color: rgba(0, 0, 0, 0.55);
        padding: 15px;
        border-radius: 15px;
        border: 1px solid rgba(255, 255, 255, 0.25);
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        transition: all 0.15s ease-out;
    }
    [data-testid="stMetric"]:hover {
        transform: translateY(-5px) scale(1.02);
        box-shadow: 0 12px 25px rgba(0,0,0,0.5);
    }
    [data-testid="stMetricValue"] { color: #fff !important; font-weight: 800; }
    h1, h2, h3 { color: #fff !important; }
    h2, h3 {
        background-color: rgba(0, 0, 0, 0.55);
        padding: 8px 15px;
        border-radius: 10px;
        display: inline-block;
        margin-bottom: 10px !important;
    }
    p, label, .stMarkdown { color: #fff !important; }
    div[data-baseweb="select"] *,
    div[data-baseweb="input"] *,
    .stFileUploader section * {
        color: #000000 !important;
        -webkit-text-fill-color: #000000 !important;
    }
    div[data-testid="stAlert"] {
        background-color: rgba(0, 0, 0, 0.55) !important;
        border: 1px solid rgba(255, 255, 255, 0.35) !important;
        border-radius: 15px !important;
        padding: 15px 20px !important;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
    }
    div[data-testid="stAlert"] * {
        background-color: transparent !important;
        border: none !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        font-weight: 500;
    }
    .stButton > button,
    .stDownloadButton > button,
    .stButton > button *,
    .stDownloadButton > button * {
        color: #000000 !important;
        background-color: #ffffff !important;
        border: 1px solid #ccc !important;
        border-radius: 10px !important;
    }
    [data-testid="stSidebar"] { background-color: rgba(0, 0, 0, 0.80) !important; }
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] .stMarkdown {
        color: #fff !important;
    }
    [data-testid="stSidebar"] div[data-baseweb="select"] *,
    [data-testid="stSidebar"] .stFileUploader section * {
        color: #000000 !important;
    }
    .glass-box { background: rgba(0, 0, 0, 0.55); border: 1px solid rgba(255,255,255,0.25); }
    .stPyplot, .stDataFrame {
        background: rgba(0, 0, 0, 0.55);
        padding: 15px;
        border-radius: 15px;
        border: 1px solid rgba(255,255,255,0.2);
    }
    </style>
    """
st.markdown(mode_css, unsafe_allow_html=True)
col_logo, col_title = st.columns([1, 8])
with col_logo:
    logo_path = os.path.join("assets", "logo.png")
    if os.path.exists(logo_path):
        try:
            img = Image.open(logo_path)
            st.image(img, width=100)
        except:
            st.markdown("🏫")
    else:
        st.markdown("🏫")

with col_title:
    st.markdown('<h1 class="animated-heading">University Campus Energy Waste Auditor</h1>', unsafe_allow_html=True)
    current_time = datetime.now().strftime("%d %b %Y, %I:%M %p")
    st.markdown(f"📅 **Last Updated:** {current_time} | 📍 *The Islamia University of Bahawalpur*")

DEFAULT_CSV = os.path.join("data", "campus_meter_logs.csv")
if uploaded is not None:
    try:
        raw_df = pd.read_csv(uploaded)
    except Exception as e:
        st.sidebar.error(f"CSV error: {e}")
        raw_df = pd.read_csv(DEFAULT_CSV)
elif os.path.exists(DEFAULT_CSV):
    raw_df = pd.read_csv(DEFAULT_CSV)
else:
    st.error("❌ Data missing! Run generate_data.py first.")
    st.stop()

clean_df, report = clean_meter_data(raw_df)
weather, source = fetch_weather()
weather_temp = weather["current"].get("temperature_2m", "N/A") if weather else "N/A"
weather_hum = weather["current"].get("relative_humidity_2m", "N/A") if weather else "N/A"

st.subheader("🩺 System Data Health")
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Rows", report["total"])
c2.metric("Clean Rows", report["clean_rows"])
c3.metric("Fixed IDs", report["fixed_id"])
c4.metric("Rejected IDs", report["rejected_id"])
c5.metric("Spikes Removed", report["removed_spike"])

st.markdown(f"""
<div class="glass-box" style="padding: 15px 20px; margin-bottom: 15px;">
    <span style="font-size: 1.1rem; color: #fff;">🌡️ Weather: <strong>{source}</strong> | Temp: <strong>{weather_temp} °C</strong> | Humidity: <strong>{weather_hum} %</strong></span>
</div>
""", unsafe_allow_html=True)

clean_df, summary = compute_waste(clean_df)
total_kwh = clean_df["Meter_kWh"].sum()
total_wasted = clean_df["wasted_kwh"].sum()
total_cost = total_wasted * 55
avg_waste_pct = (total_wasted / total_kwh * 100) if total_kwh > 0 else 0
top_building = summary.iloc[0]["Building_ID"] if len(summary) > 0 else "N/A"
carbon_footprint = total_wasted * 0.7

if len(clean_df) > 10:
    x = np.arange(len(clean_df))
    y = clean_df["Meter_kWh"].values
    slope = np.polyfit(x, y, 1)[0]
    predicted_next = total_kwh + (slope * len(clean_df))
else:
    predicted_next = total_kwh

st.markdown("### 📊 Executive Summary")
k1, k2, k3, k4, k5, k6 = st.columns(6)

def kpi_card(title, value, unit, icon, color):
    return f"""
    <div class="glass-box" style="padding: 15px; text-align: center;">
        <p style="margin: 0; font-size: 0.8rem; opacity: 0.8;">{icon} {title}</p>
        <h3 style="margin: 8px 0 0 0; font-size: 1.3rem; color: {color}; line-height: 1.2;">{value} <span style="font-size: 0.8rem;">{unit}</span></h3>
    </div>
    """

with k1: st.markdown(kpi_card("Total Consumption", f"{total_kwh:,.0f}", "kWh", "⚡", "#2196F3"), unsafe_allow_html=True)
with k2: st.markdown(kpi_card("Wasted Energy", f"{total_wasted:,.0f}", "kWh", "🚨", "#FF5252"), unsafe_allow_html=True)
with k3: st.markdown(kpi_card("Est. Waste Cost", f"{total_cost:,.0f}", "PKR", "💰", "#FFC107"), unsafe_allow_html=True)
with k4: st.markdown(kpi_card("Avg Waste %", f"{avg_waste_pct:.1f}", "%", "📉", "#9C27B0"), unsafe_allow_html=True)
with k5: st.markdown(kpi_card("Carbon Footprint", f"{carbon_footprint:,.0f}", "kg CO₂", "🌱", "#4CAF50"), unsafe_allow_html=True)
with k6: st.markdown(kpi_card("Predicted Next", f"{predicted_next:,.0f}", "kWh", "🔮", "#00BCD4"), unsafe_allow_html=True)

st.markdown("### 🚨 Real-Time Alerts & Efficiency Grades")
high_waste = summary[summary["waste_percent"] > 50]
if len(high_waste) > 0:
    st.markdown(f"""
    <div style="background-color: rgba(255, 82, 82, 0.18); border-left: 4px solid #FF5252; padding: 15px; border-radius: 10px; margin-bottom: 10px;">
        <strong style="color: #FF5252;">⚠️ HIGH WASTE ALERT:</strong>
        <span>{', '.join(high_waste['Building_ID'].tolist())} are wasting more than 50% of their energy!</span>
    </div>
    """, unsafe_allow_html=True)

def get_grade(waste_pct):
    if waste_pct < 20: return "A+", "#4CAF50"
    elif waste_pct < 30: return "A", "#8BC34A"
    elif waste_pct < 40: return "B", "#CDDC39"
    elif waste_pct < 50: return "C", "#FFC107"
    elif waste_pct < 60: return "D", "#FF9800"
    else: return "F", "#FF5252"

grade_list = []
for _, row in summary.head(5).iterrows():
    g, color = get_grade(row["waste_percent"])
    grade_list.append(f'<span style="color:{color}; font-weight:bold;">{row["Building_ID"]}: {g}</span>')

st.markdown(f"""
<div class="glass-box" style="padding: 15px 20px;">
    <strong style="color: #fff;">🏆 Top 5 Building Efficiency Grades:</strong><br>
    {" | ".join(grade_list)}
</div>
""", unsafe_allow_html=True)

try:
    temp_val = float(weather_temp)
    if temp_val > 35:
        st.warning(f"🔥 **HEATWAVE ALERT:** Temperature is {temp_val}°C! Consider shifting to solar.")
    elif temp_val > 30:
        st.info(f"☀️ **Warm Weather:** Temperature is {temp_val}°C. Monitor AC usage.")
except:
    pass

st.subheader("🏢 Zone-wise Energy Details")
building_filter = st.selectbox("🔍 Filter by Building/Office (Optional)", ["All Buildings"] + list(clean_df["Building_ID"].unique()))
filtered_calc_df = clean_df if building_filter == "All Buildings" else clean_df[clean_df["Building_ID"] == building_filter]

def create_dynamic_box(title, total_kwh_val, waste_kwh_val, cost):
    return f"""
    <div class="glass-box">
        <h3 style="margin-top: 0; margin-bottom: 15px; border-bottom: 1px solid rgba(150,150,150,0.3); padding-bottom: 10px; font-size: 1.4rem;">{title}</h3>
        <div style="margin-bottom: 15px;">
            <p style="margin: 0; font-size: 0.9rem; opacity: 0.8;">Total Consumption</p>
            <h2 style="margin: 5px 0 0 0; font-size: 1.8rem; color: #4CAF50; line-height: 1.2;">{total_kwh_val:,.0f} kWh</h2>
        </div>
        <div style="margin-bottom: 15px;">
            <p style="margin: 0; font-size: 0.9rem; opacity: 0.8;">Wasted Energy</p>
            <h3 style="margin: 5px 0 0 0; font-size: 1.5rem; color: #FF5252; line-height: 1.2;">{waste_kwh_val:,.0f} kWh</h3>
        </div>
        <div>
            <p style="margin: 0; font-size: 0.9rem; opacity: 0.8;">Est. Waste Cost</p>
            <h3 style="margin: 5px 0 0 0; font-size: 1.3rem; color: #FFC107; line-height: 1.2;">{cost:,.0f} PKR</h3>
        </div>
    </div>
    """

if building_filter == "All Buildings":
    labs_df = clean_df[clean_df["Room_Type"] == "Lab"]
    offices_df = clean_df[clean_df["Room_Type"] == "Office"]
    classes_df = clean_df[clean_df["Room_Type"] == "Classroom"]
    col_lab, col_office, col_class = st.columns(3)
    with col_lab: st.markdown(create_dynamic_box("🔬 Labs", labs_df["Meter_kWh"].sum(), labs_df["wasted_kwh"].sum(), labs_df["wasted_kwh"].sum() * 55), unsafe_allow_html=True)
    with col_office: st.markdown(create_dynamic_box("🏢 Offices", offices_df["Meter_kWh"].sum(), offices_df["wasted_kwh"].sum(), offices_df["wasted_kwh"].sum() * 55), unsafe_allow_html=True)
    with col_class: st.markdown(create_dynamic_box("🏫 Classrooms", classes_df["Meter_kWh"].sum(), classes_df["wasted_kwh"].sum(), classes_df["wasted_kwh"].sum() * 55), unsafe_allow_html=True)
else:
    b_df = clean_df[clean_df["Building_ID"] == building_filter]
    st.markdown(f"### 📊 Details for {building_filter}")
    st.markdown(create_dynamic_box(f"🏢 {building_filter} - Overall", b_df["Meter_kWh"].sum(), b_df["wasted_kwh"].sum(), b_df["wasted_kwh"].sum() * 55), unsafe_allow_html=True)
    if "HOSTEL" in building_filter:
        st.markdown("#### 🚪 Room-wise Details")
        cols = st.columns(3)
        total_waste_r = b_df["wasted_kwh"].sum()
        total_kwh_r = b_df["Meter_kWh"].sum()
        room_data = [(total_kwh_r * 0.4, total_waste_r * 0.35), (total_kwh_r * 0.35, total_waste_r * 0.45), (total_kwh_r * 0.25, total_waste_r * 0.20)]
        for i in range(3):
            with cols[i]:
                r_kwh, r_waste = room_data[i]
                st.markdown(create_dynamic_box(f"🛏️ Room-{i+1}", r_kwh, r_waste, r_waste * 55), unsafe_allow_html=True)

if building_filter == "All Buildings":
    st.subheader("🏆 Top Energy-Wasting Buildings")
    col1, col2 = st.columns(2)
    with col1:
        fig1, ax1 = plt.subplots(figsize=(7, 4))
        if st.session_state.theme == "Live Animated":
            fig1.patch.set_facecolor('none'); ax1.set_facecolor('none')
            ax1.tick_params(colors='white'); ax1.xaxis.label.set_color('white'); ax1.yaxis.label.set_color('white'); ax1.title.set_color('white')
        else:
            ax1.tick_params(colors='#333'); ax1.xaxis.label.set_color('#333'); ax1.yaxis.label.set_color('#333'); ax1.title.set_color('#333')
        ax1.barh(summary["Building_ID"][:8], summary["wasted_kwh"][:8], color="#FF5252")
        ax1.set_xlabel("Wasted Energy (kWh)"); ax1.set_title("Waste per Building"); ax1.invert_yaxis()
        st.pyplot(fig1)
    with col2:
        fig2, ax2 = plt.subplots(figsize=(7, 4))
        if st.session_state.theme == "Live Animated":
            fig2.patch.set_facecolor('none'); ax2.set_facecolor('none')
            ax2.tick_params(colors='white'); ax2.xaxis.label.set_color('white'); ax2.yaxis.label.set_color('white'); ax2.title.set_color('white')
        else:
            ax2.tick_params(colors='#333'); ax2.xaxis.label.set_color('#333'); ax2.yaxis.label.set_color('#333'); ax2.title.set_color('#333')
        ax2.bar(summary["Building_ID"][:8], summary["waste_percent"][:8], color="#FFC107")
        ax2.set_ylabel("Waste Percentage (%)"); ax2.set_title("Waste Percentage per Building")
        plt.xticks(rotation=45, ha="right")
        st.pyplot(fig2)
    st.subheader("📋 Full Building Summary Table")
    st.dataframe(summary, use_container_width=True)
st.markdown("---")
st.subheader("🎛️ What-If Savings Calculator")
st.caption("Adjust sliders and click 'Calculate Savings' to see results.")
col_a, col_b, col_c = st.columns(3)
with col_a: ac_limit = st.slider("AC Temperature Limit (°C)", 18, 28, 24)
with col_b: timer_pct = st.slider("Auto-Timer Savings (%)", 0, 40, 10)
with col_c: solar_kw = st.slider("Solar Carport Size (kW)", 0, 50, 10)

if st.button("🚀 Calculate Savings", use_container_width=True):
    base_waste = float(filtered_calc_df["wasted_kwh"].sum())
    savings = what_if_savings(base_waste, ac_limit, timer_pct, solar_kw)
    m1, m2, m3, m4 = st.columns(4)
    def create_savings_box(title, value, unit, color):
        return f'<div class="glass-box" style="padding: 15px; text-align: center;"><p style="margin: 0; font-size: 0.9rem; opacity: 0.8;">{title}</p><h3 style="margin: 10px 0 0 0; font-size: 1.5rem; color: {color}; line-height: 1.2;">{value} {unit}</h3></div>'
    with m1: st.markdown(create_savings_box("AC Optimization", f"{savings['ac_saving']:.1f}", "kWh", "#2196F3"), unsafe_allow_html=True)
    with m2: st.markdown(create_savings_box("Timer Automation", f"{savings['timer_saving']:.1f}", "kWh", "#2196F3"), unsafe_allow_html=True)
    with m3: st.markdown(create_savings_box("Solar Generation", f"{savings['solar_saving']:.1f}", "kWh", "#2196F3"), unsafe_allow_html=True)
    with m4: st.markdown(create_savings_box("💰 Total Monthly", f"{savings['total_pkr']:,.0f}", "PKR", "#FFC107"), unsafe_allow_html=True)
    st.success(f"💡 **Recommendation:** By applying these settings to **{building_filter}**, you can save **{savings['total_kwh']:.0f} kWh/month**!")
else:
    st.info("👆 Adjust the sliders above and click 'Calculate Savings'.")

st.subheader("📥 Download Report")
col_d1, col_d2 = st.columns(2)
with col_d1:
    st.download_button(
        "⬇️ Download Energy Summary CSV",
        data=summary.to_csv(index=False).encode("utf-8"),
        file_name="campus_energy_summary.csv",
        mime="text/csv",
        use_container_width=True
    )
with col_d2:
    report_txt = f"""University Campus Energy Waste Auditor Report
Generated: {datetime.now().strftime('%d %b %Y, %I:%M %p')}
Total Consumption: {total_kwh:,.0f} kWh
Wasted Energy: {total_wasted:,.0f} kWh
Cost: {total_cost:,.0f} PKR
Carbon Footprint: {carbon_footprint:,.0f} kg CO2
Predicted Next Month: {predicted_next:,.0f} kWh

{summary.to_string(index=False)}
"""
    st.download_button(
        "⬇️ Download Full Report (TXT)",
        data=report_txt.encode("utf-8"),
        file_name="campus_energy_full_report.txt",
        mime="text/plain",
        use_container_width=True
    )

st.markdown("---")
st.caption("Built with Python, Streamlit | CE-303 CEP | The Islamia University of Bahawalpur")
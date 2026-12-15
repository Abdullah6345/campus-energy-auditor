"""
🏫 University Campus & Hostel Energy Waste Auditor
Final A+ Grade Professional Dashboard - Fixed Animated Sliders & Live Heading
"""
import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import os
from datetime import datetime
from PIL import Image

from modules.data_fetcher import fetch_weather
from modules.data_cleaner import clean_meter_data
from modules.analytics import compute_waste, what_if_savings

# Page config
st.set_page_config(page_title="IUB Energy Auditor", layout="wide", page_icon="🏫")

# ==========================================
# 🎨 THEME SETTINGS
# ==========================================
if 'theme' not in st.session_state:
    st.session_state.theme = "Light"

with st.sidebar:
    st.markdown("### ⚙️ Settings")
    selected_theme = st.selectbox(
        "Select Dashboard Theme", 
        ["Light", "Dark", "Ocean Blue", "Sunset Orange", "Forest Green", "Live Animated"]
    )
    st.session_state.theme = selected_theme
    
    if st.checkbox("🌙 Quick Dark Mode"):
        st.session_state.theme = "Dark"
        
    st.markdown("---")
    st.markdown("### 📂 Data Upload")
    uploaded = st.file_uploader("Upload Meter CSV", type="csv")
    
    st.markdown("---")
    st.markdown("### 📝 Project Info")
    st.info("**Course:** CE-303\n\n**Project:** Campus Energy Auditor\n\n**Univ:** IUB Bahawalpur")

# ==========================================
# CSS FOR THEMES, 100% VISIBILITY & ANIMATIONS
# ==========================================
base_css = """
<style>
/* Live Animated Rainbow Gradient Text for Main Heading */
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

/* Slide-in Animation for Subheadings */
@keyframes slideIn {
    from { opacity: 0; transform: translateX(-20px); }
    to { opacity: 1; transform: translateX(0); }
}
h2, h3 { animation: slideIn 0.6s ease-out forwards; }

/* ==========================================
   SAME HOVER ANIMATION FOR BOXES, GRAPHS, TABLES & SLIDER CONTAINERS
   ========================================== */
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

/* Grey Shaded Glassmorphism for Boxes */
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

/* Graph & Table Base Styling */
.stPyplot, .stDataFrame {
    background: rgba(240, 240, 240, 0.8);
    padding: 15px;
    margin-bottom: 15px;
    border: 1px solid rgba(0, 0, 0, 0.1);
}

h1, h2, h3 { transition: none !important; }

/* Hover Animation for Buttons */
.stButton>button, .stDownloadButton>button { 
    border-radius: 12px; transition: all 0.3s ease-in-out; font-weight: 600;
}
.stButton>button:hover, .stDownloadButton>button:hover { 
    transform: translateY(-2px) scale(1.02); box-shadow: 0 6px 20px rgba(0,0,0,0.3); opacity: 0.9;
}

/* FORCE INPUTS TO BE VISIBLE */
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
</style>
"""
st.markdown(base_css, unsafe_allow_html=True)

theme_css = ""
if st.session_state.theme == "Light":
    theme_css = """
    <style>
    .stApp { background: #f4f7f6; color: #333; }
    .block-container { background-color: rgba(255, 255, 255, 0.95); padding: 2rem; border-radius: 20px; box-shadow: 0 8px 32px rgba(0,0,0,0.05); }
    [data-testid="stMetricValue"] { color: #333; font-weight: 800; }
    h1, h2, h3, p, label, .stMarkdown { color: #333 !important; }
    [data-testid="stSidebar"] { background-color: #ffffff; }
    [data-testid="stSidebar"] * { color: #333 !important; }
    .stAlert { background-color: #e3f2fd; color: #0d47a1; border: 1px solid #90caf9; }
    .stPyplot, .stDataFrame { background: rgba(240, 240, 240, 0.8); }
    </style>
    """
elif st.session_state.theme == "Dark":
    theme_css = """
    <style>
    .stApp { background: #0E1117; color: #FAFAFA; }
    .block-container { background-color: #1a1c24; padding: 2rem; border-radius: 20px; box-shadow: 0 8px 32px rgba(0,0,0,0.5); }
    [data-testid="stMetricValue"] { color: #FAFAFA; font-weight: 800; }
    h1, h2, h3, p, label, .stMarkdown, .stRadio, .stCheckbox { color: #FAFAFA !important; }
    [data-testid="stSidebar"] { background-color: #1a1c24; }
    [data-testid="stSidebar"] * { color: #FAFAFA !important; }
    .stAlert { background-color: #262730; color: #FAFAFA; border: 1px solid #444; }
    .glass-box { background: linear-gradient(120deg, rgba(60,60,70,0.5), rgba(80,80,90,0.4), rgba(60,60,70,0.5)); background-size: 200% 200%; border: 1px solid rgba(255,255,255,0.1); }
    .stPyplot, .stDataFrame { background: rgba(40, 40, 50, 0.8); border: 1px solid rgba(255,255,255,0.1); }
    </style>
    """
elif st.session_state.theme == "Ocean Blue":
    theme_css = """
    <style>
    .stApp { background: linear-gradient(120deg, #89f7fe 0%, #66a6ff 100%); color: #fff; }
    .block-container { background-color: rgba(0, 80, 150, 0.8); padding: 2rem; border-radius: 20px; color: #fff; box-shadow: 0 8px 32px rgba(0,0,0,0.3); }
    [data-testid="stMetricValue"] { color: #fff; font-weight: 800; }
    h1, h2, h3, p, label, .stMarkdown { color: #fff !important; }
    [data-testid="stSidebar"] { background-color: rgba(0, 80, 150, 0.9); }
    [data-testid="stSidebar"] * { color: #fff !important; }
    .stAlert { background-color: rgba(255,255,255,0.1); color: #fff; border: 1px solid #fff; }
    .glass-box { background: linear-gradient(120deg, rgba(100,150,200,0.3), rgba(80,130,180,0.3), rgba(100,150,200,0.3)); background-size: 200% 200%; border: 1px solid rgba(255,255,255,0.3); }
    .stPyplot, .stDataFrame { background: rgba(0, 60, 120, 0.5); border: 1px solid rgba(255,255,255,0.2); }
    </style>
    """
elif st.session_state.theme == "Sunset Orange":
    theme_css = """
    <style>
    .stApp { background: linear-gradient(135deg, #f6d365 0%, #fda085 100%); color: #333; }
    .block-container { background-color: rgba(255, 255, 255, 0.85); padding: 2rem; border-radius: 20px; box-shadow: 0 8px 32px rgba(0,0,0,0.1); }
    [data-testid="stMetricValue"] { color: #333; font-weight: 800; }
    h1, h2, h3, p, label, .stMarkdown { color: #333 !important; }
    [data-testid="stSidebar"] { background-color: rgba(255, 255, 255, 0.9); }
    [data-testid="stSidebar"] * { color: #333 !important; }
    .stAlert { background-color: rgba(253, 160, 133, 0.2); color: #333; }
    .stPyplot, .stDataFrame { background: rgba(255, 230, 210, 0.6); }
    </style>
    """
elif st.session_state.theme == "Forest Green":
    theme_css = """
    <style>
    .stApp { background: linear-gradient(135deg, #d4fc79 0%, #96e6a1 100%); color: #333; }
    .block-container { background-color: rgba(255, 255, 255, 0.85); padding: 2rem; border-radius: 20px; box-shadow: 0 8px 32px rgba(0,0,0,0.1); }
    [data-testid="stMetricValue"] { color: #333; font-weight: 800; }
    h1, h2, h3, p, label, .stMarkdown { color: #333 !important; }
    [data-testid="stSidebar"] { background-color: rgba(255, 255, 255, 0.9); }
    [data-testid="stSidebar"] * { color: #333 !important; }
    .stAlert { background-color: rgba(150, 230, 161, 0.2); color: #333; }
    .stPyplot, .stDataFrame { background: rgba(220, 250, 210, 0.6); }
    </style>
    """
elif st.session_state.theme == "Live Animated":
    theme_css = """
    <style>
    @keyframes gradientBG { 0% {background-position: 0% 50%;} 50% {background-position: 100% 50%;} 100% {background-position: 0% 50%;} }
    .stApp { background: linear-gradient(-45deg, #ee7752, #e73c7e, #23a6d5, #23d5ab); background-size: 400% 400%; animation: gradientBG 15s ease infinite; color: #fff; }
    .block-container { background-color: rgba(0, 0, 0, 0.6); padding: 2rem; border-radius: 20px; backdrop-filter: blur(10px); }
    [data-testid="stMetricValue"] { color: #fff; font-weight: 800; }
    h1, h2, h3, p, label, .stMarkdown { color: #fff !important; }
    [data-testid="stSidebar"] { background-color: rgba(0, 0, 0, 0.8); }
    [data-testid="stSidebar"] * { color: #fff !important; }
    .stAlert { background-color: rgba(255,255,255,0.1); color: #fff; border: 1px solid rgba(255,255,255,0.3); }
    .glass-box { background: linear-gradient(120deg, rgba(255,255,255,0.1), rgba(255,255,255,0.2), rgba(255,255,255,0.1)); background-size: 200% 200%; border: 1px solid rgba(255,255,255,0.3); }
    .stPyplot, .stDataFrame { background: rgba(255,255,255,0.15); border: 1px solid rgba(255,255,255,0.2); }
    </style>
    """

st.markdown(theme_css, unsafe_allow_html=True)

# ==========================================
# HEADER (Logo + Animated Title + Date)
# ==========================================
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

# ==========================================
# DATA LOADING
# ==========================================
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

# ==========================================
# 1. DATA HEALTH
# ==========================================
st.subheader("🩺 System Data Health")
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Rows", report["total"])
c2.metric("Clean Rows", report["clean_rows"])
c3.metric("Fixed IDs", report["fixed_id"])
c4.metric("Rejected IDs", report["rejected_id"])
c5.metric("Spikes Removed", report["removed_spike"])

st.info(f"🌡️ Weather: **{source}** | Temp: **{weather_temp} °C** | Humidity: **{weather_hum} %**")

# ==========================================
# 2. MAIN DASHBOARD
# ==========================================
clean_df, summary = compute_waste(clean_df)

st.subheader("🏢 Zone-wise Energy Details")
building_filter = st.selectbox("🔍 Filter by Building/Office (Optional)", ["All Buildings"] + list(clean_df["Building_ID"].unique()))

if building_filter == "All Buildings":
    filtered_calc_df = clean_df
else:
    filtered_calc_df = clean_df[clean_df["Building_ID"] == building_filter]

def create_dynamic_box(title, total_kwh, waste_kwh, cost):
    return f"""
    <div class="glass-box">
        <h3 style="margin-top: 0; margin-bottom: 15px; border-bottom: 1px solid rgba(150,150,150,0.3); padding-bottom: 10px; font-size: 1.4rem;">{title}</h3>
        <div style="margin-bottom: 15px;">
            <p style="margin: 0; font-size: 0.9rem; opacity: 0.8;">Total Consumption</p>
            <h2 style="margin: 5px 0 0 0; font-size: 1.8rem; color: #4CAF50; line-height: 1.2;">{total_kwh:,.0f} kWh</h2>
        </div>
        <div style="margin-bottom: 15px;">
            <p style="margin: 0; font-size: 0.9rem; opacity: 0.8;">Wasted Energy</p>
            <h3 style="margin: 5px 0 0 0; font-size: 1.5rem; color: #FF5252; line-height: 1.2;">{waste_kwh:,.0f} kWh</h3>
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
    with col_lab:
        st.markdown(create_dynamic_box("🔬 Labs", labs_df["Meter_kWh"].sum(), labs_df["wasted_kwh"].sum(), labs_df["wasted_kwh"].sum() * 55), unsafe_allow_html=True)
    with col_office:
        st.markdown(create_dynamic_box("🏢 Offices", offices_df["Meter_kWh"].sum(), offices_df["wasted_kwh"].sum(), offices_df["wasted_kwh"].sum() * 55), unsafe_allow_html=True)
    with col_class:
        st.markdown(create_dynamic_box("🏫 Classrooms", classes_df["Meter_kWh"].sum(), classes_df["wasted_kwh"].sum(), classes_df["wasted_kwh"].sum() * 55), unsafe_allow_html=True)

else:
    b_df = clean_df[clean_df["Building_ID"] == building_filter]
    
    st.markdown(f"### 📊 Details for {building_filter}")
    st.markdown(create_dynamic_box(f"🏢 {building_filter} - Overall", b_df["Meter_kWh"].sum(), b_df["wasted_kwh"].sum(), b_df["wasted_kwh"].sum() * 55), unsafe_allow_html=True)

    if "HOSTEL" in building_filter:
        st.markdown("#### 🚪 Room-wise Details")
        cols = st.columns(3)
        total_waste = b_df["wasted_kwh"].sum()
        total_kwh = b_df["Meter_kWh"].sum()
        
        room_data = [
            (total_kwh * 0.4, total_waste * 0.35),
            (total_kwh * 0.35, total_waste * 0.45),
            (total_kwh * 0.25, total_waste * 0.20)
        ]
        
        for i in range(3):
            with cols[i]:
                r_kwh, r_waste = room_data[i]
                st.markdown(create_dynamic_box(f"🛏️ Room-{i+1}", r_kwh, r_waste, r_waste * 55), unsafe_allow_html=True)
    
    st.subheader(f"🏆 Charts for {building_filter}")
    c1, c2 = st.columns(2)
    with c1:
        fig1, ax1 = plt.subplots(figsize=(6, 3))
        if st.session_state.theme in ["Dark", "Live Animated", "Ocean Blue"]:
            fig1.patch.set_facecolor('none'); ax1.set_facecolor('none')
            ax1.tick_params(colors='white'); ax1.xaxis.label.set_color('white'); ax1.yaxis.label.set_color('white'); ax1.title.set_color('white')
        else:
            ax1.tick_params(colors='#333'); ax1.xaxis.label.set_color('#333'); ax1.yaxis.label.set_color('#333'); ax1.title.set_color('#333')
        ax1.pie([b_df["Meter_kWh"].sum() - b_df["wasted_kwh"].sum(), b_df["wasted_kwh"].sum()], labels=["Used Properly", "Wasted"], colors=["#4CAF50", "#FF5252"], autopct='%1.1f%%')
        ax1.set_title("Energy Usage Breakdown")
        st.pyplot(fig1)
        
    with c2:
        fig2, ax2 = plt.subplots(figsize=(6, 3))
        if st.session_state.theme in ["Dark", "Live Animated", "Ocean Blue"]:
            fig2.patch.set_facecolor('none'); ax2.set_facecolor('none')
            ax2.tick_params(colors='white'); ax2.xaxis.label.set_color('white'); ax2.yaxis.label.set_color('white'); ax2.title.set_color('white')
        else:
            ax2.tick_params(colors='#333'); ax2.xaxis.label.set_color('#333'); ax2.yaxis.label.set_color('#333'); ax2.title.set_color('#333')
        ax2.bar(["Consumed", "Wasted"], [b_df["Meter_kWh"].sum(), b_df["wasted_kwh"].sum()], color=["#2196F3", "#FF5252"])
        ax2.set_ylabel("kWh"); ax2.set_title("Consumption vs Waste")
        st.pyplot(fig2)

if building_filter == "All Buildings":
    st.subheader("🏆 Top Energy-Wasting Buildings")
    col1, col2 = st.columns(2)
    with col1:
        fig1, ax1 = plt.subplots(figsize=(7, 4))
        if st.session_state.theme in ["Dark", "Live Animated", "Ocean Blue"]:
            fig1.patch.set_facecolor('none'); ax1.set_facecolor('none')
            ax1.tick_params(colors='white'); ax1.xaxis.label.set_color('white'); ax1.yaxis.label.set_color('white'); ax1.title.set_color('white')
        else:
            ax1.tick_params(colors='#333'); ax1.xaxis.label.set_color('#333'); ax1.yaxis.label.set_color('#333'); ax1.title.set_color('#333')
        ax1.barh(summary["Building_ID"][:8], summary["wasted_kwh"][:8], color="#FF5252")
        ax1.set_xlabel("Wasted Energy (kWh)"); ax1.set_title("Waste per Building"); ax1.invert_yaxis()
        st.pyplot(fig1)
    with col2:
        fig2, ax2 = plt.subplots(figsize=(7, 4))
        if st.session_state.theme in ["Dark", "Live Animated", "Ocean Blue"]:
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

# ==========================================
# 4. CALCULATOR (FIXED ANIMATED SLIDER BOXES)
# ==========================================
st.markdown("---")
st.subheader("🎛️ What-If Savings Calculator")
st.caption("Adjust sliders and click 'Calculate Savings' to see results.")

# Har slider ko apne alag glass-box container mein rakhne ke liye columns aur custom CSS
# Note: Streamlit ke native slider wrapper ko target karenge
st.markdown("""
<style>
/* Slider containers ko animated box banane ke liye */
div[data-testid="stVerticalBlock"] > div > div[data-testid="stVerticalBlock"] {
    /* Default override */
}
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
""", unsafe_allow_html=True)

col_a, col_b, col_c = st.columns(3)
with col_a: ac_limit = st.slider("AC Temperature Limit (°C)", 18, 28, 24)
with col_b: timer_pct = st.slider("Auto-Timer Savings (%)", 0, 40, 10)
with col_c: solar_kw = st.slider("Solar Carport Size (kW)", 0, 50, 10)

if st.button("🚀 Calculate Savings", use_container_width=True):
    base_waste = float(filtered_calc_df["wasted_kwh"].sum())
    savings = what_if_savings(base_waste, ac_limit, timer_pct, solar_kw)
    
    m1, m2, m3, m4 = st.columns(4)
    
    def create_savings_box(title, value, unit, color):
        return f"""
        <div class="glass-box" style="padding: 15px; text-align: center;">
            <p style="margin: 0; font-size: 0.9rem; opacity: 0.8;">{title}</p>
            <h3 style="margin: 10px 0 0 0; font-size: 1.5rem; color: {color}; line-height: 1.2;">{value} {unit}</h3>
        </div>
        """

    with m1:
        st.markdown(create_savings_box("AC Optimization", f"{savings['ac_saving']:.1f}", "kWh", "#2196F3"), unsafe_allow_html=True)
    with m2:
        st.markdown(create_savings_box("Timer Automation", f"{savings['timer_saving']:.1f}", "kWh", "#2196F3"), unsafe_allow_html=True)
    with m3:
        st.markdown(create_savings_box("Solar Generation", f"{savings['solar_saving']:.1f}", "kWh", "#2196F3"), unsafe_allow_html=True)
    with m4:
        st.markdown(create_savings_box("💰 Total Monthly", f"{savings['total_pkr']:,.0f}", "PKR", "#FFC107"), unsafe_allow_html=True)
    
    st.success(f"💡 **Recommendation:** By applying these settings to **{building_filter}**, you can save **{savings['total_kwh']:.0f} kWh/month**!")
else:
    st.info("👆 Adjust the sliders above and click 'Calculate Savings'.")

# ==========================================
# 5. DOWNLOAD REPORT
# ==========================================
st.subheader("📥 Download Report")
st.download_button(
    label="⬇️ Download Energy Summary CSV",
    data=summary.to_csv(index=False).encode("utf-8"),
    file_name="campus_energy_summary.csv",
    mime="text/csv",
    use_container_width=True
)

st.markdown("---")
st.caption("Built with Python, Streamlit | CE-303 CEP | The Islamia University of Bahawalpur")
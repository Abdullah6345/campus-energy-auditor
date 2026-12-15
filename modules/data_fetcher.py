"""
Open-Meteo API se live weather data fetch karta hai.
Internet na ho to cache file se data deta hai (offline mode).
"""
import requests
import json
import os
from datetime import datetime

# Cache file ka rasta
CACHE_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "cache_weather.json")


def fetch_weather(lat=29.395, lon=71.683):
    """
    Bahawalpur ka live weather laata hai.
    Return: (data_dict, source_string)
    """
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        f"&current=temperature_2m,relative_humidity_2m"
        f"&daily=temperature_2m_max,temperature_2m_min"
        f"&timezone=Asia/Karachi"
    )
    try:
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        data = r.json()
        
        # Data ko local cache mein save karo
        with open(CACHE_FILE, "w") as f:
            json.dump({"data": data, "saved_at": str(datetime.now())}, f)
            
        return data, "LIVE API"
    except Exception as e:
        # Agar internet nahi hai, to cache se data uthao
        if os.path.exists(CACHE_FILE):
            with open(CACHE_FILE) as f:
                cached = json.load(f)
            return cached["data"], "OFFLINE CACHE"
        return None, "NO DATA"


# Test karne ke liye (jab is file ko directly chalayein)
if __name__ == "__main__":
    data, source = fetch_weather()
    print(f"Source: {source}")
    if data:
        print(f"Temp: {data['current']['temperature_2m']} °C")
        print(f"Humidity: {data['current']['relative_humidity_2m']} %")
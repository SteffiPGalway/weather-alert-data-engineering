import requests
from datetime import datetime

API_KEY = "REMOVED_API_KEY"
CITY = "Zurich"
URL = f"https://api.openweathermap.org/data/2.5/weather?q={CITY}&appid={API_KEY}&units=metric"

def fetch_weather(city_config):
    lat = city_config["lat"]
    lon = city_config["lon"]

    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
    r = requests.get(url)
    data = r.json()

    weather = {
        "city": city_config["city"],
        "country": city_config["country"],
        "continent": city_config["continent"],
        "timestamp": data["current_weather"]["time"],
        "temperature": data["current_weather"]["temperature"],
        "wind_speed": data["current_weather"]["windspeed"],
        "precipitation": data.get("hourly", {}).get("precipitation", [0])[0],
        "humidity": 50,  # optional API source
        "pressure": 1013
    }

    return weather

if __name__ == "__main__":
    print(fetch_weather())
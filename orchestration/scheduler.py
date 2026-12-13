from config.cities import CITIES
from ingestion.fetch_weather import fetch_weather
from ingestion.store_weather import store_weather
from alerts.rules import check_alerts
from alerts.store_alerts import store_alert
import time

while True:
    for city in CITIES:
        data = fetch_weather(city)
        store_weather(data)

        alerts = check_alerts(data)
        for alert in alerts:
            store_alert(alert, data["city"])

    print("Global cycle completed")
    time.sleep(3600)
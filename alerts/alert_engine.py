from ingestion.fetch_weather import fetch_weather
from alerts.rules import check_alerts
from alerts.store_alerts import store_alert

def run_alert_engine():
    data = fetch_weather()
    alerts = check_alerts(data)

    for alert in alerts:
        store_alert(alert, data["city"])
        print(f"ALERT TRIGGERED: {alert['type']} - {alert['message']}")

if __name__ == "__main__":
    run_alert_engine()
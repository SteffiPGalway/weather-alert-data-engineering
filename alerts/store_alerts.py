import psycopg2
from datetime import datetime

def store_alert(alert, city):
    conn = psycopg2.connect(
        host="localhost",
        database="weather_db",
        user="weather",
        password="weather"
    )
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO weather_alerts
        (timestamp, city, alert_type, severity, value, message)
        VALUES (%s,%s,%s,%s,%s,%s)
    """, (
        datetime.utcnow(),
        city,
        alert["type"],
        alert["severity"],
        alert["value"],
        alert["message"]
    ))

    conn.commit()
    cur.close()
    conn.close()
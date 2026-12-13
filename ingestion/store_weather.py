import psycopg2
from ingestion.fetch_weather import fetch_weather

def store_weather(data):
    conn = psycopg2.connect(
        host="localhost",
        database="weather_db",
        user="weather",
        password="weather"
    )
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO weather_data
        (city, timestamp, temperature, humidity, wind_speed, precipitation, pressure)
        VALUES (%s,%s,%s,%s,%s,%s,%s)
    """, (
        data["city"],
        data["timestamp"],
        data["temperature"],
        data["humidity"],
        data["wind_speed"],
        data["precipitation"],
        data["pressure"]
    ))

    conn.commit()
    cur.close()
    conn.close()

if __name__ == "__main__":
    weather = fetch_weather()
    store_weather(weather)
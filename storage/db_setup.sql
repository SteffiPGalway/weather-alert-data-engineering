CREATE TABLE IF NOT EXISTS weather_data (
    id SERIAL PRIMARY KEY,
    city TEXT,
    timestamp TIMESTAMP,
    temperature FLOAT,
    humidity INT,
    wind_speed FLOAT,
    precipitation FLOAT,
    pressure FLOAT
);

CREATE TABLE IF NOT EXISTS weather_alerts (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP,
    city TEXT,
    alert_type TEXT,
    severity TEXT,
    value FLOAT,
    message TEXT
);
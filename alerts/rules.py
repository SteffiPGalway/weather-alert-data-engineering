def check_alerts(data):
    alerts = []

    # Flood risk
    if data["precipitation"] > 20:
        alerts.append({
            "type": "FLOOD_RISK",
            "severity": "HIGH",
            "value": data["precipitation"],
            "message": "Heavy rain detected – flood risk"
        })

    # Heatwave
    if data["temperature"] > 35:
        alerts.append({
            "type": "HEATWAVE",
            "severity": "HIGH",
            "value": data["temperature"],
            "message": "Extreme heat detected"
        })

    # Frost
    if data["temperature"] < 0:
        alerts.append({
            "type": "FROST",
            "severity": "MEDIUM",
            "value": data["temperature"],
            "message": "Frost risk detected"
        })

    # Storm
    if data["wind_speed"] > 20:
        alerts.append({
            "type": "STORM",
            "severity": "HIGH",
            "value": data["wind_speed"],
            "message": "Strong wind – storm risk"
        })

    return alerts
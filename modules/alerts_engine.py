def generate_alerts(kpis):
    alerts = []

    if "promedio_ventas" in kpis and kpis["promedio_ventas"] < 1000:
        alerts.append("⚠️ Ventas promedio bajas")

    return alerts

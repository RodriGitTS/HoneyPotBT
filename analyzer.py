from datetime import datetime, timedelta
from models import obtener_conexiones

def detectar_ataques():
    conexiones = obtener_conexiones()
    alertas = []

    # Regla 1: muchas conexiones desde la misma IP
    por_ip = {}
    for c in conexiones:
        ip = c["ip"]
        por_ip[ip] = por_ip.get(ip, 0) + 1

    for ip, count in por_ip.items():
        if count >= 10:
            alertas.append(f"ALERTA: Más de 10 conexiones desde {ip}")

    return alertas

if __name__ == "__main__":
    for alerta in detectar_ataques():
        print(alerta)

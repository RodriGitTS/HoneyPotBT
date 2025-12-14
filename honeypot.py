import socket
from datetime import datetime
from models import guardar_conexion
import requests
import signal
import sys
import logging
from config import HONEYPOT_HOST, HONEYPOT_PORT, KOTLIN_SERVER_URL, USE_REAL_IP


logging.basicConfig(
    filename="honeypot.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logging.info("===== Inicio del Honeypot =====")

# Socket global para cierre controlado
server_socket = None



def enviar_a_kotlin(ip, timestamp, datos):
    payload = {
        "ip": ip,
        "timestamp": timestamp,
        "datos": datos
    }

    try:
        r = requests.post(KOTLIN_SERVER_URL, json=payload, timeout=5)
        print(f"[→] Enviado a Kotlin: {r.status_code}")
        logging.info(f"Datos enviados a Kotlin con código {r.status_code}")
    except Exception as e:
        print(f"[ERROR] No se pudo enviar al servidor Kotlin: {e}")
        logging.error(f"Error enviando datos a Kotlin: {e}")


def detener_honeypot(signum, frame):
    print("\n[!] Deteniendo honeypot...")

    global server_socket
    if server_socket:
        try:
            server_socket.close()
            print("[!] Socket cerrado correctamente.")
            logging.info("Socket principal cerrado correctamente.")
        except Exception as e:
            print("[ERROR] No se pudo cerrar el socket:", e)
            logging.error(f"Error cerrando socket: {e}")

    logging.info("===== Honeypot detenido =====")
    sys.exit(0)


# Registrar señales para detención limpia
signal.signal(signal.SIGINT, detener_honeypot)
signal.signal(signal.SIGTERM, detener_honeypot)

def iniciar_honeypot():
    global server_socket

    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind((HONEYPOT_HOST, HONEYPOT_PORT))
    server_socket.listen(50)

    print(f"[HONEYPOT] Escuchando en {HONEYPOT_HOST}:{HONEYPOT_PORT}")
    logging.info(f"Honeypot escuchando en {HONEYPOT_HOST}:{HONEYPOT_PORT}")

    while True:
        try:
            cliente, direccion = server_socket.accept()
            cliente.settimeout(5)

            real_ip, puerto = direccion

            # Modo pruebas vs modo real
            ip = real_ip if USE_REAL_IP else "185.142.236.35"

            try:
                datos = cliente.recv(1024).decode(errors="ignore")[:500]
            except:
                datos = "(sin datos)"

            if not datos:
                datos = "(sin datos)"

            timestamp = datetime.now().isoformat()

            guardar_conexion(
                ip=ip,
                puerto=puerto,
                datos=datos,
                timestamp=timestamp
            )

            print(f"[+] Conexión registrada desde {ip}:{puerto} → {datos}")
            logging.info(f"Conexión registrada desde {ip}:{puerto} → {datos}")

            enviar_a_kotlin(ip, timestamp, datos)

            try:
                cliente.sendall(b"SSH-2.0-OpenSSH_7.9p1\r\n")
            except:
                pass

            cliente.close()

        except Exception as e:
            logging.error(f"Error en el loop principal: {e}")

if __name__ == "__main__":
    iniciar_honeypot()

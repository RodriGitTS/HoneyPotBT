#!/bin/bash

echo "=========================================="
echo "   BeeTrap Honeypot - Instalador Automático"
echo "=========================================="

if [ "$EUID" -ne 0 ]; then
  echo "Por favor, ejecuta este script como root (sudo)."
  exit 1
fi

INSTALL_DIR="/opt/honeypot"
SERVICE_FILE="/etc/systemd/system/honeypot.service"

echo "[1/7] Actualizando sistema..."
apt update -y

echo "[2/7] Instalando Python, pip y UFW..."
apt install -y python3 python3-pip ufw

echo "[3/7] Creando directorio del honeypot en $INSTALL_DIR..."
mkdir -p "$INSTALL_DIR"

echo "[4/7] Copiando archivos del proyecto..."
cp honeypot.py "$INSTALL_DIR"/
cp models.py "$INSTALL_DIR"/
cp database.py "$INSTALL_DIR"/
cp config.py "$INSTALL_DIR"/
cp requirements.txt "$INSTALL_DIR"/

cd "$INSTALL_DIR" || exit 1

echo "[5/7] Instalando dependencias Python..."
pip3 install -r requirements.txt

echo "[6/7] Creando servicio systemd..."
cat <<EOF > "$SERVICE_FILE"
[Unit]
Description=BeeTrap Honeypot SSH
After=network.target

[Service]
User=root
WorkingDirectory=$INSTALL_DIR
ExecStart=/usr/bin/python3 $INSTALL_DIR/honeypot.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

echo "Recargando systemd..."
systemctl daemon-reload
systemctl enable honeypot
systemctl start honeypot

echo "[7/7] Configurando firewall (UFW)..."
ufw allow 2222/tcp
ufw reload

echo "=========================================="
echo "  Instalación completada."
echo "  Honeypot escuchando en el puerto 2222."
echo "  Ver logs:  journalctl -u honeypot -f"
echo "=========================================="

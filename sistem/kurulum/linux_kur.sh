#!/usr/bin/env bash
# Ag Gozlemci - Linux (systemd) kurulumu
# Kullanim:  sudo ./kurulum/linux_kur.sh            (normal kullanici olarak calisir)
#            sudo ./kurulum/linux_kur.sh --gercek   (GERCEK gateway aksiyonu icin CAP_NET_ADMIN verir)
set -euo pipefail

KOK="$(cd "$(dirname "$0")/.." && pwd)"
KULLANICI="${SUDO_USER:-$(whoami)}"
PY="$(command -v python3)"
CAPS=""
if [[ "${1:-}" == "--gercek" ]]; then
  CAPS=$'AmbientCapabilities=CAP_NET_ADMIN CAP_NET_RAW\nCapabilityBoundingSet=CAP_NET_ADMIN CAP_NET_RAW'
fi

cat > /etc/systemd/system/ag-gozlemci.service <<EOF
[Unit]
Description=Ag RTT / paket kaybi gozlemcisi (ICMP + HTTPS hibrit)
After=network-online.target
Wants=network-online.target

[Service]
User=${KULLANICI}
WorkingDirectory=${KOK}
ExecStart=${PY} ${KOK}/gozlemci.py
Restart=always
RestartSec=10
Nice=10
CPUQuota=5%
MemoryMax=80M
${CAPS}

[Install]
WantedBy=multi-user.target
EOF

cat > /etc/systemd/system/ag-panel.service <<EOF
[Unit]
Description=Ag gozlemci yerel paneli
After=network.target

[Service]
User=${KULLANICI}
WorkingDirectory=${KOK}
ExecStart=${PY} ${KOK}/app.py
Restart=always
RestartSec=10
Nice=15
CPUQuota=5%
MemoryMax=60M

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable --now ag-gozlemci.service ag-panel.service
echo "Kuruldu. Durum: systemctl status ag-gozlemci   Panel: http://127.0.0.1:8080"

#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

echo "Ag Gozlemci arka plan gorevleri yeniden baslatiliyor..."
echo
sudo ./sistem/kurulum/linux_yeniden_baslat.sh

echo
echo "Panel tarayicida aciliyor: http://127.0.0.1:8080"
sleep 1
xdg-open "http://127.0.0.1:8080" >/dev/null 2>&1 || true
read -r -p "Cikmak icin Enter'a basin..." _

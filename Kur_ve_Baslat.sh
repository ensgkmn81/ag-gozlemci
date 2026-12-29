#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

echo "Ag Gozlemci arka plan servisi kuruluyor..."
echo
sudo ./sistem/kurulum/linux_kur.sh

echo
echo "Panel tarayicida aciliyor: http://127.0.0.1:8080"
sleep 2
xdg-open "http://127.0.0.1:8080" >/dev/null 2>&1 || true
read -r -p "Cikmak icin Enter'a basin..." _

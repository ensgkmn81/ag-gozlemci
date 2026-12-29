#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

echo "Ag Gozlemci arka plan gorevleri durduruluyor ve kaldiriliyor..."
echo
sudo ./sistem/kurulum/linux_kaldir.sh
echo
read -r -p "Tamamlandi. Cikmak icin Enter'a basin..." _

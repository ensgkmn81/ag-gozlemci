#!/usr/bin/env bash
# Ag Gozlemci - Linux (systemd) kaldirma
# Kullanim:  sudo ./kurulum/linux_kaldir.sh
set -euo pipefail

for servis in ag-gozlemci.service ag-panel.service; do
  if systemctl list-unit-files "$servis" --no-legend 2>/dev/null | grep -q "$servis"; then
    systemctl disable --now "$servis" || true
  fi
  rm -f "/etc/systemd/system/$servis"
done

systemctl daemon-reload
echo "Servisler durduruldu ve kaldirildi. (Veritabani dosyalari silinmedi.)"

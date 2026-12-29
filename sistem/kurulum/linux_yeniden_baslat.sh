#!/usr/bin/env bash
# Ag Gozlemci - Linux (systemd) yeniden baslatma
# Kullanim:  sudo ./kurulum/linux_yeniden_baslat.sh
set -euo pipefail

systemctl restart ag-gozlemci.service ag-panel.service
systemctl status ag-gozlemci.service ag-panel.service --no-pager -l || true
echo "Panel: http://127.0.0.1:8080"

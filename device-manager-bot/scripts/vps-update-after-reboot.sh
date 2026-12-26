#!/bin/bash
# Run ON THE VPS after reboot (or from laptop: bash vps-update-after-reboot.sh)
set -euo pipefail
APP_DIR="${APP_DIR:-/opt/device-manager-bot}"
cd "$APP_DIR"
test -d .venv || python3 -m venv .venv
.venv/bin/pip install -q -r requirements.txt
grep -q '^WORKER_PANEL_CONCURRENCY=' .env 2>/dev/null && \
  sed -i 's/^WORKER_PANEL_CONCURRENCY=.*/WORKER_PANEL_CONCURRENCY=60/' .env || \
  echo 'WORKER_PANEL_CONCURRENCY=60' >> .env
grep -q '^SKIP_DEAD_PANELS=' .env 2>/dev/null || echo 'SKIP_DEAD_PANELS=1' >> .env
grep -q '^VALIDATE_ON_ADD=' .env 2>/dev/null && \
  sed -i 's/^VALIDATE_ON_ADD=.*/VALIDATE_ON_ADD=1/' .env || echo 'VALIDATE_ON_ADD=1' >> .env
systemctl restart device-manager-bot
sleep 2
systemctl is-active device-manager-bot
echo "OK — bot restarted"
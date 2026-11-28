#!/system/bin/sh
# Background watchdog after boot — does not block launcher/SystemUI.
MODDIR=${0%/*}
[ -f "$MODDIR/astik_keepalive.sh" ] || exit 0

(
  while [ "$(getprop sys.boot_completed)" != "1" ]; do
    sleep 2
  done
  sleep 5
  pkill -f "astik_keepalive.sh --run" 2>/dev/null
  sleep 1
  sh "$MODDIR/astik_keepalive.sh" --run >>/dev/null 2>&1
) &
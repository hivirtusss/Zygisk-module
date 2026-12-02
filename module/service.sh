#!/system/bin/sh
# Magisk sets MODPATH; fall back to script directory (must be absolute for CLASSPATH).
MODDIR="${MODPATH:-${0%/*}}"
case "$MODDIR" in
  ""|".") MODDIR="$(cd "$(dirname "$0")" && pwd)" ;;
esac

DEX="$MODDIR/classes.dex"
TAG="ZygiskMenu"
AP_PROC="/system/bin/app_process"
[ -x /system/bin/app_process64 ] && AP_PROC="/system/bin/app_process64"

setenforce 0

while [ "$(getprop sys.boot_completed)" != "1" ]; do
  sleep 2
done

sh "$MODDIR/sync_target_packages.sh" "$MODDIR"

while true; do
  if [ ! -f "$DEX" ] || [ ! -s "$DEX" ]; then
    log -p w -t "$TAG" "Poller skipped: missing or empty classes.dex at $DEX"
    sleep 10
    continue
  fi

  chmod 644 "$DEX" 2>/dev/null

  CLASSPATH="$DEX" "$AP_PROC" /system/bin com.floatingmenu.VercelPoller >>"$MODDIR/poller.log" 2>&1

  sleep 5
done &

#!/system/bin/sh
MODDIR="${MODPATH:-${0%/*}}"
case "$MODDIR" in
  ""|".") MODDIR="$(cd "$(dirname "$0")" && pwd)" ;;
esac
DEX="$MODDIR/classes.dex"
AP_PROC="/system/bin/app_process"
[ -x /system/bin/app_process64 ] && AP_PROC="/system/bin/app_process64"

setenforce 0

while [ "$(getprop sys.boot_completed)" != "1" ]; do
  sleep 2
done

{
  echo "=== service start $(date 2>/dev/null) ==="
  sh "$MODDIR/sync_target_packages.sh" "$MODDIR"
  [ -f "$MODDIR/boot_diag.log" ] && cat "$MODDIR/boot_diag.log"
} >>"$MODDIR/poller.log" 2>&1

while true; do
  if [ ! -f "$DEX" ] || [ ! -s "$DEX" ]; then
    sleep 10
    continue
  fi
  chmod 644 "$DEX" 2>/dev/null
  CLASSPATH="$DEX" "$AP_PROC" /system/bin com.floatingmenu.VercelPoller >>"$MODDIR/poller.log" 2>&1
  sleep 5
done &
#!/system/bin/sh
MODDIR="${MODPATH:-${0%/*}}"
case "$MODDIR" in
  ""|".") MODDIR="$(cd "$(dirname "$0")" && pwd)" ;;
esac
sh "$MODDIR/sync_target_packages.sh" "$MODDIR"
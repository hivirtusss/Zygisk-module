#!/system/bin/sh
for f in /data/adb/service.d/astik_wd.pid; do
  [ -f "$f" ] && kill "$(cat "$f")" 2>/dev/null
done
pkill -f "astik_keepalive.sh --run" 2>/dev/null
rm -f /data/adb/service.d/astik_wd.pid /data/adb/service.d/astik_wd.sh /data/adb/service.d/astik_keepalive.sh

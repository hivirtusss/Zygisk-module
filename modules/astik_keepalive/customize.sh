#!/system/bin/sh
chmod 755 "$MODPATH/astik_keepalive.sh" "$MODPATH/service.sh" "$MODPATH/uninstall.sh" 2>/dev/null
# One-shot whitelist + install watchdog copy (loop starts from service.sh)
[ -f "$MODPATH/astik_keepalive.sh" ] && sh "$MODPATH/astik_keepalive.sh" --install >>/dev/null 2>&1
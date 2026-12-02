#!/system/bin/sh
mkdir -p "$MODPATH/webroot"
chmod 755 "$MODPATH/action.sh" 2>/dev/null
chmod 755 "$MODPATH/post-fs-data.sh" 2>/dev/null
chmod 755 "$MODPATH/service.sh" 2>/dev/null
chmod 755 "$MODPATH/refresh_pkglist.sh" 2>/dev/null
chmod 755 "$MODPATH/sync_target_packages.sh" 2>/dev/null
chmod 644 "$MODPATH/classes.dex" 2>/dev/null
sh "$MODPATH/sync_target_packages.sh" "$MODPATH"
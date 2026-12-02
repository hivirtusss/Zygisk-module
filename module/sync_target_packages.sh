#!/system/bin/sh
# Keep target_packages.txt populated so Zygisk companion can inject (empty list = no menu).
MODDIR="${1:-${0%/*}}"
case "$MODDIR" in
  ""|".") MODDIR="$(cd "$(dirname "$0")" && pwd)" ;;
esac
TARGET="$MODDIR/target_packages.txt"
PKGFILE="$MODDIR/pkglist.txt"
DEX="$MODDIR/classes.dex"
DIAG="$MODDIR/boot_diag.log"

sh "$MODDIR/refresh_pkglist.sh" "$MODDIR"
if [ ! -s "$PKGFILE" ]; then
  sleep 5
  sh "$MODDIR/refresh_pkglist.sh" "$MODDIR"
fi

[ -f "$DEX" ] && chmod 644 "$DEX" 2>/dev/null

BLOCKED="me.weishu.kernelsu com.vvb2060.kernelsu com.rifsxd.ksunext me.rifsxds.ksunext com.sukisu.ultra com.topjohnwu.magisk me.bmax.apatch io.github.mmrl com.android.systemui com.android.settings com.android.vending com.google.android.gms com.google.android.gsf"

count_nonempty() {
  if [ ! -f "$1" ]; then
    echo 0
    return
  fi
  grep -v '^\s*$' "$1" 2>/dev/null | wc -l | tr -d ' \n'
}

strip_blocked() {
  _in="$1"
  _out="$2"
  cp "$_in" "$_out" 2>/dev/null || : > "$_out"
  for pkg in $BLOCKED; do
    grep -vx "$pkg" "$_out" > "$_out.tmp" 2>/dev/null && mv "$_out.tmp" "$_out"
  done
  grep -v '^\s*$' "$_out" > "$_out.tmp" 2>/dev/null && mv "$_out.tmp" "$_out" || true
}

[ -f "$TARGET" ] || : > "$TARGET"

# Legacy installs: '*' meant all user apps — expand using pkglist (native does not use wildcards).
if grep -qx '*' "$TARGET" 2>/dev/null; then
  grep -v '^\*$' "$TARGET" > "$TARGET.explicit" 2>/dev/null || : > "$TARGET.explicit"
  if [ -s "$PKGFILE" ]; then
    strip_blocked "$PKGFILE" "$TARGET.new"
    if [ -s "$TARGET.explicit" ]; then
      cat "$TARGET.explicit" "$TARGET.new" | sort -u > "$TARGET"
    else
      mv "$TARGET.new" "$TARGET"
    fi
  else
    # post-fs can run before pm/pkglist is ready — never leave an empty target
    echo '*' > "$TARGET"
  fi
  rm -f "$TARGET.explicit" "$TARGET.new" 2>/dev/null
fi

strip_blocked "$TARGET" "$TARGET"
TARGET_COUNT=$(count_nonempty "$TARGET")
PKG_COUNT=$(count_nonempty "$PKGFILE")

# Empty target = no Zygisk injection → no floating menu (root cause on most devices).
if [ "$TARGET_COUNT" -eq 0 ]; then
  if [ -s "$PKGFILE" ]; then
    strip_blocked "$PKGFILE" "$TARGET"
  else
    echo '*' > "$TARGET"
  fi
  TARGET_COUNT=$(count_nonempty "$TARGET")
fi

{
  echo "=== Virtus zygisk_floating_menu boot diag ==="
  date 2>/dev/null || echo "date unavailable"
  echo "MODDIR=$MODDIR"
  if [ -f "$DEX" ]; then
    ls -l "$DEX" 2>/dev/null
    echo "dex_bytes=$(wc -c < "$DEX" 2>/dev/null || echo 0)"
  else
    echo "ERROR: classes.dex missing"
  fi
  echo "pkglist_count=$PKG_COUNT"
  echo "target_count=$TARGET_COUNT"
  echo "--- target_packages (first 20) ---"
  head -20 "$TARGET" 2>/dev/null
  echo "---"
  echo "If target_count=0: companion will not inject → no floating menu."
  echo "If dex missing: companion injection disabled."
} > "$DIAG" 2>/dev/null

chmod 644 "$TARGET" "$DIAG" "$PKGFILE" 2>/dev/null
exit 0
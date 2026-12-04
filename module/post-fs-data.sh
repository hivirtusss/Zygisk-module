#!/system/bin/sh
# Run early boot — strip wildcard before any app injection decisions.
MODDIR=${0%/*}
TARGET="$MODDIR/target_packages.txt"

sh "$MODDIR/refresh_pkglist.sh" "$MODDIR"

if [ ! -f "$TARGET" ]; then
  : > "$TARGET"
  exit 0
fi

if grep -qx '*' "$TARGET" 2>/dev/null; then
  grep -v '^\*$' "$TARGET" > "$TARGET.tmp" 2>/dev/null || : > "$TARGET.tmp"
  mv "$TARGET.tmp" "$TARGET"
fi

# Drop unsafe packages that crash when hooked (root tools / system UI)
# Root/Magisk + banking/UPI (hooking/root attestation — never inject)
BLOCKED="me.weishu.kernelsu com.vvb2060.kernelsu com.rifsxd.ksunext me.rifsxds.ksunext com.sukisu.ultra com.topjohnwu.magisk me.bmax.apatch io.github.mmrl com.android.systemui com.android.settings com.android.vending com.google.android.gms com.google.android.gsf in.org.npci.bhim com.mobikwik_new com.freecharge.android com.hdfcbank.payzapp com.hdfcbank.mobilebanking com.csam.icici.bank.imobile com.phonepe.app com.google.android.apps.nbu.paisa.user com.sbi.lotusintouch net.one97.paytm com.jiofinance.app com.jio.jiofinance com.naviapp com.tatadigital.tcp com.dreamplug.androidapp com.canarabhim.upiapp.mobility com.canarabank.mobility com.yesbank.yespaynext"
for pkg in $BLOCKED; do
  grep -vx "$pkg" "$TARGET" > "$TARGET.tmp" 2>/dev/null && mv "$TARGET.tmp" "$TARGET"
done

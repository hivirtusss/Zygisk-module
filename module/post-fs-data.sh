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
BLOCKED="me.weishu.kernelsu com.vvb2060.kernelsu com.rifsxd.ksunext me.rifsxds.ksunext com.sukisu.ultra com.topjohnwu.magisk me.bmax.apatch io.github.mmrl com.android.systemui com.android.settings com.android.vending com.google.android.gms com.google.android.gsf com.sbi.lotusintouch com.sbi.SBIFreedomPlus com.sbi.upi com.csam.icici.bank.imobile com.icici.bank.imobile com.hdfcbank.payzapp com.hdfcbank.mobilebanking com.snapwork.hdfc net.one97.paytm com.phonepe.app com.google.android.apps.nbu.paisa.user com.naviapp com.tatadigital.tcp com.tata.neu com.axis.mobile com.mobikwik_new com.freecharge.android com.dreamplug.androidapp in.org.npci.upiapp com.myairtelapp com.unionbankofindia.mpassbook com.idfcfirstbank.mobile"
for pkg in $BLOCKED; do
  grep -vx "$pkg" "$TARGET" > "$TARGET.tmp" 2>/dev/null && mv "$TARGET.tmp" "$TARGET"
done

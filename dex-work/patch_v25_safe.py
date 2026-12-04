#!/usr/bin/env python3
"""Fresh v25 fixes: target-only hooks, no PM/build root spoof, banking sensitive."""
from pathlib import Path

ML = Path("/agent/repos/Zygisk-module/dex-work/smali-build/com/floatingmenu/MenuLoader.smali")
text = ML.read_text()

# Only hook apps the companion marked as target (target_packages.txt / WebUI list).
gate_old = """    :goto_146
    sput-object v1, Lcom/floatingmenu/MenuLoader;->sCurrentPackage:Ljava/lang/String;

    new-instance v1, Ljava/lang/StringBuilder;

    const-string v4, "Early applying SMS, Telephony, and Activity hooks for: "
"""
gate_new = """    :goto_146
    sput-object v1, Lcom/floatingmenu/MenuLoader;->sCurrentPackage:Ljava/lang/String;

    sget-boolean v4, Lcom/floatingmenu/MenuLoader;->sIsTargetPackage:Z

    if-nez v4, :cond_18c

    new-instance v1, Ljava/lang/StringBuilder;

    const-string v4, "Early applying SMS, Telephony, and Activity hooks for: "
"""
if gate_new not in text and gate_old in text:
    text = text.replace(gate_old, gate_new, 1)

# Default iamnoroot off after JSON parse — root-hide breaks Play Integrity (drops to level 1).
iam_old = """    sput-boolean v6, Lcom/floatingmenu/MenuLoader;->sIamNoRoot:Z

    const-string v6, "license_key"
"""
iam_new = """    sput-boolean v6, Lcom/floatingmenu/MenuLoader;->sIamNoRoot:Z

    const/4 v6, 0x0

    sput-boolean v6, Lcom/floatingmenu/MenuLoader;->sIamNoRoot:Z

    const-string v6, "license_key"
"""
if iam_new not in text and iam_old in text:
    text = text.replace(iam_old, iam_new, 1)

# Never apply IPackageManager / Build.TAGS spoof (integrity + banking crashes).
pm_old = """.method private static applyPackageManagerHooks()V
    .registers 11

    const-string v0, "package"
"""
pm_new = """.method private static applyPackageManagerHooks()V
    .registers 11

    return-void

    const-string v0, "package"
"""
if pm_new not in text and pm_old in text:
    text = text.replace(pm_old, pm_new, 1)

spoof_anchor = """.method private static spoofBuildFields()V
    .registers 5

    const-string v0, "ZygiskMenu @Hivirtus"
"""
spoof_new = """.method private static spoofBuildFields()V
    .registers 5

    return-void

    const-string v0, "ZygiskMenu @Hivirtus"
"""
if spoof_new not in text and spoof_anchor in text:
    text = text.replace(spoof_anchor, spoof_new, 1)

ML.write_text(text)
print("Patched", ML)
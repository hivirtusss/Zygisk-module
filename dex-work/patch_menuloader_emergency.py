#!/usr/bin/env python3
"""v7 MenuLoader: add isSimNetMockActive + gate early hooks to target apps only."""
from pathlib import Path

ML = Path("/agent/repos/Zygisk-module/dex-work/smali-build/com/floatingmenu/MenuLoader.smali")
text = ML.read_text()

if ".method public static isSimNetMockActive()Z" not in text:
    method = """
.method public static isSimNetMockActive()Z
    .registers 2
    sget-boolean v0, Lcom/floatingmenu/MenuLoader;->sSim1NetMock:Z
    if-eqz v0, :cond_a
    sget-boolean v0, Lcom/floatingmenu/MenuLoader;->sSim1Enabled:Z
    if-eqz v0, :cond_a
    const/4 v0, 0x1
    return v0
    :cond_a
    sget-boolean v0, Lcom/floatingmenu/MenuLoader;->sSim2NetMock:Z
    if-eqz v0, :cond_14
    sget-boolean v0, Lcom/floatingmenu/MenuLoader;->sSim2Enabled:Z
    if-eqz v0, :cond_14
    const/4 v0, 0x1
    return v0
    :cond_14
    const/4 v0, 0x0
    return v0
.end method

"""
    anchor = ".method private static isTargetApplication(Ljava/lang/String;)Z"
    if anchor not in text:
        raise SystemExit("isTargetApplication anchor missing")
    text = text.replace(anchor, method + anchor)

gate_old = """    :goto_146
    sput-object v1, Lcom/floatingmenu/MenuLoader;->sCurrentPackage:Ljava/lang/String;

    new-instance v1, Ljava/lang/StringBuilder;

    const-string v4, "Early applying SMS, Telephony, and Activity hooks for: "
"""
gate_new = """    :goto_146
    sput-object v1, Lcom/floatingmenu/MenuLoader;->sCurrentPackage:Ljava/lang/String;

    sget-boolean v4, Lcom/floatingmenu/MenuLoader;->sIsTargetPackage:Z

    if-nez v4, :cond_18f

    new-instance v1, Ljava/lang/StringBuilder;

    const-string v4, "Early applying SMS, Telephony, and Activity hooks for: "
"""
if gate_new not in text:
    if gate_old not in text:
        raise SystemExit("hook gate anchor missing")
    text = text.replace(gate_old, gate_new, 1)

# Do not run connectivity hooks unless net mock is actually on.
sched_old = """    invoke-static {}, Lcom/floatingmenu/MenuLoader;->scheduleDeferredConnectivityHooks()V

    sget-boolean v1, Lcom/floatingmenu/MenuLoader;->sIamNoRoot:Z
"""
sched_new = """    invoke-static {}, Lcom/floatingmenu/MenuLoader;->isSimNetMockActive()Z

    move-result v1

    if-eqz v1, :cond_conn_skip

    invoke-static {}, Lcom/floatingmenu/MenuLoader;->scheduleDeferredConnectivityHooks()V

    :cond_conn_skip
    sget-boolean v1, Lcom/floatingmenu/MenuLoader;->sIamNoRoot:Z
"""
if sched_new not in text and sched_old in text:
    text = text.replace(sched_old, sched_new, 1)

ML.write_text(text)
print("Patched", ML)
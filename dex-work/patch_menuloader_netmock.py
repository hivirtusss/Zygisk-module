#!/usr/bin/env python3
"""v7 MenuLoader: isSimNetMockActive, config flags, setNetMockFlags — no Ex3/Vercel churn."""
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

.method public static setNetMockFlags(ZZ)V
    .registers 4
    sput-boolean p0, Lcom/floatingmenu/MenuLoader;->sSim1NetMock:Z
    sput-boolean p1, Lcom/floatingmenu/MenuLoader;->sSim2NetMock:Z
    invoke-static {}, Lcom/floatingmenu/MenuLoader;->getApplicationContext()Landroid/app/Application;
    move-result-object v0
    if-eqz v0, :cond_2a
    const-string v1, "zygisk_menu_prefs"
    const/4 p0, 0x0
    invoke-virtual {v0, v1, p0}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;
    move-result-object v0
    invoke-interface {v0}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;
    move-result-object v0
    sget-boolean p0, Lcom/floatingmenu/MenuLoader;->sSim1NetMock:Z
    invoke-static {p0}, Ljava/lang/String;->valueOf(Z)Ljava/lang/String;
    move-result-object p0
    const-string v1, "sim1_net_mock"
    invoke-interface {v0, v1, p0}, Landroid/content/SharedPreferences$Editor;->putString(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;
    sget-boolean p0, Lcom/floatingmenu/MenuLoader;->sSim2NetMock:Z
    invoke-static {p0}, Ljava/lang/String;->valueOf(Z)Ljava/lang/String;
    move-result-object p0
    const-string p1, "sim2_net_mock"
    invoke-interface {v0, p1, p0}, Landroid/content/SharedPreferences$Editor;->putString(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;
    invoke-interface {v0}, Landroid/content/SharedPreferences$Editor;->apply()V
    :cond_2a
    invoke-static {}, Lcom/floatingmenu/MenuLoader;->scheduleDeferredConnectivityHooks()V
    return-void
.end method

"""
    anchor = ".method private static isTargetApplication(Ljava/lang/String;)Z"
    if anchor not in text:
        raise SystemExit("isTargetApplication anchor missing")
    text = text.replace(anchor, method + anchor)

net_block = """    sput-boolean v6, Lcom/floatingmenu/MenuLoader;->sIamNoRoot:Z

    const-string v6, "sim1_net_mock"

    invoke-static {p1, v6}, Lcom/floatingmenu/MenuLoader;->getJsonBoolean(Ljava/lang/String;Ljava/lang/String;)Z

    move-result v6

    sput-boolean v6, Lcom/floatingmenu/MenuLoader;->sSim1NetMock:Z

    const-string v6, "sim2_net_mock"

    invoke-static {p1, v6}, Lcom/floatingmenu/MenuLoader;->getJsonBoolean(Ljava/lang/String;Ljava/lang/String;)Z

    move-result v6

    sput-boolean v6, Lcom/floatingmenu/MenuLoader;->sSim2NetMock:Z

    const-string v6, "license_key"
"""
old = """    sput-boolean v6, Lcom/floatingmenu/MenuLoader;->sIamNoRoot:Z

    const-string v6, "license_key"
"""
if "sim1_net_mock" not in text and old in text:
    text = text.replace(old, net_block, 1)

ML.write_text(text)
print("Patched", ML)
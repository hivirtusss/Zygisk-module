#!/usr/bin/env python3
"""Patch v7 MenuLoader only: isSimNetMockActive + config flags. Do not touch FloatingMenu."""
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

net_block = """    sput-boolean v6, Lcom/floatingmenu/MenuLoader;->sIamNoRoot:Z

    const-string v6, "sim1_net_mock"

    invoke-static {p1, v6}, Lcom/floatingmenu/MenuLoader;->getJsonBoolean(Ljava/lang/String;Ljava/lang/String;)Z

    move-result v6

    sput-boolean v6, Lcom/floatingmenu/MenuLoader;->sSim1NetMock:Z

    const-string v6, "sim2_net_mock"

    invoke-static {p1, v6}, Lcom/floatingmenu/MenuLoader;->getJsonBoolean(Ljava/lang/String;Ljava/lang/String;)Z

    move-result v6

    sput-boolean v6, Lcom/floatingmenu/MenuLoader;->sSim2NetMock:Z

    sget-boolean v6, Lcom/floatingmenu/MenuLoader;->sSim1NetMock:Z

    if-nez v6, :cond_net_f0

    const-string v6, "mock_data_subscription"

    invoke-static {p1, v6}, Lcom/floatingmenu/MenuLoader;->getJsonBoolean(Ljava/lang/String;Ljava/lang/String;)Z

    move-result v6

    if-eqz v6, :cond_net_f0

    const/4 v6, 0x1

    sput-boolean v6, Lcom/floatingmenu/MenuLoader;->sSim1NetMock:Z

    :cond_net_f0
"""

old = """    sput-boolean v6, Lcom/floatingmenu/MenuLoader;->sIamNoRoot:Z

    const-string v6, "license_key"
"""
if "sim1_net_mock" not in text and old in text:
    text = text.replace(old, net_block + "\n    const-string v6, \"license_key\"\n", 1)
elif "sim1_net_mock" in text:
    pass
else:
    raise SystemExit("init anchor for net flags not found")

ML.write_text(text)
print("Patched", ML)
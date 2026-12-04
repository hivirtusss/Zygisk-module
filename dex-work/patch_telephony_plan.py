#!/usr/bin/env python3
"""ITelephony: mock active data/SMS plan for UPI/wallet apps."""
from pathlib import Path

P = Path("/agent/repos/Zygisk-module/dex-work/smali-build/com/floatingmenu/MenuLoader$17.smali")
text = P.read_text()

anchor = """    :cond_24
    const-string v0, "hasIccCard"
"""
block = """    :cond_24
    const-string v0, "isDataEnabled"

    invoke-virtual {p1, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_plan_bool

    const-string v0, "isUserDataEnabled"

    invoke-virtual {p1, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_plan_bool

    const-string v0, "isDataConnectionAllowed"

    invoke-virtual {p1, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_plan_bool

    const-string v0, "isSmsCapable"

    invoke-virtual {p1, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_plan_bool

    const-string v0, "isDataCapable"

    invoke-virtual {p1, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_plan_bool

    const-string v0, "isVoiceCapable"

    invoke-virtual {p1, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_plan_bool

    const-string v0, "needMobileRadioPower"

    invoke-virtual {p1, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_plan_bool

    const-string v0, "getDataState"

    invoke-virtual {p1, v0}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z

    move-result v0

    if-eqz v0, :cond_plan_data

    const-string v0, "getDataActivity"

    invoke-virtual {p1, v0}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z

    move-result v0

    if-eqz v0, :cond_plan_data

    const-string v0, "getDataNetworkType"

    invoke-virtual {p1, v0}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z

    move-result v0

    if-eqz v0, :cond_plan_net

    const-string v0, "getNetworkType"

    invoke-virtual {p1, v0}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z

    move-result v0

    if-eqz v0, :cond_plan_net

    const-string v0, "getVoiceNetworkType"

    invoke-virtual {p1, v0}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z

    move-result v0

    if-eqz v0, :cond_plan_net

    goto :goto_plan_checks_done

    :cond_plan_net
    const/16 v0, 0xd

    invoke-static {v0}, Ljava/lang/Integer;->valueOf(I)Ljava/lang/Integer;

    move-result-object p1

    return-object p1

    :cond_plan_data
    const/4 v0, 0x2

    invoke-static {v0}, Ljava/lang/Integer;->valueOf(I)Ljava/lang/Integer;

    move-result-object p1

    return-object p1

    :cond_plan_bool
    sget-object p1, Ljava/lang/Boolean;->TRUE:Ljava/lang/Boolean;

    return-object p1

    :goto_plan_checks_done
    const-string v0, "hasIccCard"
"""

if block not in text:
    if anchor not in text:
        raise SystemExit("MenuLoader$17 anchor missing")
    text = text.replace(anchor, block, 1)

P.write_text(text)
print("Patched", P)
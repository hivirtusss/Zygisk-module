#!/usr/bin/env python3
"""Skip MenuLoader hooks (and floating UI) for banking/UPI even if still on target list."""
from pathlib import Path

ML = Path(__file__).resolve().parent / "smali-build/com/floatingmenu/MenuLoader.smali"
text = ML.read_text()

SENSITIVE_OLD = """.method public static isSensitiveApp(Ljava/lang/String;)Z
    .registers 1

    const/4 p0, 0x0

    return p0
.end method"""

# Substrings of known banking / UPI / wallet packages (lowercase package name).
SENSITIVE_NEW = r""".method public static isSensitiveApp(Ljava/lang/String;)Z
    .registers 3

    const/4 v0, 0x0

    if-eqz p0, :ret0

    invoke-virtual {p0}, Ljava/lang/String;->isEmpty()Z

    move-result v1

    if-eqz v1, :ret0

    invoke-virtual {p0}, Ljava/lang/String;->toLowerCase()Ljava/lang/String;

    move-result-object p0

    const-string v1, "me.weishu.kernelsu"

    invoke-virtual {p0, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v1

    if-eqz v1, :ret1

    const-string v1, "com.topjohnwu.magisk"

    invoke-virtual {p0, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v1

    if-eqz v1, :ret1

    const-string v1, "bhim"

    invoke-virtual {p0, v1}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z

    move-result v1

    if-eqz v1, :ret1

    const-string v1, "mobikwik"

    invoke-virtual {p0, v1}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z

    move-result v1

    if-eqz v1, :ret1

    const-string v1, "freecharge"

    invoke-virtual {p0, v1}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z

    move-result v1

    if-eqz v1, :ret1

    const-string v1, "paytm"

    invoke-virtual {p0, v1}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z

    move-result v1

    if-eqz v1, :ret1

    const-string v1, "phonepe"

    invoke-virtual {p0, v1}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z

    move-result v1

    if-eqz v1, :ret1

    const-string v1, "paisa.user"

    invoke-virtual {p0, v1}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z

    move-result v1

    if-eqz v1, :ret1

    const-string v1, "hdfcbank"

    invoke-virtual {p0, v1}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z

    move-result v1

    if-eqz v1, :ret1

    const-string v1, "icici.bank"

    invoke-virtual {p0, v1}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z

    move-result v1

    if-eqz v1, :ret1

    const-string v1, "sbi."

    invoke-virtual {p0, v1}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z

    move-result v1

    if-eqz v1, :ret1

    const-string v1, "yesbank"

    invoke-virtual {p0, v1}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z

    move-result v1

    if-eqz v1, :ret1

    const-string v1, "canarabhim"

    invoke-virtual {p0, v1}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z

    move-result v1

    if-eqz v1, :ret1

    const-string v1, "canarabank"

    invoke-virtual {p0, v1}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z

    move-result v1

    if-eqz v1, :ret1

    const-string v1, "jiofinance"

    invoke-virtual {p0, v1}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z

    move-result v1

    if-eqz v1, :ret1

    const-string v1, "naviapp"

    invoke-virtual {p0, v1}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z

    move-result v1

    if-eqz v1, :ret1

    const-string v1, "tatadigital"

    invoke-virtual {p0, v1}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z

    move-result v1

    if-eqz v1, :ret1

    const-string v1, "dreamplug"

    invoke-virtual {p0, v1}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z

    move-result v1

    if-eqz v1, :ret1

    const-string v1, "kotak"

    invoke-virtual {p0, v1}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z

    move-result v1

    if-eqz v1, :ret1

    const-string v1, "axis.mobile"

    invoke-virtual {p0, v1}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z

    move-result v1

    if-eqz v1, :ret1

    const-string v1, "idfcfirstbank"

    invoke-virtual {p0, v1}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z

    move-result v1

    if-eqz v1, :ret1

    const-string v1, "bajajfinserv"

    invoke-virtual {p0, v1}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z

    move-result v1

    if-eqz v1, :ret1

    goto :ret0

    :ret1
    const/4 v0, 0x1

    :ret0
    return v0
.end method"""

if SENSITIVE_NEW not in text:
    if SENSITIVE_OLD not in text:
        raise SystemExit("isSensitiveApp anchor not found")
    text = text.replace(SENSITIVE_OLD, SENSITIVE_NEW, 1)

SKIP_ANCHOR = """    sput-object v1, Lcom/floatingmenu/MenuLoader;->sCurrentPackage:Ljava/lang/String;

    new-instance v1, Ljava/lang/StringBuilder;

    const-string v4, "Early applying SMS, Telephony, and Activity hooks for: "
"""

SKIP_INSERT = """    sput-object v1, Lcom/floatingmenu/MenuLoader;->sCurrentPackage:Ljava/lang/String;

    sget-object v4, Lcom/floatingmenu/MenuLoader;->sCurrentPackage:Ljava/lang/String;

    invoke-static {v4}, Lcom/floatingmenu/MenuLoader;->isSensitiveApp(Ljava/lang/String;)Z

    move-result v4

    if-eqz v4, :cond_bank_safe_exit

    new-instance v1, Ljava/lang/StringBuilder;

    const-string v4, "Early applying SMS, Telephony, and Activity hooks for: "
"""

EXIT_ANCHOR = """    invoke-virtual {v0}, Ljava/lang/Thread;->start()V

    return-void
.end method

.method public static isSensitiveApp"""

EXIT_INSERT = """    invoke-virtual {v0}, Ljava/lang/Thread;->start()V

    return-void

    :cond_bank_safe_exit
    const/4 v0, 0x0

    sput-boolean v0, Lcom/floatingmenu/MenuLoader;->sIsTargetPackage:Z

    const-string v0, "ZygiskMenu @Hivirtus"

    const-string v1, "Skipping hooks for sensitive banking/UPI package"

    invoke-static {v0, v1}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I

    return-void
.end method

.method public static isSensitiveApp"""

if SKIP_INSERT not in text and SKIP_ANCHOR in text:
    text = text.replace(SKIP_ANCHOR, SKIP_INSERT, 1)

if ":cond_bank_safe_exit" not in text and EXIT_ANCHOR in text:
    text = text.replace(EXIT_ANCHOR, EXIT_INSERT, 1)

ML.write_text(text)
print("Patched banking skip in", ML)
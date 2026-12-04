#!/usr/bin/env python3
"""Restore full hooks on all target packages (including banking/UPI)."""
from pathlib import Path

ML = Path(__file__).resolve().parent / "smali-build/com/floatingmenu/MenuLoader.smali"
text = ML.read_text()

SKIP_REVERT = """    sput-object v1, Lcom/floatingmenu/MenuLoader;->sCurrentPackage:Ljava/lang/String;

    sget-object v4, Lcom/floatingmenu/MenuLoader;->sCurrentPackage:Ljava/lang/String;

    invoke-static {v4}, Lcom/floatingmenu/MenuLoader;->isSensitiveApp(Ljava/lang/String;)Z

    move-result v4

    if-eqz v4, :cond_bank_safe_exit

    new-instance v1, Ljava/lang/StringBuilder;
"""

SKIP_ORIG = """    sput-object v1, Lcom/floatingmenu/MenuLoader;->sCurrentPackage:Ljava/lang/String;

    new-instance v1, Ljava/lang/StringBuilder;
"""

EXIT_REVERT = """
    :cond_bank_safe_exit
    const/4 v0, 0x0

    sput-boolean v0, Lcom/floatingmenu/MenuLoader;->sIsTargetPackage:Z

    const-string v0, "ZygiskMenu @Hivirtus"

    const-string v1, "Skipping hooks for sensitive banking/UPI package"

    invoke-static {v0, v1}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I

    return-void
"""

SENSITIVE_STUB = """.method public static isSensitiveApp(Ljava/lang/String;)Z
    .registers 1

    const/4 p0, 0x0

    return p0
.end method"""

if SKIP_REVERT in text:
    text = text.replace(SKIP_REVERT, SKIP_ORIG, 1)

if EXIT_REVERT in text:
    text = text.replace(EXIT_REVERT, "", 1)

# Replace full isSensitiveApp implementation with stub
start = text.find(".method public static isSensitiveApp(Ljava/lang/String;)Z")
if start == -1:
    raise SystemExit("isSensitiveApp not found")
end = text.find(".end method", start) + len(".end method")
text = text[:start] + SENSITIVE_STUB + text[end:]

ML.write_text(text)
print("Reverted banking skip in", ML)
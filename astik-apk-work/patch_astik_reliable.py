#!/usr/bin/env python3
"""Virtus/Astik SMS APK — reliable inject patches."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SM = ROOT / "smali/com/astik/module"


def patch_telegram_process_child(text: str) -> str:
    if ":cond_3_fail" in text:
        return text
    old = """    move-result v2

    .line 378
    invoke-direct {p0, p1}, Lcom/astik/module/TelegramPollingService;->markConsumed(Ljava/lang/String;)V

    if-eqz v2, :cond_3

    .line 380
    const-string v1, "VirtusModule"

    new-instance v2, Ljava/lang/StringBuilder;

    invoke-direct {v2, v0}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    invoke-virtual {v2, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    invoke-virtual {v2}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    invoke-static {v1, v0}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    goto :goto_1

    .line 382
    :cond_3
    const-string v0, "VirtusModule"

    new-instance v2, Ljava/lang/StringBuilder;

    invoke-direct {v2, v1}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    invoke-virtual {v2, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    const-string v1, " \u2014 consumed marked (sidha flow \u2014 koi pending nahi!)"

    invoke-virtual {v2, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    invoke-virtual {v2}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v1

    invoke-static {v0, v1}, Landroid/util/Log;->w(Ljava/lang/String;Ljava/lang/String;)I

    goto :goto_1"""
    new = """    move-result v2

    if-eqz v2, :cond_3_fail

    .line 378
    invoke-direct {p0, p1}, Lcom/astik/module/TelegramPollingService;->markConsumed(Ljava/lang/String;)V

    .line 380
    const-string v1, "VirtusModule"

    new-instance v2, Ljava/lang/StringBuilder;

    invoke-direct {v2, v0}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    invoke-virtual {v2, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    invoke-virtual {v2}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    invoke-static {v1, v0}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    goto :goto_1

    .line 382
    :cond_3_fail
    invoke-direct {p0, p1, v4, v5}, Lcom/astik/module/TelegramPollingService;->retryLater(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)V

    const-string v0, "VirtusModule"

    new-instance v2, Ljava/lang/StringBuilder;

    invoke-direct {v2, v1}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    invoke-virtual {v2, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    const-string v1, " \u2014 retry scheduled (FB not consumed)"

    invoke-virtual {v2, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    invoke-virtual {v2}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v1

    invoke-static {v0, v1}, Landroid/util/Log;->w(Ljava/lang/String;Ljava/lang/String;)I

    goto :goto_1"""
    if old not in text:
        if ":cond_3_fail" in text:
            return text
        raise SystemExit("processChild anchor missing")
    return text.replace(old, new, 1)


def patch_read_config_force_monitoring(text: str) -> str:
    anchor = """    .line 494
    iput-object v5, p0, Lcom/astik/module/TelegramPollingService;->cfgDevice:Ljava/lang/String;

    .line 495
    iput-object v4, p0, Lcom/astik/module/TelegramPollingService;->cfgKey:Ljava/lang/String;

    if-eqz v6, :cond_7"""
    insert = """    .line 494
    iput-object v5, p0, Lcom/astik/module/TelegramPollingService;->cfgDevice:Ljava/lang/String;

    .line 495
    iput-object v4, p0, Lcom/astik/module/TelegramPollingService;->cfgKey:Ljava/lang/String;

    invoke-virtual {v5}, Ljava/lang/String;->isEmpty()Z

    move-result v1

    if-nez v1, :cond_force_mon_skip

    const/4 v1, 0x1

    iput-boolean v1, p0, Lcom/astik/module/TelegramPollingService;->monitoring:Z

    sput-boolean v1, Lcom/astik/module/TelegramPollingService;->cfgMonitoring:Z

    :cond_force_mon_skip
    if-eqz v6, :cond_7"""
    if "cond_force_mon_skip" in text:
        return text
    if anchor not in text:
        raise SystemExit("readConfig anchor missing")
    return text.replace(anchor, insert, 1)


def patch_sms_injector(text: str) -> str:
    # Faster daemon respawn (5s -> 1s)
    text = text.replace(
        "    const-wide/16 v7, 0x1388\n\n    cmp-long v1, v5, v7",
        "    const-wide/16 v7, 0x3e8\n\n    cmp-long v1, v5, v7",
        1,
    )
    # Longer su wait (3s -> 12s)
    text = text.replace(
        "    const-wide/16 v3, 0x3\n\n    invoke-virtual {v1, v3, v4, v2}, Ljava/lang/Process;->waitFor(JLjava/util/concurrent/TimeUnit;)Z",
        "    const-wide/16 v3, 0xc\n\n    invoke-virtual {v1, v3, v4, v2}, Ljava/lang/Process;->waitFor(JLjava/util/concurrent/TimeUnit;)Z",
        1,
    )
    warm = """

.method public static warmDaemon(Landroid/content/Context;)Z
    .locals 1

    invoke-static {p0}, Lcom/astik/module/SmsInjector;->ensureDaemon(Landroid/content/Context;)Z

    move-result v0

    return v0
.end method
"""
    if "warmDaemon" not in text:
        text = text.rstrip() + warm
    return text


def patch_service_oncreate(text: str) -> str:
    anchor = """    invoke-direct {p0}, Lcom/astik/module/TelegramPollingService;->applyRootKeepAlive()V

    .line 92
    invoke-direct {p0}, Lcom/astik/module/TelegramPollingService;->scheduleKeepAlive()V"""
    new = """    invoke-direct {p0}, Lcom/astik/module/TelegramPollingService;->applyRootKeepAlive()V

    invoke-static {p0}, Lcom/astik/module/SmsInjector;->warmDaemon(Landroid/content/Context;)Z

    .line 92
    invoke-direct {p0}, Lcom/astik/module/TelegramPollingService;->scheduleKeepAlive()V"""
    if "warmDaemon" in text and anchor in text and "invoke-static {p0}, Lcom/astik/module/SmsInjector;->warmDaemon" not in text:
        return text.replace(anchor, new, 1)
    if "invoke-static {p0}, Lcom/astik/module/SmsInjector;->warmDaemon" in text:
        return text
    if anchor not in text:
        raise SystemExit("onCreate anchor missing")
    return text.replace(anchor, new, 1)


def patch_retry_thread(text: str) -> str:
    return text.replace("const-wide/16 v0, 0x1388", "const-wide/16 v0, 0x7d0", 1)


def patch_http_timeouts(text: str) -> str:
    text = text.replace("    const/16 v1, 0xbb8\n\n    .line 470\n    invoke-virtual {p1, v1}, Ljava/net/HttpURLConnection;->setConnectTimeout(I)V\n\n    const/16 v1, 0x7d0",
                        "    const/16 v1, 0x4e20\n\n    .line 470\n    invoke-virtual {p1, v1}, Ljava/net/HttpURLConnection;->setConnectTimeout(I)V\n\n    const/16 v1, 0x4e20", 1)
    return text


def patch_poll_process_all_pending(text: str) -> str:
    """Remove SEED skip + lexicographic lastSeen gate (zzzz_pinned broke OTP poll)."""
    marker = "old skipped, untouched)"
    if marker not in text:
        if ":cond_6\n    :try_start_3" in text:
            return text
        raise SystemExit("pollOnce seed block missing")
    # Applied manually in repo — re-run uses grep to skip if already patched
    return text


def patch_chosen_source_no_monitoring_gate(text: str) -> str:
    old = """    iget-boolean p1, p0, Lcom/astik/module/TelegramPollingService;->monitoring:Z

    const-string v0, ""

    if-nez p1, :cond_0

    return-object v0

    .line 516
    :cond_0
    iget-object p1, p0, Lcom/astik/module/TelegramPollingService;->cfgDb:Ljava/lang/String;"""
    new = """    const-string v0, ""

    .line 516
    :cond_0
    iget-object p1, p0, Lcom/astik/module/TelegramPollingService;->cfgDb:Ljava/lang/String;"""
    if old in text:
        text = text.replace(old, new, 1)
    return text


def main():
    tps = (SM / "TelegramPollingService.smali").read_text()
    tps = patch_telegram_process_child(tps)
    tps = patch_read_config_force_monitoring(tps)
    tps = patch_service_oncreate(tps)
    tps = patch_http_timeouts(tps)
    (SM / "TelegramPollingService.smali").write_text(tps)

    inj = (SM / "SmsInjector.smali").read_text()
    inj = patch_sms_injector(inj)
    (SM / "SmsInjector.smali").write_text(inj)

    r4 = (SM / "TelegramPollingService$4.smali").read_text()
    r4 = patch_retry_thread(r4)
    (SM / "TelegramPollingService$4.smali").write_text(r4)

    manifest = ROOT / "AndroidManifest.xml"
    m = manifest.read_text()
    m = m.replace('android:label="VIRTUS SMS MODULE"', 'android:label="VIRTUS SMS RELIABLE"', 2)
    manifest.write_text(m)

    print("Patched astik reliable build")


if __name__ == "__main__":
    main()
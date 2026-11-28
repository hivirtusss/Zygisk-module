#!/system/bin/sh
# astik_keepalive.sh — root keep-alive for com.astik.module (SMS module APK)
#
# Why: the APK's poll/inject loop runs inside its foreground service. When the
# ROM kills that process (Doze, battery saver, swipe-away, OEM cleaner) nothing
# outside the app can bring it back, so injection stops until the app is opened.
# This script lives OUTSIDE the app, as root, and restarts the service whenever
# it disappears. Installed to /data/adb/service.d so it also runs at boot.
#
#   sh astik_keepalive.sh --install    (root)
#   sh astik_keepalive.sh --status
#   sh astik_keepalive.sh --uninstall
#   sh astik_keepalive.sh --run        (the loop itself)

PKG=com.astik.module
SVC=$PKG/.TelegramPollingService
NAME=astik_wd.sh
LOOP_SEC=15

if [ -d /data/adb ]; then
    DIR=/data/adb/service.d
else
    DIR=/data/local/tmp
fi
# test/override hook (harmless on device)
[ -n "$ASTIK_WD_DIR" ] && DIR=$ASTIK_WD_DIR
SELF=$DIR/$NAME
PIDF=$DIR/astik_wd.pid
LOG=$DIR/astik_wd.log

log() {
    echo "$(date '+%m-%d %H:%M:%S') $*" >> "$LOG"
    # keep the log small
    if [ "$(wc -l < "$LOG" 2>/dev/null || echo 0)" -gt 300 ]; then
        tail -n 150 "$LOG" > "$LOG.tmp" && mv "$LOG.tmp" "$LOG"
    fi
}

apply_permissions() {
    cmd deviceidle whitelist +$PKG >/dev/null 2>&1
    dumpsys deviceidle whitelist +$PKG >/dev/null 2>&1
    for op in RUN_ANY_IN_BACKGROUND RUN_IN_BACKGROUND START_FOREGROUND WAKE_LOCK; do
        cmd appops set $PKG $op allow >/dev/null 2>&1
    done
    # Android 12+ "unused app" hibernation must not touch it either
    cmd activity set-inactive $PKG false >/dev/null 2>&1
}

# Ask LMKD to spare the app process (root-only, survives Doze pressure).
protect_oom() {
    for p in $(pidof $PKG 2>/dev/null); do
        [ -d /proc/$p ] && echo -900 > /proc/$p/oom_score_adj 2>/dev/null
    done
}

service_running() {
    dumpsys activity services $PKG 2>/dev/null | grep -q TelegramPollingService
}

start_service() {
    am start-foreground-service -n $SVC >/dev/null 2>&1
}

case "$1" in
--install)
    mkdir -p "$DIR"
    cp "$0" "$SELF" 2>/dev/null || cat "$0" > "$SELF"
    chmod 755 "$SELF"
    apply_permissions
    if [ -f "$PIDF" ] && kill -0 "$(cat "$PIDF" 2>/dev/null)" 2>/dev/null; then
        echo "watchdog already running (pid $(cat "$PIDF"))"
    else
        setsid sh "$SELF" --run >/dev/null 2>&1 &
        sleep 1
    fi
    [ -f "$DIR/astik_keepalive.sh" ] || cp "$0" "$DIR/astik_keepalive.sh" 2>/dev/null
    log "installed dir=$DIR"
    echo "installed: $SELF"
    echo "watchdog pid: $(cat "$PIDF" 2>/dev/null || echo none)"
    echo "service running: $(service_running && echo yes || echo no)"
    ;;
--status)
    echo "dir:        $DIR"
    echo "watchdog:   $(if [ -f "$PIDF" ] && kill -0 "$(cat "$PIDF" 2>/dev/null)" 2>/dev/null; then echo "running pid $(cat "$PIDF")"; else echo STOPPED; fi)"
    echo "service:    $(service_running && echo running || echo stopped)"
    echo "whitelist:  $(dumpsys deviceidle whitelist 2>/dev/null | grep -c "$PKG") entry(ies)"
    echo "appops:     $(cmd appops get $PKG RUN_ANY_IN_BACKGROUND 2>/dev/null | head -1)"
    echo "--- last log ---"
    tail -n 8 "$LOG" 2>/dev/null || echo "(no log)"
    ;;
--uninstall)
    [ -f "$PIDF" ] && kill "$(cat "$PIDF")" 2>/dev/null
    rm -f "$PIDF" "$SELF" "$LOG"
    echo "uninstalled (service left as-is)"
    ;;
--run)
    mkdir -p "$DIR" 2>/dev/null
    # single instance: if a live watchdog already owns the pidfile, stop here
    if [ -f "$PIDF" ]; then
        OLD=$(cat "$PIDF" 2>/dev/null)
        if [ -n "$OLD" ] && [ "$OLD" != "$$" ] && kill -0 "$OLD" 2>/dev/null; then
            exit 0
        fi
    fi
    echo $$ > "$PIDF"
    apply_permissions
    log "watchdog start pid=$$ dir=$DIR"
    misses=0
    while true; do
        if service_running; then
            protect_oom
            misses=0
        else
            misses=$((misses + 1))
            start_service
            # second attempt also tries a plain (non-FG) start, in case the ROM
            # refuses a background FGS start even for an allowlisted app
            [ "$misses" -ge 2 ] && am start-service -n $SVC >/dev/null 2>&1
            sleep 3
            if service_running; then
                log "service was down (miss=$misses) -> restarted"
                misses=0
            else
                log "service still down after start attempt (miss=$misses)"
                if [ "$misses" -ge 4 ]; then
                    apply_permissions
                    misses=0
                fi
            fi
        fi
        sleep "$LOOP_SEC"
    done
    ;;
*)
    echo "usage: sh $0 --install|--status|--uninstall|--run"
    ;;
esac

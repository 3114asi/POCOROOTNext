#!/system/bin/sh
# Align ro.system.build.fingerprint and strip custom/ksunext suffixes from uname via SUSFS.
BUILD=$(getprop ro.build.fingerprint)
for rp in /data/adb/ksu/bin/resetprop /data/adb/magisk/resetprop resetprop; do
    if command -v "$rp" >/dev/null 2>&1 || [ -x "$rp" ]; then
        [ -n "$BUILD" ] && "$rp" -n ro.system.build.fingerprint "$BUILD" >/dev/null 2>&1
        break
    fi
done

# Derive clean GKI release string dynamically from current kernel (e.g. 6.6.118-android15-6.6 or 6.1.75-android14-6.1)
RAW_UNAME=$(uname -r 2>/dev/null)
CLEAN_UNAME=""
case "$RAW_UNAME" in
    *-android*)
        KVER=$(printf '%s' "$RAW_UNAME" | sed -n 's/^\([0-9][0-9]*\.[0-9][0-9]*\.[0-9][0-9]*\)-android\([0-9][0-9]*\).*/\1-android\2/p')
        KMAJ=$(printf '%s' "$RAW_UNAME" | sed -n 's/^\([0-9][0-9]*\.[0-9][0-9]*\).*/\1/p')
        if [ -n "$KVER" ] && [ -n "$KMAJ" ]; then
            CLEAN_UNAME="${KVER}-${KMAJ}"
        fi
        ;;
esac

if [ -n "$CLEAN_UNAME" ]; then
    for sf in /data/adb/ksu/bin/ksu_susfs /data/adb/ksu_susfs ksu_susfs; do
        if command -v "$sf" >/dev/null 2>&1 || [ -x "$sf" ]; then
            "$sf" set_uname "$CLEAN_UNAME" "#1 SMP PREEMPT" >/dev/null 2>&1
            break
        fi
    done
fi

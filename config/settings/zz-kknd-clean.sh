#!/system/bin/sh
# Align ro.system.build.fingerprint and strip ksunext from uname via SUSFS.
BUILD=$(getprop ro.build.fingerprint)
for rp in /data/adb/ksu/bin/resetprop /data/adb/magisk/resetprop resetprop; do
    if command -v "$rp" >/dev/null 2>&1 || [ -x "$rp" ]; then
        [ -n "$BUILD" ] && "$rp" -n ro.system.build.fingerprint "$BUILD" >/dev/null 2>&1
        break
    fi
done
for sf in /data/adb/ksu/bin/ksu_susfs /data/adb/ksu_susfs ksu_susfs; do
    if command -v "$sf" >/dev/null 2>&1 || [ -x "$sf" ]; then
        "$sf" set_uname 6.6.118-android15-6.6 "#1 SMP PREEMPT" >/dev/null 2>&1
        break
    fi
done

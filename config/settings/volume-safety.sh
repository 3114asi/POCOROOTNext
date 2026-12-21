#!/system/bin/sh
# Disable safe/high volume warning dialogs on boot and in AudioService
for rp in /data/adb/ksu/bin/resetprop /data/adb/magisk/resetprop resetprop; do
    if command -v "$rp" >/dev/null 2>&1 || [ -x "$rp" ]; then
        "$rp" -n audio.safemedia.bypass true >/dev/null 2>&1
        "$rp" -n audio.safemedia.force false >/dev/null 2>&1
        break
    fi
done
settings put global audio_safe_volume_state 2 >/dev/null 2>&1
settings put global bt_on_boot_safety_volume 0 >/dev/null 2>&1

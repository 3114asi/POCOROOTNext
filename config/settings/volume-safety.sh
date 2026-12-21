#!/system/bin/sh
# Disable safe volume warning dialogs on boot
settings put global audio_safe_volume_state 2
settings put global bt_on_boot_safety_volume 0

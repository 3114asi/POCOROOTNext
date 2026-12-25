#!/system/bin/sh
# =============================================================================
# zz-pocoroot-ota-heal.sh — Automatic Post-OTA Settings & Cache Healer
# =============================================================================
# Runs in /data/adb/boot-completed.d/ on first boot with a new ROM fingerprint.
# =============================================================================

STATE_DIR="/data/adb/pocoroot"
FP_FILE="$STATE_DIR/last_rom_fingerprint"
LOG="$STATE_DIR/ota-heal.log"

[ -d "$STATE_DIR" ] || mkdir -p "$STATE_DIR" 2>/dev/null
CUR_FP="$(getprop ro.build.fingerprint)"
PREV_FP="$(cat "$FP_FILE" 2>/dev/null || echo "")"

[ "$CUR_FP" = "$PREV_FP" ] && exit 0

echo "[$(date '+%F %T')] Post-OTA heal: '$PREV_FP' -> '$CUR_FP'" >> "$LOG"

# 1. Clear launcher/AOD package_cache to prevent SystemUI/Resources crashes
rm -rf /data/system/package_cache/*/HyperOSLauncher* /data/system/package_cache/*/MIUIAod* /data/system/package_cache/*/MiuiHome* 2>/dev/null || true

# 2. Re-apply standard HyperOS settings
settings put global audio_safe_volume_state 2 2>/dev/null || true
settings put global bt_on_boot_safety_volume 0 2>/dev/null || true
settings put global personalized_ad_enabled 0 2>/dev/null || true
settings put global com.miui.home.setting_recommend_app 0 2>/dev/null || true
settings put system double_click_power_key turn_on_torch 2>/dev/null || true
settings put system support_double_press_mode 1 2>/dev/null || true
settings put system long_press_power_key none 2>/dev/null || true
settings put global power_button_long_press 1 2>/dev/null || true
settings put global power_button_very_long_press 0 2>/dev/null || true
settings put secure keyguard_shortcut_left '{"isOverlay":false,"isSystemDefault":false}' 2>/dev/null || true
settings put secure keyguard_shortcut_right '{"isOverlay":false,"isSystemDefault":false}' 2>/dev/null || true
settings put global stay_on_while_plugged_in 2 2>/dev/null || true
settings put system key_home_screen_search_bar 2 2>/dev/null || true
settings put secure key_home_screen_search_bar 2 2>/dev/null || true
settings put system use_control_panel 1 2>/dev/null || true
cmd device_config override privacy bg_location_check_is_enabled false 2>/dev/null || true
cmd device_config override privacy safety_center_notifications_enabled false 2>/dev/null || true

# 3. Restore HMA-OSS config RW permissions, Zygisk Next sepolicy/state, SUSFS autoload & KSU persistence
for f in /data/misc/hide_my_applist_*/config.json; do
  [ -f "$f" ] && chown system:system "$f" && chmod 666 "$f"
done
if [ -d /data/adb/modules/zygisksu ]; then
  [ -f "$STATE_DIR/zn_sepolicy.rule" ] && [ ! -s /data/adb/modules/zygisksu/sepolicy.rule ] && \
    cp -f "$STATE_DIR/zn_sepolicy.rule" /data/adb/modules/zygisksu/sepolicy.rule && chmod 644 /data/adb/modules/zygisksu/sepolicy.rule
  [ -f /data/adb/modules/zygisksu/module.prop.orig ] && grep -q '❌' /data/adb/modules/zygisksu/module.prop 2>/dev/null && \
    cp -f /data/adb/modules/zygisksu/module.prop.orig /data/adb/modules/zygisksu/module.prop
  rm -f /data/adb/zygisksu/.injecting /data/adb/zygisksu/.abort_msg /data/adb/modules/zygisksu/disable
  /data/adb/ksud module enable zygisksu >/dev/null 2>&1 || true
fi
CUR_KMI="$(sed -n 's/.*\([0-9][0-9]*\.[0-9][0-9]*\)\.[0-9][0-9]*-android\([0-9][0-9]*\).*/android\2-\1/p' /proc/version 2>/dev/null | head -n 1)"
[ -n "$CUR_KMI" ] || CUR_KMI="android15-6.6"
/data/adb/ksud susfs autoload enable --kmi "$CUR_KMI" >/dev/null 2>&1 || true
/data/adb/ksud feature save >/dev/null 2>&1 || true

# 4. Re-run post-OTA hooks and verify OTA AutoPatch worker is active
[ -x /data/adb/post-fs-data.d/zz-ib-adapt.sh ] && sh /data/adb/post-fs-data.d/zz-ib-adapt.sh >/dev/null 2>&1 || true
if [ -x /data/adb/boot-completed.d/zz-ime-nav-bar.sh ]; then
  sh /data/adb/boot-completed.d/zz-ime-nav-bar.sh >/dev/null 2>&1 || true
elif [ -x /data/adb/service.d/zz-ime-nav-bar.sh ]; then
  sh /data/adb/service.d/zz-ime-nav-bar.sh >/dev/null 2>&1 || true
fi
[ -x /data/adb/service.d/zz-kknd-clean.sh ] && sh /data/adb/service.d/zz-kknd-clean.sh >/dev/null 2>&1 || true
if [ -x /data/adb/service.d/zz-ota-autopatch.sh ]; then
  sh /data/adb/service.d/zz-ota-autopatch.sh --status >/dev/null 2>&1 || \
    sh /data/adb/service.d/zz-ota-autopatch.sh >/dev/null 2>&1 || true
fi

printf '%s\n' "$CUR_FP" > "$FP_FILE"

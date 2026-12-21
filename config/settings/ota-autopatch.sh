#!/system/bin/sh
# =============================================================================
# zz-ota-autopatch.sh — Instant Zero-Pause OTA Inactive-Slot Auto-Patcher
# =============================================================================
# Runs in background via /data/adb/service.d/.
# Detects when update_engine finishes writing an OTA to the inactive A/B slot
# (via inactive partition SHA256 change + update_engine_lazy=stopped, logcat,
# or bootctl) and immediately patches it with KernelSU-Next BEFORE reboot.
# =============================================================================

STATE_DIR="/data/adb/pocoroot"
LOG="$STATE_DIR/ota-autopatch.log"
KSUD="/data/adb/ksud"
BOOTCTL="/data/adb/ksu/bin/bootctl"

mkdir -p "$STATE_DIR" 2>/dev/null
[ -x "$KSUD" ] || exit 0

# Run polling daemon in background so service.d never blocks
(
  while [ "$(getprop sys.boot_completed)" != "1" ]; do
    sleep 5
  done

  CUR_SUFFIX="$(getprop ro.boot.slot_suffix)"
  case "$CUR_SUFFIX" in
    _a) CUR_SLOT=0; NEXT_SUFFIX="_b" ;;
    _b) CUR_SLOT=1; NEXT_SUFFIX="_a" ;;
    *)  exit 0 ;; # Non-A/B device
  esac

  PART_DEV="/dev/block/by-name/init_boot${NEXT_SUFFIX}"
  [ -e "$PART_DEV" ] || PART_DEV="/dev/block/by-name/boot${NEXT_SUFFIX}"

  get_part_hash() {
    if [ -e "$PART_DEV" ] && command -v sha256sum >/dev/null 2>&1; then
      sha256sum "$PART_DEV" 2>/dev/null | cut -d' ' -f1
    else
      echo ""
    fi
  }

  BASE_HASH_FILE="$STATE_DIR/base_hash_${NEXT_SUFFIX}"
  BASE_HASH="$(get_part_hash)"
  [ -n "$BASE_HASH" ] && printf '%s\n' "$BASE_HASH" > "$BASE_HASH_FILE"

  while true; do
    OTA_READY=0
    CUR_HASH="$(get_part_hash)"

    # 1. Primary universal check: inactive init_boot/boot hash changed AND update_engine_lazy stopped
    if [ -n "$CUR_HASH" ] && [ -n "$BASE_HASH" ] && [ "$CUR_HASH" != "$BASE_HASH" ]; then
      UE_STATE="$(getprop init.svc.update_engine_lazy 2>/dev/null)"
      if [ "$UE_STATE" != "running" ]; then
        sleep 5
        STABLE_HASH="$(get_part_hash)"
        [ "$STABLE_HASH" = "$CUR_HASH" ] && OTA_READY=1
      fi
    fi

    # 2. Secondary check via bootctl (on HIDL bootctrl devices)
    if [ "$OTA_READY" -eq 0 ] && [ -x "$BOOTCTL" ]; then
      ACTIVE_SLOT="$("$BOOTCTL" get-active-boot-slot 2>/dev/null | tr -d '\r\n')"
      if [ -n "$ACTIVE_SLOT" ] && [ "$ACTIVE_SLOT" != "$CUR_SLOT" ]; then
        OTA_READY=1
      fi
    fi

    # 3. Tertiary check via update_engine logcat
    if [ "$OTA_READY" -eq 0 ]; then
      if logcat -d -t 200 -s update_engine 2>/dev/null | grep -qE "Update successfully applied|UPDATED_NEED_REBOOT"; then
        OTA_READY=1
      fi
    fi

    if [ "$OTA_READY" -eq 1 ]; then
      HASH="${CUR_HASH:-unknown}"
      MARKER="$STATE_DIR/ota_patched_${NEXT_SUFFIX}_${HASH}"
      if [ ! -f "$MARKER" ]; then
        echo "[$(date '+%F %T')] OTA detected on inactive slot ${NEXT_SUFFIX} (hash=${HASH}). Patching immediately..." >> "$LOG"
        if "$KSUD" boot-patch --ota --flash --allow-shell >> "$LOG" 2>&1; then
          touch "$MARKER"
          NEW_HASH="$(get_part_hash)"
          [ -n "$NEW_HASH" ] && BASE_HASH="$NEW_HASH" && printf '%s\n' "$NEW_HASH" > "$BASE_HASH_FILE"
          echo "[$(date '+%F %T')] SUCCESS: Inactive slot ${NEXT_SUFFIX} patched with KernelSU-Next!" >> "$LOG"
        else
          echo "[$(date '+%F %T')] ERROR: ksud boot-patch --ota --flash failed (exit=$?)" >> "$LOG"
        fi
      fi
      sleep 120
    fi

    sleep 15
  done
) >/dev/null 2>&1 &

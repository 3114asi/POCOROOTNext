#!/system/bin/sh
# =============================================================================
# zz-ota-autopatch.sh — Instant Zero-Pause OTA Inactive-Slot Auto-Patcher
# =============================================================================
# Runs in background via /data/adb/service.d/.
# As soon as Android update_engine finishes installing an OTA to the inactive
# A/B slot (active boot slot != current running slot), this script IMMEDIATELY
# patches the inactive slot with KernelSU-Next (ksud boot-patch --ota --flash)
# BEFORE the user reboots — no pause, no manual button, no PC required.
# =============================================================================

STATE_DIR="/data/adb/pocoroot"
LOG="$STATE_DIR/ota-autopatch.log"
KSUD="/data/adb/ksud"
BOOTCTL="/data/adb/ksu/bin/bootctl"

mkdir -p "$STATE_DIR" 2>/dev/null
[ -x "$KSUD" ] || exit 0

# Run polling daemon in background so service.d never blocks
(
  # Wait for boot_completed
  while [ "$(getprop sys.boot_completed)" != "1" ]; do
    sleep 5
  done

  # Ensure bootctl is available
  if [ ! -x "$BOOTCTL" ]; then
    if command -v bootctl >/dev/null 2>&1; then
      BOOTCTL="$(command -v bootctl)"
    fi
  fi

  CUR_SUFFIX="$(getprop ro.boot.slot_suffix)"
  case "$CUR_SUFFIX" in
    _a) CUR_SLOT=0; NEXT_SUFFIX="_b" ;;
    _b) CUR_SLOT=1; NEXT_SUFFIX="_a" ;;
    *)  exit 0 ;; # Non-A/B device
  esac

  # Poll lightweight slot/OTA state every 15s (near-zero CPU)
  while true; do
    OTA_READY=0

    if [ -x "$BOOTCTL" ]; then
      ACTIVE_SLOT="$("$BOOTCTL" get-active-boot-slot 2>/dev/null | tr -d '\r\n')"
      if [ -n "$ACTIVE_SLOT" ] && [ "$ACTIVE_SLOT" != "$CUR_SLOT" ]; then
        OTA_READY=1
      fi
    fi

    # Secondary check via update_engine log/status
    if [ "$OTA_READY" -eq 0 ]; then
      if logcat -d -t 50 -s update_engine 2>/dev/null | grep -qE "Update successfully applied|UPDATED_NEED_REBOOT"; then
        OTA_READY=1
      fi
    fi

    if [ "$OTA_READY" -eq 1 ]; then
      PART_DEV="/dev/block/by-name/init_boot${NEXT_SUFFIX}"
      [ -e "$PART_DEV" ] || PART_DEV="/dev/block/by-name/boot${NEXT_SUFFIX}"

      HASH="unknown"
      if [ -e "$PART_DEV" ] && command -v sha256sum >/dev/null 2>&1; then
        HASH="$(sha256sum "$PART_DEV" 2>/dev/null | cut -d' ' -f1)"
      fi

      MARKER="$STATE_DIR/ota_patched_${NEXT_SUFFIX}_${HASH}"
      if [ ! -f "$MARKER" ]; then
        echo "[$(date '+%F %T')] OTA detected on inactive slot ${NEXT_SUFFIX} (hash=${HASH}). Patching immediately..." >> "$LOG"
        if "$KSUD" boot-patch --ota --flash >> "$LOG" 2>&1; then
          touch "$MARKER"
          echo "[$(date '+%F %T')] SUCCESS: Inactive slot ${NEXT_SUFFIX} patched with KernelSU-Next!" >> "$LOG"
        else
          echo "[$(date '+%F %T')] ERROR: ksud boot-patch --ota --flash failed (exit=$?)" >> "$LOG"
        fi
      fi
      # Sleep longer once handled so we don't re-trigger before reboot
      sleep 120
    fi

    sleep 15
  done
) >/dev/null 2>&1 &

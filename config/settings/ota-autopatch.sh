#!/system/bin/sh
# =============================================================================
# zz-ota-autopatch.sh — Universal Zero-Pause OTA Auto-Patcher (Full + Delta)
# =============================================================================
# Runs in background via /data/adb/service.d/.
# - On boot after OTA: promotes next_stock_init_boot.img -> stock_init_boot.img.
# - When an OTA starts (downloaded_rom/*.zip or update_engine_lazy=running):
#   temporarily restores stock_init_boot.img to active init_boot_<cur> (saving
#   patched_init_boot_<cur>.img) so BOTH Full and Incremental (Delta) OTAs pass
#   update_engine's SOURCE_COPY SHA256 check.
# - When OTA finishes on inactive slot: saves new stock init_boot for future
#   deltas, patches inactive slot with KernelSU-Next BEFORE reboot, and restores
#   patched_init_boot_<cur>.img to active slot (or on OTA cancel/failure).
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

  CUR_DEV="/dev/block/by-name/init_boot${CUR_SUFFIX}"
  [ -e "$CUR_DEV" ] || CUR_DEV="/dev/block/by-name/boot${CUR_SUFFIX}"

  PART_DEV="/dev/block/by-name/init_boot${NEXT_SUFFIX}"
  [ -e "$PART_DEV" ] || PART_DEV="/dev/block/by-name/boot${NEXT_SUFFIX}"

  get_part_hash() {
    if [ -e "$1" ] && command -v sha256sum >/dev/null 2>&1; then
      sha256sum "$1" 2>/dev/null | cut -d' ' -f1
    else
      echo ""
    fi
  }

  CUR_FP="$(getprop ro.build.fingerprint 2>/dev/null)"
  STOCK_IMG="$STATE_DIR/stock_init_boot.img"
  STOCK_FP="$STATE_DIR/stock_init_boot.fp"
  NEXT_STOCK_IMG="$STATE_DIR/next_stock_init_boot.img"
  PATCHED_BACKUP="$STATE_DIR/patched_init_boot${CUR_SUFFIX}.img"
  SWAPPED_FLAG="$STATE_DIR/swapped_active_to_stock${CUR_SUFFIX}"

  # Promote saved inactive-slot stock image after reboot into new OS
  if [ -f "$NEXT_STOCK_IMG" ] && [ -n "$CUR_FP" ]; then
    OLD_FP="$(cat "$STOCK_FP" 2>/dev/null)"
    if [ "$OLD_FP" != "$CUR_FP" ]; then
      mv -f "$NEXT_STOCK_IMG" "$STOCK_IMG"
      printf '%s\n' "$CUR_FP" > "$STOCK_FP"
      echo "[$(date '+%F %T')] Promoted stock_init_boot.img for $CUR_FP" >> "$LOG"
    else
      rm -f "$NEXT_STOCK_IMG"
    fi
  fi

  # Safety recovery: if a previous run swapped active slot to stock and crashed, restore patched backup
  if [ -f "$SWAPPED_FLAG" ] && [ -f "$PATCHED_BACKUP" ] && [ -e "$CUR_DEV" ]; then
    dd if="$PATCHED_BACKUP" of="$CUR_DEV" bs=4096 >/dev/null 2>&1 && sync
    rm -f "$SWAPPED_FLAG"
    echo "[$(date '+%F %T')] Recovered active ${CUR_SUFFIX} from patched backup." >> "$LOG"
  fi

  BASE_HASH_FILE="$STATE_DIR/base_hash_${NEXT_SUFFIX}"
  BASE_HASH="$(get_part_hash "$PART_DEV")"
  [ -n "$BASE_HASH" ] && printf '%s\n' "$BASE_HASH" > "$BASE_HASH_FILE"

  restore_active_patched() {
    if [ -f "$SWAPPED_FLAG" ] && [ -f "$PATCHED_BACKUP" ] && [ -e "$CUR_DEV" ]; then
      if dd if="$PATCHED_BACKUP" of="$CUR_DEV" bs=4096 >/dev/null 2>&1; then
        sync
        rm -f "$SWAPPED_FLAG"
        echo "[$(date '+%F %T')] Restored patched ${CUR_SUFFIX} after OTA cycle." >> "$LOG"
      fi
    fi
  }

  prepare_active_stock_for_delta() {
    [ -f "$SWAPPED_FLAG" ] && return 0
    [ -f "$STOCK_IMG" ] || return 0
    [ "$(cat "$STOCK_FP" 2>/dev/null)" = "$CUR_FP" ] || return 0
    [ -e "$CUR_DEV" ] || return 0

    if dd if="$CUR_DEV" of="$PATCHED_BACKUP" bs=4096 >/dev/null 2>&1; then
      if dd if="$STOCK_IMG" of="$CUR_DEV" bs=4096 >/dev/null 2>&1; then
        sync
        touch "$SWAPPED_FLAG"
        echo "[$(date '+%F %T')] Temporarily staged stock_init_boot on ${CUR_SUFFIX} for Delta/Full OTA." >> "$LOG"
      fi
    fi
  }

  while true; do
    OTA_READY=0
    UE_STATE="$(getprop init.svc.update_engine_lazy 2>/dev/null)"
    HAS_DL_ZIP=0
    for _z in /storage/emulated/0/Download/downloaded_rom/*.zip /data/ota_package/*.zip; do
      [ -e "$_z" ] && HAS_DL_ZIP=1 && break
    done

    # Stage stock init_boot on active slot while OTA is downloading/running so Delta OTAs pass SHA256
    if [ "$UE_STATE" = "running" ] || [ "$HAS_DL_ZIP" -eq 1 ]; then
      prepare_active_stock_for_delta
    fi

    CUR_HASH="$(get_part_hash "$PART_DEV")"

    # 1. Primary universal check: inactive init_boot/boot hash changed AND update_engine_lazy stopped
    if [ -n "$CUR_HASH" ] && [ -n "$BASE_HASH" ] && [ "$CUR_HASH" != "$BASE_HASH" ]; then
      if [ "$UE_STATE" != "running" ]; then
        sleep 5
        STABLE_HASH="$(get_part_hash "$PART_DEV")"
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
        # Save the new OS stock init_boot before patching so future Delta OTAs work too
        [ -e "$PART_DEV" ] && dd if="$PART_DEV" of="$NEXT_STOCK_IMG" bs=4096 >/dev/null 2>&1 && sync
        echo "[$(date '+%F %T')] OTA detected on inactive slot ${NEXT_SUFFIX} (hash=${HASH}). Patching immediately..." >> "$LOG"
        if "$KSUD" boot-patch --ota --flash --allow-shell >> "$LOG" 2>&1; then
          touch "$MARKER"
          NEW_HASH="$(get_part_hash "$PART_DEV")"
          [ -n "$NEW_HASH" ] && BASE_HASH="$NEW_HASH" && printf '%s\n' "$NEW_HASH" > "$BASE_HASH_FILE"
          echo "[$(date '+%F %T')] SUCCESS: Inactive slot ${NEXT_SUFFIX} patched with KernelSU-Next!" >> "$LOG"
        else
          echo "[$(date '+%F %T')] ERROR: ksud boot-patch --ota --flash failed (exit=$?)" >> "$LOG"
        fi
      fi
      restore_active_patched
      sleep 120
    elif [ -f "$SWAPPED_FLAG" ] && [ "$UE_STATE" != "running" ] && [ "$HAS_DL_ZIP" -eq 0 ]; then
      # OTA finished/failed/cancelled without changing inactive slot -> restore patched active slot
      restore_active_patched
    fi

    if [ "$UE_STATE" = "running" ] || [ "$HAS_DL_ZIP" -eq 1 ]; then
      sleep 3
    else
      sleep 15
    fi
  done
) >/dev/null 2>&1 &

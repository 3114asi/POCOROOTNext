#!/system/bin/sh
# =============================================================================
# zz-ota-autopatch.sh — Universal Zero-Pause OTA Auto-Patcher (Full + Delta)
# =============================================================================
# Supports ALL POCO A/B devices (init_boot on Android 13+ GKI and boot on
# legacy GKI 2.0 devices) across HyperOS 2/3/4:
#   - Never swaps active slot during post-boot CleanupPreviousUpdateAction or
#     for idle OTA ZIPs sitting in Download/downloaded_rom/.
#   - Uses WAL-flagged temporary stock staging on active slot during active
#     Full/Delta ApplyPayload so update_engine SHA-256 checks pass.
#   - Detects completion via AOSP update-completed-on-boot-id AND live
#     update_engine logs in /data/misc/update_engine_log/ (plus update_log/).
#   - Patches inactive slot off-partition with dynamic KMI from boot<inactive>,
#     --allow-shell, --force-feature su_compat=1/shell_su_adb_only=0, output
#     sanity validation, and readback SHA-256 verification.
#   - Tracks next_stock_init_boot.slot for same-fingerprint promotion and
#     purges any poisoned stock image containing kernelsu.ko.
# =============================================================================

DIR=/data/adb/pocoroot
SELF=/data/adb/service.d/zz-ota-autopatch.sh
BB=/data/adb/ksu/bin/busybox
if [ ! -x "$BB" ]; then
    if command -v busybox >/dev/null 2>&1; then
        BB="$(command -v busybox)"
    else
        BB=""
    fi
fi
FLOCK_BIN=/system/bin/flock
[ -x "$FLOCK_BIN" ] || FLOCK_BIN=flock
KSUD=/data/adb/ksud
LOG="$DIR/ota-autopatch.log"
STATE="$DIR/ota_autopatch.state"
PID="$DIR/ota_autopatch.pid"
BEAT=/dev/pocoroot-ota-watch.health
UE_LOG_BASE=/data/misc/update_engine_log
UE_PREFS_DIR=/data/misc/update_engine/prefs
BOOT_ID_FILE=/proc/sys/kernel/random/boot_id
PROC_STAT_FILE=/proc/stat
umask 077
[ -d "$DIR" ] || mkdir -p "$DIR" 2>/dev/null || exit 1
cd "$DIR" || exit 1

log() { echo "[$(date '+%F %T')] $*" >> "$LOG"; }
save() { printf '%s\n' "$2" > "$1.tmp" && mv -f "$1.tmp" "$1" || exit 1; }

bb_strings() {
    if [ -n "$BB" ]; then "$BB" strings -n 18 "$@"; else strings -n 18 "$@"; fi
}
bb_grep_qa() {
    if [ -n "$BB" ]; then "$BB" grep -qa "$@"; else grep -qa "$@"; fi
}
bb_grep_m1() {
    if [ -n "$BB" ]; then "$BB" grep -m 1 "$@"; else grep -m 1 "$@"; fi
}
bb_od_hex() {
    if [ -n "$BB" ]; then "$BB" od -An -tx1 "$@"; else od -An -tx1 "$@"; fi
}
bb_zcat() {
    if [ -n "$BB" ]; then "$BB" zcat "$@"; else zcat "$@"; fi
}
bb_sleep() {
    if [ -n "$BB" ]; then "$BB" sleep "$@"; else sleep "$@"; fi
}

status() {
    read -r pid < "$PID" || return 1
    case "$pid" in ''|*[!0-9]*) return 1 ;; esac
    inode=$(stat -c %i "$DIR/ota_autopatch.lock") || return 1
    grep -qsE "^lock:.*FLOCK.*WRITE.*:${inode} " "/proc/$pid"/fdinfo/* || return 1
    tr '\000' '\n' < "/proc/$pid/cmdline" | grep -Fxq "$SELF" || return 1
    read -r owner stamp slot result < "$BEAT" || return 1
    [ "$owner" = "$pid" ] || return 1
    age=$(($(date +%s) - stamp))
    echo "OTA AutoPatch pid=$pid slot=$slot age=${age}s status=$result"
    [ "$age" -ge 0 ] && [ "$age" -lt 180 ] && [ "$result" != error ]
}

case "${1:-}" in
    --status)
        status || { echo "OTA AutoPatch: not running, stale heartbeat, or error" >&2; exit 1; }
        exit 0
        ;;
    --worker|--patch-now)
        MODE="$1"
        ;;
    '')
        (
            while [ "$(getprop sys.boot_completed)" != "1" ]; do
                sleep 1
            done
            if [ -n "$BB" ]; then
                exec "$BB" sh "$SELF" --worker
            else
                exec sh "$SELF" --worker
            fi
        ) </dev/null >>"$LOG" 2>&1 &
        exit 0
        ;;
    *)
        exit 2
        ;;
esac

if [ "$MODE" = "--patch-now" ]; then
    REQ="$DIR/patch_now.req"
    RES="$DIR/patch_now.res"
    if exec 9>"$DIR/ota_autopatch.lock" 2>/dev/null && "$FLOCK_BIN" -n 9 2>/dev/null; then
        :
    else
        rm -f "$RES"
        printf '%s\n' "$(date +%s)" > "$REQ.tmp" && mv -f "$REQ.tmp" "$REQ"
        _w=0
        while [ "$_w" -lt 120 ]; do
            if [ -s "$RES" ]; then
                _msg="$(cat "$RES")"
                rm -f "$RES"
                echo "$_msg"
                case "$_msg" in
                    OK*|ALREADY_PATCHED*) exit 0 ;;
                    *) exit 1 ;;
                esac
            fi
            bb_sleep 0.25
            _w=$((_w + 1))
        done
        rm -f "$REQ"
        echo "ERROR: timeout waiting for OTA AutoPatch worker" >&2
        exit 1
    fi
else
    exec 9>"$DIR/ota_autopatch.lock" || exit 1
    "$FLOCK_BIN" -n 9 || exit 0
    renice -n -10 $$ 2>/dev/null || true
fi

cur_slot="$(getprop ro.boot.slot_suffix)"
case "$cur_slot" in
    _a) slot=_b ;;
    _b) slot=_a ;;
    *) log "non-A/B or unknown active slot: '$cur_slot'"; exit 0 ;;
esac

cur_dev="/dev/block/by-name/init_boot$cur_slot"
[ -e "$cur_dev" ] || cur_dev="/dev/block/by-name/boot$cur_slot"
dev="/dev/block/by-name/init_boot$slot"
[ -e "$dev" ] || dev="/dev/block/by-name/boot$slot"
target_boot="/dev/block/by-name/boot$slot"

CUR_FP="$(getprop ro.build.fingerprint 2>/dev/null || echo "")"
CUR_BOOT_ID="$(tr -d ' \r\n' < "$BOOT_ID_FILE" 2>/dev/null || echo "")"
BOOT_TS="$(awk '/^btime /{print $2; exit}' "$PROC_STAT_FILE" 2>/dev/null || echo "")"
case "$BOOT_TS" in ''|*[!0-9]*) BOOT_TS=$(($(date +%s) - 600)) ;; esac

STOCK_IMG="$DIR/stock_init_boot.img"
STOCK_FP="$DIR/stock_init_boot.fp"
NEXT_STOCK_IMG="$DIR/next_stock_init_boot.img"
NEXT_STOCK_SLOT="$DIR/next_stock_init_boot.slot"
PATCHED_BACKUP="$DIR/patched_init_boot${cur_slot}.img"
SWAPPED_FLAG="$DIR/swapped_active_to_stock${cur_slot}"
WORK="$DIR/patch_work"
REQ="$DIR/patch_now.req"
RES="$DIR/patch_now.res"

file_size() {
    stat -c %s "$1" 2>/dev/null || wc -c < "$1" 2>/dev/null | tr -d ' \r\n'
}

part_size() {
    if [ -b "$1" ] && command -v blockdev >/dev/null 2>&1; then
        blockdev --getsize64 "$1" 2>/dev/null
    else
        file_size "$1"
    fi
}

digest() {
    line=$(sha256sum "$1") || return 1
    hash=${line%% *}
    [ "${#hash}" -eq 64 ] || return 1
    echo "$hash"
}

has_boot_magic() {
    [ "$(dd if="$1" bs=8 count=1 2>/dev/null)" = "ANDROID!" ]
}

has_ksu_marker() {
    bb_grep_qa 'kernelsu\.ko' "$1" 2>/dev/null
}

health() {
    [ "$MODE" = "--worker" ] && save "$BEAT" "$$ $(date +%s) $slot $1"
}

idle() {
    [ "$(getprop init.svc.update_engine_lazy)" = stopped ] || return 1
    case "$(getprop init.svc.update_engine_resident)" in ''|stopped) return 0 ;; *) return 1 ;; esac
}

str_gt() {
    [ "$(printf '%s\n%s\n' "$1" "$2" | sort | tail -n 1)" = "$1" ] && [ "$1" != "$2" ]
}

find_latest_ue_log() {
    best=""
    best_mt=0
    best_bn=""
    for _f in "$UE_LOG_BASE"/update_engine.* "$UE_LOG_BASE"/update_log/update_engine.*; do
        [ -f "$_f" ] || continue
        _mt=$(stat -c %Y "$_f" 2>/dev/null || echo 0)
        case "$_mt" in ''|*[!0-9]*) _mt=0 ;; esac
        [ "$_mt" -ge "$BOOT_TS" ] || continue
        _bn=${_f##*/}
        if [ -z "$best" ] || [ "$_mt" -gt "$best_mt" ] || { [ "$_mt" -eq "$best_mt" ] && str_gt "$_bn" "$best_bn"; }; then
            best="$_f"
            best_mt="$_mt"
            best_bn="$_bn"
        fi
    done
    [ -n "$best" ] || return 1
    echo "$best"
}

last_ue_event() {
    grep -E 'Starting a new update|Using this install plan:|starting DownloadAction|Aborting processing due to failure|finished last action .* with code ErrorCode::|Update successfully applied, waiting to reboot\.' "$1" 2>/dev/null | tail -n 1
}

is_cleanup_only() {
    idle && return 1
    _log=$(find_latest_ue_log 2>/dev/null) || return 1
    grep -qsE 'CleanupSuccessfulUpdate\(\)|Scheduling CleanupPreviousUpdateAction' "$_log" || return 1
    ! grep -qsE 'Starting a new update|Using this install plan:|starting DownloadAction|Applying [0-9]+ operations|VerifyPayload|verifyPayload' "$_log"
}

DONE_SIG=""
apply_done() {
    DONE_SIG=""
    _log=$(find_latest_ue_log 2>/dev/null || echo "")
    if [ -r "$UE_PREFS_DIR/update-completed-on-boot-id" ] && [ -n "$CUR_BOOT_ID" ]; then
        _bid="$(tr -d ' \r\n' < "$UE_PREFS_DIR/update-completed-on-boot-id" 2>/dev/null || echo "")"
        if [ "$_bid" = "$CUR_BOOT_ID" ]; then
            if [ -n "$_log" ]; then
                _cnt=$(grep -cE 'Update successfully applied, waiting to reboot\.|finished last action PostinstallRunnerAction with code ErrorCode::kSuccess' "$_log" 2>/dev/null || true)
                [ -n "$_cnt" ] || _cnt=1
                DONE_SIG="bootid:${CUR_BOOT_ID}:${_log##*/}:${_cnt}"
            else
                DONE_SIG="bootid:${CUR_BOOT_ID}"
            fi
            return 0
        fi
    fi
    [ -n "$_log" ] || return 1
    _last="$(last_ue_event "$_log" || true)"
    case "$_last" in
        *'Update successfully applied, waiting to reboot.'*|*'finished last action PostinstallRunnerAction with code ErrorCode::kSuccess'*)
            _cnt=$(grep -cE 'Update successfully applied, waiting to reboot\.|finished last action PostinstallRunnerAction with code ErrorCode::kSuccess' "$_log" 2>/dev/null || true)
            [ -n "$_cnt" ] || _cnt=1
            DONE_SIG="log:${_log##*/}:${_cnt}"
            return 0
            ;;
    esac
    return 1
}

apply_aborted() {
    _log=$(find_latest_ue_log 2>/dev/null) || return 1
    _last="$(last_ue_event "$_log" || true)"
    case "$_last" in
        *'Aborting processing due to failure'*)
            return 0
            ;;
        *'finished last action PostinstallRunnerAction with code ErrorCode::kSuccess'*)
            return 1
            ;;
        *'finished last action CleanupPreviousUpdateAction'*)
            return 1
            ;;
        *'finished last action '*)
            return 0
            ;;
    esac
    return 1
}

engine_ready() {
    idle && return 0
    apply_done
}

parse_kmi_from_line() {
    sed -n 's/.*\([0-9][0-9]*\.[0-9][0-9]*\)\.[0-9][0-9]*-android\([0-9][0-9]*\).*/android\2-\1/p' | head -n 1
}

detect_target_kmi() {
    _kmi=""
    if [ -e "$target_boot" ]; then
        _line="$(dd if="$target_boot" bs=1048576 count=40 2>/dev/null | bb_strings 2>/dev/null | bb_grep_m1 'Linux version ' || true)"
        if [ -n "$_line" ]; then
            _kmi="$(printf '%s\n' "$_line" | parse_kmi_from_line)"
        fi
        if [ -z "$_kmi" ]; then
            _magic="$(dd if="$target_boot" bs=1 skip=4096 count=2 2>/dev/null | bb_od_hex 2>/dev/null | tr -d ' \n' || true)"
            if [ "$_magic" = "1f8b" ]; then
                _line="$(dd if="$target_boot" bs=4096 skip=1 count=10240 2>/dev/null | bb_zcat 2>/dev/null | bb_strings 2>/dev/null | bb_grep_m1 'Linux version ' || true)"
                if [ -n "$_line" ]; then
                    _kmi="$(printf '%s\n' "$_line" | parse_kmi_from_line)"
                fi
            fi
        fi
    fi
    if [ -z "$_kmi" ] && [ -r /proc/version ]; then
        _kmi="$(parse_kmi_from_line < /proc/version)"
    fi
    if [ -z "$_kmi" ]; then
        _kmi="$(uname -r 2>/dev/null | parse_kmi_from_line)"
    fi
    [ -n "$_kmi" ] || _kmi="android15-6.6"
    echo "$_kmi"
}

prepare_active_stock_for_delta() {
    [ -f "$SWAPPED_FLAG" ] && return 0
    [ -s "$STOCK_IMG" ] || return 0
    if has_ksu_marker "$STOCK_IMG"; then
        rm -f "$STOCK_IMG" "$STOCK_FP"
        log "purged poisoned stock_init_boot.img during prepare"
        return 0
    fi
    [ -n "$CUR_FP" ] && [ "$(cat "$STOCK_FP" 2>/dev/null)" = "$CUR_FP" ] || return 0
    [ -e "$cur_dev" ] || return 0

    cur_sha=$(digest "$cur_dev") || return 0
    stock_sha=$(digest "$STOCK_IMG") || return 0
    if [ "$cur_sha" = "$stock_sha" ]; then
        if [ -s "$PATCHED_BACKUP" ]; then
            bak_sha=$(digest "$PATCHED_BACKUP" 2>/dev/null || echo "")
            if [ -n "$bak_sha" ] && [ "$bak_sha" != "$stock_sha" ]; then
                save "$SWAPPED_FLAG" "$bak_sha"
                sync
            fi
        fi
        return 0
    fi

    if has_boot_magic "$cur_dev"; then
        has_boot_magic "$STOCK_IMG" || { log "ERROR stock_init_boot.img bad magic"; return 1; }
        [ "$(file_size "$STOCK_IMG")" = "$(part_size "$cur_dev")" ] || { log "ERROR stock_init_boot.img size mismatch"; return 1; }
    fi

    dd if="$cur_dev" of="$PATCHED_BACKUP.tmp" bs=4096 >/dev/null 2>&1 || { rm -f "$PATCHED_BACKUP.tmp"; return 1; }
    bak_tmp_sha=$(digest "$PATCHED_BACKUP.tmp") || { rm -f "$PATCHED_BACKUP.tmp"; return 1; }
    [ "$bak_tmp_sha" = "$cur_sha" ] || { rm -f "$PATCHED_BACKUP.tmp"; log "ERROR backup hash mismatch on $cur_slot"; return 1; }
    mv -f "$PATCHED_BACKUP.tmp" "$PATCHED_BACKUP" || return 1
    chmod 600 "$PATCHED_BACKUP" 2>/dev/null || true
    sync

    # Write-ahead flag BEFORE modifying active partition
    save "$SWAPPED_FLAG" "$cur_sha"
    sync

    if dd if="$STOCK_IMG" of="$cur_dev" bs=4096 >/dev/null 2>&1; then
        sync
        staged_sha=$(digest "$cur_dev" 2>/dev/null || echo "")
        if [ "$staged_sha" = "$stock_sha" ]; then
            log "staged stock_init_boot on active $cur_slot for Delta/Full OTA"
            return 0
        fi
        log "ERROR staged stock readback mismatch on $cur_slot - rolling back"
    else
        log "ERROR staging stock on active $cur_slot - rolling back"
    fi
    if dd if="$PATCHED_BACKUP" of="$cur_dev" bs=4096 >/dev/null 2>&1; then
        sync
        if [ "$(digest "$cur_dev" 2>/dev/null || echo "")" = "$cur_sha" ]; then
            rm -f "$SWAPPED_FLAG"
        fi
    fi
    return 1
}

restore_active_patched() {
    [ -f "$SWAPPED_FLAG" ] || return 0
    [ -s "$PATCHED_BACKUP" ] && [ -e "$cur_dev" ] || { log "ERROR missing patched backup for $cur_slot"; return 1; }
    exp_sha=$(digest "$PATCHED_BACKUP") || return 1
    now_sha=$(digest "$cur_dev" 2>/dev/null || echo "")
    if [ "$now_sha" != "$exp_sha" ]; then
        dd if="$PATCHED_BACKUP" of="$cur_dev" bs=4096 >/dev/null 2>&1 || return 1
        sync
        now_sha=$(digest "$cur_dev" 2>/dev/null || echo "")
        [ "$now_sha" = "$exp_sha" ] || { log "ERROR restore readback mismatch on $cur_slot"; return 1; }
    fi
    rm -f "$SWAPPED_FLAG"
    log "restored patched $cur_slot after OTA cycle"
    return 0
}

read_state() {
    last_slot=''
    last_sha=''
    flag=''
    last_patched_sha='-'
    last_done_sig='-'
    if [ -s "$STATE" ]; then
        read -r last_slot last_sha flag last_patched_sha last_done_sig < "$STATE" || return 1
    fi
    [ -n "$last_patched_sha" ] || last_patched_sha='-'
    [ -n "$last_done_sig" ] || last_done_sig='-'
    case "$last_sha" in *[!0-9a-f]*) last_sha="" ;; esac
    return 0
}

patch_inactive_slot() {
    _in_sha="$1"
    _done_sig="${2:--}"
    [ -n "$_done_sig" ] || _done_sig='-'
    _saved_patched="${last_patched_sha:--}"

    rm -rf "$WORK"
    mkdir -p "$WORK" || { restore_active_patched || true; health error; return 1; }
    if ! dd if="$dev" of="$WORK/in.img" bs=4096 >/dev/null 2>&1; then
        rm -rf "$WORK"
        log "ERROR reading $dev"
        restore_active_patched || true
        health error
        return 1
    fi
    _copy_sha=$(digest "$WORK/in.img") || { rm -rf "$WORK"; restore_active_patched || true; health error; return 1; }
    if [ "$_copy_sha" != "$_in_sha" ]; then
        rm -rf "$WORK"
        log "ERROR unstable read $dev"
        health waiting
        return 2
    fi

    save "$STATE" "$slot $_in_sha error $_saved_patched $_done_sig"

    _kmi="$(detect_target_kmi)"
    log "patching $dev kmi=$_kmi sha=$_in_sha"
    if ! "$KSUD" boot-patch -b "$WORK/in.img" -o "$WORK" --out-name out.img --allow-shell --force-feature su_compat=1 --force-feature shell_su_adb_only=0 --kmi "$_kmi" >>"$LOG" 2>&1; then
        rm -rf "$WORK"
        log "ERROR boot-patch $dev kmi=$_kmi"
        restore_active_patched || true
        health error
        return 1
    fi

    if [ ! -s "$WORK/out.img" ]; then
        rm -rf "$WORK"
        log "ERROR empty patched output for $dev"
        restore_active_patched || true
        health error
        return 1
    fi
    _in_sz="$(file_size "$WORK/in.img")"
    _out_sz="$(file_size "$WORK/out.img")"
    if [ "$_out_sz" != "$_in_sz" ]; then
        rm -rf "$WORK"
        log "ERROR patched size mismatch ($_out_sz != $_in_sz) for $dev"
        restore_active_patched || true
        health error
        return 1
    fi
    _out_sha=$(digest "$WORK/out.img") || { rm -rf "$WORK"; restore_active_patched || true; health error; return 1; }
    if [ "$_out_sha" = "$_in_sha" ]; then
        rm -rf "$WORK"
        log "ERROR boot-patch produced unchanged image for $dev"
        restore_active_patched || true
        health error
        return 1
    fi
    if has_boot_magic "$WORK/in.img"; then
        if ! has_boot_magic "$WORK/out.img" || ! has_ksu_marker "$WORK/out.img"; then
            rm -rf "$WORK"
            log "ERROR patched output failed magic/kernelsu validation for $dev"
            restore_active_patched || true
            health error
            return 1
        fi
    fi

    if ! dd if="$WORK/out.img" of="$dev" bs=4096 >/dev/null 2>&1; then
        rm -rf "$WORK"
        log "ERROR writing patched image to $dev"
        restore_active_patched || true
        health error
        return 1
    fi
    sync
    _flashed_sha=$(digest "$dev") || { rm -rf "$WORK"; restore_active_patched || true; health error; return 1; }
    if [ "$_flashed_sha" != "$_out_sha" ]; then
        rm -rf "$WORK"
        log "ERROR readback sha mismatch on $dev ($_flashed_sha != $_out_sha)"
        restore_active_patched || true
        health error
        return 1
    fi

    if ! has_ksu_marker "$WORK/in.img"; then
        mv -f "$WORK/in.img" "$NEXT_STOCK_IMG"
        chmod 600 "$NEXT_STOCK_IMG" 2>/dev/null || true
        printf '%s\n' "$slot" > "$NEXT_STOCK_SLOT"
        sync
    fi
    rm -rf "$WORK"

    save "$STATE" "$slot $_flashed_sha ok $_flashed_sha $_done_sig"
    log "patched $dev kmi=$_kmi sha=$_flashed_sha"
    restore_active_patched || { health error; return 1; }
    return 0
}

handle_patch_now() {
    if ! read_state; then
        echo "ERROR: cannot read state"
        return 1
    fi
    _cur_in=$(digest "$dev") || { echo "ERROR: cannot hash $dev"; return 1; }
    if has_ksu_marker "$dev"; then
        save "$STATE" "$slot $_cur_in ok $_cur_in ${last_done_sig:--}"
        restore_active_patched || true
        echo "ALREADY_PATCHED $dev sha=$_cur_in"
        return 0
    fi
    _sig='-'
    if apply_done; then
        _sig="${DONE_SIG:--}"
    fi
    if patch_inactive_slot "$_cur_in" "$_sig"; then
        _new_sha=$(digest "$dev" 2>/dev/null || echo "")
        echo "OK patched $dev sha=$_new_sha"
        return 0
    fi
    echo "ERROR: failed to patch $dev"
    return 1
}

# Purge poisoned stock & promote saved inactive-slot stock image after reboot
if [ -f "$STOCK_IMG" ] && has_ksu_marker "$STOCK_IMG"; then
    rm -f "$STOCK_IMG" "$STOCK_FP"
    log "purged poisoned stock_init_boot.img"
fi

OLD_FP="$(cat "$STOCK_FP" 2>/dev/null || echo "")"
if [ -s "$NEXT_STOCK_IMG" ]; then
    if has_ksu_marker "$NEXT_STOCK_IMG"; then
        rm -f "$NEXT_STOCK_IMG" "$NEXT_STOCK_SLOT"
        log "purged poisoned next_stock_init_boot.img"
    else
        next_slot="$(cat "$NEXT_STOCK_SLOT" 2>/dev/null || echo "")"
        if { [ -n "$next_slot" ] && [ "$next_slot" = "$cur_slot" ]; } || \
           { [ -z "$next_slot" ] && [ -n "$CUR_FP" ] && [ "$OLD_FP" != "$CUR_FP" ]; }; then
            mv -f "$NEXT_STOCK_IMG" "$STOCK_IMG"
            rm -f "$NEXT_STOCK_SLOT"
            chmod 600 "$STOCK_IMG" 2>/dev/null || true
            [ -n "$CUR_FP" ] && printf '%s\n' "$CUR_FP" > "$STOCK_FP"
            log "promoted stock_init_boot.img for ${CUR_FP:-$cur_slot}"
        elif [ -n "$CUR_FP" ] && [ "$OLD_FP" = "$CUR_FP" ]; then
            rm -f "$NEXT_STOCK_IMG" "$NEXT_STOCK_SLOT"
        fi
    fi
elif [ -n "$CUR_FP" ] && [ -n "$OLD_FP" ] && [ "$OLD_FP" != "$CUR_FP" ] && [ -f "$STOCK_IMG" ]; then
    rm -f "$STOCK_IMG" "$STOCK_FP"
    log "cleared stale stock_init_boot.img for $OLD_FP (current=$CUR_FP)"
fi

# Safety recovery if a previous run swapped active slot to stock and crashed
if [ -f "$SWAPPED_FLAG" ] && [ -s "$PATCHED_BACKUP" ] && [ -e "$cur_dev" ]; then
    _exp_bak=$(digest "$PATCHED_BACKUP" 2>/dev/null || echo "")
    if [ -n "$_exp_bak" ]; then
        _now_act=$(digest "$cur_dev" 2>/dev/null || echo "")
        if [ "$_now_act" != "$_exp_bak" ]; then
            dd if="$PATCHED_BACKUP" of="$cur_dev" bs=4096 >/dev/null 2>&1 && sync
        fi
        if [ "$(digest "$cur_dev" 2>/dev/null || echo "")" = "$_exp_bak" ]; then
            rm -f "$SWAPPED_FLAG"
            log "recovered active $cur_slot from patched backup"
        fi
    fi
fi

if [ "$MODE" = "--patch-now" ]; then
    handle_patch_now
    exit $?
fi

cleanup_on_exit() {
    if [ -f "$SWAPPED_FLAG" ]; then
        if { idle || apply_aborted || [ -n "$(getprop sys.powerctl 2>/dev/null || echo "")" ]; } && ! apply_done; then
            restore_active_patched || true
        fi
    fi
    rm -f "$PID" "$BEAT"
}
trap cleanup_on_exit EXIT
trap 'exit 0' TERM INT
save "$PID" "$$"

log "start pid=$$ active=$cur_slot inactive=$slot dev=$dev boot_id=${CUR_BOOT_ID:-unknown} boot_ts=$BOOT_TS"

check_slot() {
    if [ -f "$REQ" ]; then
        rm -f "$REQ"
        _res_msg="$(handle_patch_now)"
        save "$RES" "$_res_msg"
        case "$_res_msg" in
            OK*|ALREADY_PATCHED*) health ok ;;
            *) health error ;;
        esac
        return
    fi

    is_idle=0
    idle && is_idle=1
    done_now=0
    apply_done && done_now=1
    aborted_now=0
    [ "$done_now" -eq 0 ] && apply_aborted && aborted_now=1
    cleanup_only=0
    [ "$is_idle" -eq 0 ] && [ "$done_now" -eq 0 ] && is_cleanup_only && cleanup_only=1

    # Stage stock on active slot ONLY during active ApplyPayload (never on cleanup or idle ZIP).
    if [ "$is_idle" -eq 0 ] && [ "$done_now" -eq 0 ] && [ "$aborted_now" -eq 0 ] && [ "$cleanup_only" -eq 0 ]; then
        prepare_active_stock_for_delta || true
        health waiting
        return
    fi

    if [ "$aborted_now" -eq 1 ]; then
        restore_active_patched || { health error; return; }
    fi

    sha=$(digest "$dev") || { health error; return; }
    read_state || { health error; return; }

    if [ "$last_slot" != "$slot" ] || [ "${#last_sha}" -ne 64 ]; then
        save "$STATE" "$slot $sha ok $last_patched_sha $last_done_sig"
        log "baseline $slot sha=$sha"
        if [ "$done_now" -eq 1 ] && [ -n "$DONE_SIG" ] && [ "$DONE_SIG" != "$last_done_sig" ] && \
           [ "$sha" != "$last_patched_sha" ] && ! has_ksu_marker "$dev"; then
            log "ota completed with baseline hash $dev sig=$DONE_SIG"
            patch_inactive_slot "$sha" "$DONE_SIG" || return
            health ok
            return
        fi
        if [ "$is_idle" -eq 1 ] || [ "$aborted_now" -eq 1 ] || [ "$cleanup_only" -eq 1 ]; then
            restore_active_patched || { health error; return; }
        fi
        health ok
        return
    fi

    if [ "$flag" = error ] && [ "$last_sha" = "$sha" ]; then
        if [ "$done_now" -eq 1 ] && [ -n "$DONE_SIG" ] && [ "$DONE_SIG" != "$last_done_sig" ] && \
           ! has_ksu_marker "$dev"; then
            log "new ota completion detected after prior error $dev sig=$DONE_SIG"
            patch_inactive_slot "$sha" "$DONE_SIG" || return
            health ok
            return
        fi
        restore_active_patched || true
        health error
        return
    fi

    if [ "$last_sha" != "$sha" ]; then
        if [ "$done_now" -eq 0 ]; then
            bb_sleep 0.25 9>&-
            if ! engine_ready || [ "$(digest "$dev" 2>/dev/null || echo "")" != "$sha" ] || ! engine_ready; then
                health waiting
                return
            fi
        fi
        log "change detected $dev"
        patch_inactive_slot "$sha" "${DONE_SIG:--}" || return
        health ok
        return
    fi

    if [ "$done_now" -eq 1 ] && [ -n "$DONE_SIG" ] && [ "$DONE_SIG" != "$last_done_sig" ]; then
        if [ "$sha" != "$last_patched_sha" ] && ! has_ksu_marker "$dev"; then
            log "unchanged-hash ota detected $dev sig=$DONE_SIG"
            patch_inactive_slot "$sha" "$DONE_SIG" || return
            health ok
            return
        fi
        save "$STATE" "$slot $sha ok $last_patched_sha $DONE_SIG"
    fi

    if [ "$is_idle" -eq 1 ] || [ "$done_now" -eq 1 ] || [ "$aborted_now" -eq 1 ] || [ "$cleanup_only" -eq 1 ]; then
        restore_active_patched || { health error; return; }
    fi
    health ok
}

while :; do
    check_slot
    bb_sleep 0.25 9>&-
done

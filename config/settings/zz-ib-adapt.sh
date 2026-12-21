#!/system/bin/sh
# Automatic Integrity-Box (v52/v53/v54+) adaptation after module update on KernelSU-Next.
STATE_IB="/data/adb/pocoroot/ib"
LOG="/data/adb/pocoroot/ib-adapt.log"

IB_MOD=""
for d in /data/adb/modules/integrity-box /data/adb/modules/playintegrityfix; do
    [ -d "$d" ] && [ ! -f "$d/disable" ] && [ ! -f "$d/remove" ] && { IB_MOD="$d"; break; }
done
[ -n "$IB_MOD" ] || exit 0

mkdir -p "$STATE_IB" /data/adb/Box-Brain/TrickyBox /data/adb/tricky_store 2>/dev/null
rm -f /data/adb/Box-Brain/zygisk /sdcard/zygisk 2>/dev/null
chmod 755 "$IB_MOD/daemon" "$IB_MOD/zygisk/arm64-v8a.so" 2>/dev/null || true

if [ -f /data/adb/service.d/tricky.sh ]; then
    sed -i "s|^MODDIR=.*|MODDIR=$IB_MOD|" /data/adb/service.d/tricky.sh 2>/dev/null || true
fi

if [ -s "$STATE_IB/target.txt" ]; then
    lines=$(wc -l < /data/adb/tricky_store/target.txt 2>/dev/null || echo 0)
    if [ "$lines" -lt 10 ]; then
        cp "$STATE_IB/target.txt" /data/adb/tricky_store/target.txt
        chmod 644 /data/adb/tricky_store/target.txt
        echo "[$(date '+%F %T')] restored target.txt" >> "$LOG"
    fi
fi

PIF_DST="$IB_MOD/custom.pif.prop"
[ "$IB_MOD" = "/data/adb/modules/integrity-box" ] && PIF_DST="$IB_MOD/integrity.box.prop"
VER=$(sed -n 's/^versionCode=//p' "$IB_MOD/module.prop" 2>/dev/null | head -n 1)
LAST_VER=$(cat "$STATE_IB/last_versionCode" 2>/dev/null || echo "")

if [ -s "$STATE_IB/pif.prop" ]; then
    if [ "$VER" != "$LAST_VER" ] || ! grep -q '^spoofSignature=0' "$PIF_DST" 2>/dev/null; then
        cp "$STATE_IB/pif.prop" "$PIF_DST"
        chmod 644 "$PIF_DST"
        echo "$VER" > "$STATE_IB/last_versionCode"
        echo "[$(date '+%F %T')] adapted $IB_MOD (versionCode=$VER) -> $PIF_DST" >> "$LOG"
    fi
fi

# Ensure HMA-OSS config.json & filter_count.json remain R/W for system_server (HMA-Service)
for d in /data/misc/hide_my_applist_*; do
    [ -d "$d" ] || continue
    [ -f "$d/config.json" ] && chown system:system "$d/config.json" 2>/dev/null && chmod 666 "$d/config.json" 2>/dev/null
    [ -f "$d/filter_count.json" ] || printf '{"filterCounts":{}}' > "$d/filter_count.json" 2>/dev/null
    [ -f "$d/filter_count.json" ] && chown system:system "$d/filter_count.json" 2>/dev/null && chmod 666 "$d/filter_count.json" 2>/dev/null
done

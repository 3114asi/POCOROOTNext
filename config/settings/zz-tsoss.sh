#!/system/bin/sh
# Start TrickyStoreOSS detached from ksud's service-stage process-group cleanup.
BOX=/data/adb/Box-Brain/TrickyBox
LOG="$BOX/wrapper.log"
mkdir -p "$BOX" 2>/dev/null
echo "[$(date '+%F %T')] wrapper start" >> "$LOG"
[ -x /data/adb/service.d/tricky.sh ] || { echo "no tricky.sh" >> "$LOG"; exit 0; }
setsid sh /data/adb/service.d/tricky.sh --worker >>"$BOX/service.log" 2>&1 < /dev/null &
echo "[$(date '+%F %T')] started pid $!" >> "$LOG"

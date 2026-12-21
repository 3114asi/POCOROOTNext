#!/system/bin/sh
# Hide Vector's dex2oat64 bind mount from app mount tables via SUSFS
TARGET="/apex/com.android.art/bin/dex2oat64"
[ -e /proc/susfs_hide_mounts ] || exit 0
if ! grep -q "$TARGET" /proc/susfs_hide_mounts 2>/dev/null; then
    echo "add $TARGET" > /proc/susfs_hide_mounts 2>/dev/null
fi

#!/system/bin/sh
# HOSF7: включить liquid glass / blur как в CN HyperOS 3
RESET=/data/adb/ksu/bin/resetprop
[ -x "$RESET" ] || RESET=resetprop
ensure() {
  [ "$(getprop "$1")" = "$2" ] || "$RESET" "$1" "$2"
}
ensure ro.miui.has_blur 1
ensure ro.miui.has_real_blur 1
ensure ro.launcher.blur.appLaunch 1
ensure ro.surface_flinger.supports_background_blur 1
ensure persist.sys.sf.disable_blurs false
ensure persist.sys.background_blur_status_default true
ensure persist.sys.launcher_blur_supported true
ensure persist.sys.background_blur_supported true

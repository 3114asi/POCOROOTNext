#!/system/bin/sh
# Keep screen awake while plugged in over USB (1=AC, 2=USB, 4=wireless).
/system/bin/settings put global stay_on_while_plugged_in 2 >/dev/null 2>&1

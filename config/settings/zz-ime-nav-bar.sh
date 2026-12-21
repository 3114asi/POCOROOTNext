#!/system/bin/sh
# HOSF7: убрать дополнительную панель навигации внутри окна клавиатуры.
set -eu

name=HOSF7ImeNavBar
overlay="com.android.shell:$name"
resource=android:bool/config_imeDrawsImeNavBar

case "$(cmd overlay lookup --user 0 android "$resource")" in
  false) exit 0 ;;
  true) ;;
  *) echo "Ресурс $resource недоступен" >&2; exit 1 ;;
esac

if ! cmd overlay list --user 0 android | grep -Fq " $overlay"; then
  cmd overlay fabricate --target android --name "$name" "$resource" 0x12 0
fi
cmd overlay enable --user 0 "$overlay"
if [ "$(cmd overlay lookup --user 0 android "$resource")" != false ]; then
  echo "Переопределение $resource не вступило в силу" >&2
  exit 1
fi

# Убрать стрелку сворачивания клавиатуры (▼) из панели жестов SystemUI
nav_name=HOSF7NavBarNoImeArrow
nav_overlay="com.android.shell:$nav_name"
nav_res=com.android.systemui:string/config_navBarLayoutHandle
if cmd overlay lookup --user 0 com.android.systemui "$nav_res" >/dev/null 2>&1; then
  if ! cmd overlay list --user 0 com.android.systemui | grep -Fq " $nav_overlay"; then
    cmd overlay fabricate --target com.android.systemui --name "$nav_name" "$nav_res" 0x03 "space[70AC];home_handle;space[70AC]"
  fi
  cmd overlay enable --user 0 "$nav_overlay"
fi

"""Cross-platform 20-language localization for POCOROOTNext (Windows, macOS, Linux) with 'en' fallback."""

from __future__ import annotations

import locale
import os
import platform
from typing import Any

SUPPORTED_LANGS = (
    "en", "ru", "zh-CN", "zh-TW", "es", "pt-BR", "id", "tr", "hi", "ar",
    "vi", "th", "de", "fr", "it", "pl", "uk", "ja", "ko", "fa",
)

MESSAGES: dict[str, dict[str, str]] = {
    "en": {
        "using_profile": "OS profile: {profile} ({os_name}) | Device codename: {codename}",
        "no_device": "No device detected in ADB or Fastboot mode.",
        "no_device_connect": "No device detected. Connect your phone via USB (enable USB Debugging or enter Fastboot mode) and try again.",
        "need_root": "Root (su) is required. Flash patched init_boot.img and reboot first.",
        "wait_adb": "Waiting for device to boot into Android (ADB)...",
        "wait_fb": "Waiting for device in Fastboot mode...",
        "pulling_boot": "Pulling stock {partition} from '{codename}'...",
        "pulled_boot": "Pulled stock image: {path}",
        "patched_boot": "Patched boot image ready: {path}",
        "flashing": "Flashing {img} -> {part}",
        "flashed_reboot": "Flashed {part}. Rebooting device...",
        "fb_verified": "Fastboot verified: product={product} unlocked={unlocked} slot={slot} boot={boot}",
        "adb_verified": "ADB verified: codename={codename} model={model} os={os} ({hos}) android={android}",
        "root_active": "Root active: ksud={ksud} susfs={susfs}",
        "root_inactive": "Root (su) is not active yet.",
        "debloat_done": "Debloat complete: {count} packages removed (standard apps preserved).",
        "debloat_restored": "Debloat restore completed.",
        "userspace_ok": "Installed ksud and enabled SUSFS autoload.",
        "susfs_ok": "Installed ksu_susfs.",
        "mod_installed": "Installed module {mod} ({file})",
        "mod_exists": "Module {mod}: already installed",
        "app_installed": "Installed {pkg} ({file})",
        "app_exists": "App {pkg}: already installed",
        "downloading": "Downloading {repo}: {name}",
        "dl_failed": "Failed to download from github:{repo}: {err}",
        "mod_missing_req": "Module {mod} ({ver}) archive missing ({src})",
        "mod_skip_opt": "Skipping optional module {mod} ({ver}) archive missing ({src})",
        "mod_reboot_hm": "Hybrid-Mount metamodule installed — rebooting once to activate it...",
        "mod_install_fail": "Failed to install required module {mod}:\n{out}",
        "mod_opt_fail": "Optional module {mod} failed to install; skipping.",
        "mod_missing_abort": "Missing {count} required module(s); aborting.",
        "app_not_found": "App {pkg} not found locally ({src}); install manually if needed.",
        "pif_applied": "Applied PIF profile.",
        "settings_ok": "Standard HyperOS & Android settings applied (including default island wallpaper & OTA auto-patcher).",
        "detectors_ok": "Detector hardening applied (IB, PIF, KSU features, SUSFS, HMA).",
        "auto_done": "POCOROOTNext automated setup finished! Device has been rebooted automatically and is ready.",
        "auto_pull_patch": "Boot image not found locally; pulling & patching directly from device...",
        "auto_reboot_fb": "Rebooting to Fastboot to flash patched boot image...",
        "auto_default": "No action flag specified — running full automatic setup (--auto). Use --help to see all flags.",
        "need_adb_for_boot": "Patched boot image not found ({path}).\nBoot the phone into Android with USB Debugging (ADB) enabled (or custom recovery ADB) so POCOROOTNext can pull & patch {partition} from the phone,\nor pass a stock image manually: --patch-boot <path>",
        "need_root_or_recovery_for_pull": "Stock non-rooted Android blocks reading the {partition} partition over ADB.\nOptions:\n  1. Boot temporary custom recovery (fastboot boot twrp.img) and re-run ./install.sh\n  2. Or pass a stock image / Fastboot ROM .tgz manually: --patch-boot <path>",
        "already_installed": "Everything is already installed and configured (root, modules, apps, settings, OTA auto-patcher, detectors). No changes needed!",
        "grant_shell_su": "KernelSU-Next Manager is installed on your phone.\nOpen 'KernelSU Next' -> Superuser -> enable root for 'Shell', and setup will continue automatically...",
        "auto_require_adb": "Automatic setup (--auto) must start from Android (ADB), not Fastboot.\nBoot into Android, enable Developer Options -> USB Debugging, authorize this PC, and re-run ./install.sh.\n(If you only want to flash init_boot in Fastboot, use: --flash)",
    },
    "ru": {
        "using_profile": "Профиль ОС: {profile} ({os_name}) | Кодовое имя устройства: {codename}",
        "no_device": "Устройство не найдено ни в ADB, ни в Fastboot.",
        "no_device_connect": "Телефон не обнаружен. Подключите устройство по USB (включите отладку по USB или режим Fastboot) и повторите запуск.",
        "need_root": "Требуется root (su). Сначала прошейте пропатченный init_boot.img и перезагрузите телефон.",
        "wait_adb": "Ожидание загрузки устройства в Android (ADB)...",
        "wait_fb": "Ожидание устройства в режиме Fastboot...",
        "pulling_boot": "Снимаю стоковый раздел {partition} с '{codename}'...",
        "pulled_boot": "Стоковый образ сохранён: {path}",
        "patched_boot": "Пропатченный образ готов: {path}",
        "flashing": "Прошиваю {img} -> {part}",
        "flashed_reboot": "Раздел {part} прошит. Перезагрузка...",
        "fb_verified": "Fastboot проверен: product={product} unlocked={unlocked} slot={slot} boot={boot}",
        "adb_verified": "ADB проверен: codename={codename} model={model} os={os} ({hos}) android={android}",
        "root_active": "Root активен: ksud={ksud} susfs={susfs}",
        "root_inactive": "Root (su) пока не активен.",
        "debloat_done": "Очистка завершена: удалено пакетов {count} (стандартные приложения сохранены).",
        "debloat_restored": "Восстановление удалённых приложений завершено.",
        "userspace_ok": "Установлен ksud и включена автозагрузка SUSFS.",
        "susfs_ok": "Установлен ksu_susfs.",
        "mod_installed": "Установлен модуль {mod} ({file})",
        "mod_exists": "Модуль {mod}: уже установлен",
        "app_installed": "Установлено {pkg} ({file})",
        "app_exists": "Приложение {pkg}: уже установлено",
        "downloading": "Скачиваю {repo}: {name}",
        "dl_failed": "Ошибка скачивания с github:{repo}: {err}",
        "mod_missing_req": "Архив обязательного модуля {mod} ({ver}) не найден ({src})",
        "mod_skip_opt": "Пропускаю опциональный модуль {mod} ({ver}): нет архива ({src})",
        "mod_reboot_hm": "Метамодуль Hybrid-Mount установлен — перезагружаю телефон для его активации...",
        "mod_install_fail": "Не удалось установить обязательный модуль {mod}:\n{out}",
        "mod_opt_fail": "Опциональный модуль {mod} не установился; пропускаю.",
        "mod_missing_abort": "Не хватает обязательных модулей: {count}; установка прервана.",
        "app_not_found": "Приложение {pkg} не найдено ({src}); при необходимости установите вручную.",
        "pif_applied": "Применён PIF-профиль.",
        "settings_ok": "Стандартные настройки HyperOS и Android применены (включая обои с островом и OTA-автопатчер).",
        "detectors_ok": "Настройки скрытия от детекторов применены (IB, PIF, KSU, SUSFS, HMA).",
        "auto_done": "Автоматическая настройка POCOROOTNext завершена! Устройство перезагружено автоматически и готово к работе.",
        "auto_pull_patch": "Локальный boot-образ не найден — снимаю и патчу прямо с телефона...",
        "auto_reboot_fb": "Перезагружаю телефон в Fastboot для прошивки пропатченного boot...",
        "auto_default": "Флаг действия не указан — запускаю полную автоматическую настройку (--auto). Список флагов: --help.",
        "need_adb_for_boot": "Пропатченный образ не найден ({path}).\nВключите телефон в обычный режим с отладкой по USB (ADB) или в кастомный recovery (ADB), чтобы POCOROOTNext снял и пропатчил {partition} прямо с телефона,\nлибо укажите стоковый образ вручную: --patch-boot <путь>",
        "need_root_or_recovery_for_pull": "На чистом стоковом Android без root/recovery система запрещает чтение раздела {partition} по ADB.\nВарианты:\n  1. Загрузите временный TWRP/OrangeFox (fastboot boot twrp.img) и снова запустите ./install.sh\n  2. Либо укажите стоковый образ или архив прошивки вручную: --patch-boot <путь>",
        "already_installed": "Всё уже успешно установлено и настроено (root, модули, приложения, настройки, OTA-автопатчер, детекторы). Повторная установка не требуется!",
        "grant_shell_su": "Менеджер KernelSU-Next установлен на телефон.\nОткройте «KernelSU Next» -> Суперпользователь -> включите root для «Shell», и установка продолжится автоматически...",
        "auto_require_adb": "Автоматическая настройка (--auto) должна запускаться из Android (ADB), а не из Fastboot.\nЗагрузитесь в Android, включите «Для разработчиков -> Отладка по USB», разрешите подключение с этого ПК и повторите ./install.sh.\n(Если нужно только прошить init_boot из Fastboot, используйте: --flash)",
    },
    "zh-CN": {
        "using_profile": "系统配置: {profile} ({os_name}) | 设备代号: {codename}",
        "no_device": "未检测到 ADB 或 Fastboot 设备。",
        "need_root": "需要 Root (su) 权限。请先刷入修补后的 init_boot.img 并重启。",
        "wait_adb": "正在等待设备进入 Android (ADB)...",
        "wait_fb": "正在等待设备进入 Fastboot 模式...",
        "pulling_boot": "正在从 '{codename}' 提取原厂 {partition}...",
        "pulled_boot": "已保存原厂镜像: {path}",
        "patched_boot": "已生成修补镜像: {path}",
        "flashing": "正在刷入 {img} -> {part}",
        "flashed_reboot": "已刷入 {part}，正在重启...",
        "auto_done": "POCOROOTNext 自动配置完成！设备已自动重启并准备就绪。",
    },
    "zh-TW": {
        "using_profile": "系統設定: {profile} ({os_name}) | 裝置代號: {codename}",
        "no_device": "未偵測到 ADB 或 Fastboot 裝置。",
        "need_root": "需要 Root (su) 權限。請先刷入修補後的 init_boot.img 並重新啟動。",
        "wait_adb": "正在等待裝置進入 Android (ADB)...",
        "auto_done": "POCOROOTNext 自動設定完成！裝置已自動重新啟動並準備就緒。",
    },
    "es": {
        "using_profile": "Perfil OS: {profile} ({os_name}) | Dispositivo: {codename}",
        "no_device": "No se detectó ningún dispositivo en modo ADB o Fastboot.",
        "need_root": "Se requiere Root (su). Flashea el init_boot.img parcheado primero.",
        "auto_done": "Configuración automática de POCOROOTNext finalizada. El dispositivo se reinició automáticamente y está listo.",
    },
    "pt-BR": {
        "using_profile": "Perfil OS: {profile} ({os_name}) | Dispositivo: {codename}",
        "no_device": "Nenhum dispositivo detectado em modo ADB ou Fastboot.",
        "need_root": "Root (su) necessário. Faça o flash do init_boot.img corrigido primeiro.",
        "auto_done": "Configuração automática do POCOROOTNext concluída! O dispositivo foi reiniciado automaticamente e está pronto.",
    },
    "id": {
        "using_profile": "Profil OS: {profile} ({os_name}) | Kode perangkat: {codename}",
        "no_device": "Perangkat tidak terdeteksi di mode ADB atau Fastboot.",
        "need_root": "Akses Root (su) diperlukan. Flash init_boot.img terlebih dahulu.",
        "auto_done": "Pengaturan otomatis POCOROOTNext selesai! Perangkat telah dimulai ulang secara otomatis dan siap digunakan.",
    },
    "tr": {
        "using_profile": "OS profili: {profile} ({os_name}) | Cihaz kodu: {codename}",
        "no_device": "ADB veya Fastboot modunda cihaz algılanmadı.",
        "need_root": "Root (su) gerekli. Önce yamalı init_boot.img dosyasını flashlayın.",
        "auto_done": "POCOROOTNext otomatik kurulumu tamamlandı! Cihaz otomatik olarak yeniden başlatıldı ve hazır.",
    },
    "hi": {
        "using_profile": "OS प्रोफ़ाइल: {profile} ({os_name}) | डिवाइस कोडनेम: {codename}",
        "no_device": "ADB या Fastboot मोड में कोई डिवाइस नहीं मिला।",
        "need_root": "Root (su) आवश्यक है। पहले पैच की गई init_boot.img फ्लैश करें।",
        "auto_done": "POCOROOTNext स्वचालित सेटअप पूरा हुआ! डिवाइस अपने आप रीबूट हो गया है और तैयार है।",
    },
    "ar": {
        "using_profile": "ملف النظام: {profile} ({os_name}) | رمز الجهاز: {codename}",
        "no_device": "لم يتم اكتشاف أي جهاز في وضع ADB أو Fastboot.",
        "need_root": "صلاحية الروت (su) مطلوبة. قم بتفليش init_boot.img المعدّل أولاً.",
        "auto_done": "اكتمل الإعداد التلقائي لـ POCOROOTNext! تمت إعادة تشغيل الهاتف تلقائياً وهو جاهز الآن.",
    },
    "vi": {
        "using_profile": "Hồ sơ OS: {profile} ({os_name}) | Mã thiết bị: {codename}",
        "no_device": "Không phát hiện thiết bị ở chế độ ADB hoặc Fastboot.",
        "need_root": "Cần quyền Root (su). Hãy flash init_boot.img đã vá trước.",
        "auto_done": "Cài đặt tự động POCOROOTNext hoàn tất! Thiết bị đã được khởi động lại tự động và sẵn sàng.",
    },
    "th": {
        "using_profile": "โปรไฟล์ OS: {profile} ({os_name}) | รหัสอุปกรณ์: {codename}",
        "no_device": "ไม่พบอุปกรณ์ในโหมด ADB หรือ Fastboot",
        "need_root": "ต้องใช้สิทธิ์ Root (su) กรุณาแฟลช init_boot.img ก่อน",
        "auto_done": "ตั้งค่าอัตโนมัติ POCOROOTNext เสร็จสิ้น! เครื่องรีบูตอัตโนมัติเรียบร้อยและพร้อมใช้งานแล้ว",
    },
    "de": {
        "using_profile": "OS-Profil: {profile} ({os_name}) | Gerät: {codename}",
        "no_device": "Kein Gerät im ADB- oder Fastboot-Modus erkannt.",
        "need_root": "Root (su) erforderlich. Bitte zuerst gepatchtes init_boot.img flashen.",
        "auto_done": "POCOROOTNext-Einrichtung abgeschlossen! Das Gerät wurde automatisch neu gestartet und ist einsatzbereit.",
    },
    "fr": {
        "using_profile": "Profil OS : {profile} ({os_name}) | Appareil : {codename}",
        "no_device": "Aucun appareil détecté en mode ADB ou Fastboot.",
        "need_root": "Root (su) requis. Flashez d'abord init_boot.img patché.",
        "auto_done": "Configuration automatique POCOROOTNext terminée ! L'appareil a redémarré automatiquement et est prêt.",
    },
    "it": {
        "using_profile": "Profilo OS: {profile} ({os_name}) | Dispositivo: {codename}",
        "no_device": "Nessun dispositivo rilevato in modalità ADB o Fastboot.",
        "need_root": "Root (su) richiesto. Esegui prima il flash di init_boot.img.",
        "auto_done": "Configurazione automatica POCOROOTNext completata! Il dispositivo è stato riavviato automaticamente ed è pronto.",
    },
    "pl": {
        "using_profile": "Profil OS: {profile} ({os_name}) | Urządzenie: {codename}",
        "no_device": "Nie wykryto urządzenia w trybie ADB ani Fastboot.",
        "need_root": "Wymagany dostęp Root (su). Najpierw wgraj zmodyfikowany init_boot.img.",
        "auto_done": "Automatyczna konfiguracja POCOROOTNext zakończona! Urządzenie zostało automatycznie uruchomione ponownie i jest gotowe.",
    },
    "uk": {
        "using_profile": "Профіль ОС: {profile} ({os_name}) | Кодове ім'я: {codename}",
        "no_device": "Пристрій не знайдено в режимі ADB або Fastboot.",
        "need_root": "Потрібен root (su). Спочатку прошийте пропатчений init_boot.img.",
        "auto_done": "Автоматичне налаштування POCOROOTNext завершено! Пристрій перезавантажено автоматично і готовий до роботи.",
    },
    "ja": {
        "using_profile": "OS プロファイル: {profile} ({os_name}) | デバイス: {codename}",
        "no_device": "ADB または Fastboot モードの端末が見つかりません。",
        "need_root": "Root (su) 権限が必要です。先にパッチ済み init_boot.img を焼いてください。",
        "auto_done": "POCOROOTNext の自動セットアップが完了しました！端末は自動的に再起動され、準備完了です。",
    },
    "ko": {
        "using_profile": "OS 프로필: {profile} ({os_name}) | 기기 코드명: {codename}",
        "no_device": "ADB 또는 Fastboot 모드의 기기가 감지되지 않았습니다.",
        "need_root": "Root (su) 권한이 필요합니다. 먼저 패치된 init_boot.img를 플래시하세요.",
        "auto_done": "POCOROOTNext 자동 설정이 완료되었습니다! 기기가 자동으로 재부팅되었으며 사용할 준비가 되었습니다.",
    },
    "fa": {
        "using_profile": "پروفایل سیستم‌عامل: {profile} ({os_name}) | کد دستگاه: {codename}",
        "no_device": "هیچ دستگاهی در حالت ADB یا Fastboot شناسایی نشد.",
        "need_root": "دسترسی روت (su) لازم است. ابتدا init_boot.img پچ‌شده را فلش کنید.",
        "auto_done": "نصب خودکار POCOROOTNext کامل شد! گوشی به‌طور خودکار ری‌استارت شد و آماده استفاده است.",
    },
}


def _normalize_lang(raw: str) -> str:
    if not raw:
        return "en"
    clean = raw.split(".")[0].replace("_", "-").strip()
    low = clean.lower()
    if low in ("zh-cn", "zh-sg", "zh-hans"):
        return "zh-CN"
    if low in ("zh-tw", "zh-hk", "zh-hant"):
        return "zh-TW"
    if low in ("pt-br", "pt"):
        return "pt-BR"
    base = low.split("-")[0]
    if base in ("in", "id"):
        return "id"
    for code in SUPPORTED_LANGS:
        if code.lower() == low or code.lower() == base:
            return code
    return "en"


def detect_host_lang(override: str | None = None) -> str:
    """Detect the host OS language across Windows, macOS, and Linux, falling back to 'en'."""
    if override:
        return _normalize_lang(override)

    for env_key in ("POCOROOT_LANG", "LC_ALL", "LC_MESSAGES", "LANG"):
        val = os.environ.get(env_key, "")
        if val and val.upper() != "C":
            return _normalize_lang(val)

    if platform.system().lower() == "windows":
        try:
            import ctypes
            lcid = ctypes.windll.kernel32.GetUserDefaultUILanguage()  # type: ignore[attr-defined]
            win_loc = locale.windows_locale.get(lcid, "")
            if win_loc:
                return _normalize_lang(win_loc)
        except Exception:
            pass

    loc = locale.getlocale()[0] or ""
    return _normalize_lang(loc)


class Translator:
    """Simple key-based translator with automatic 'en' fallback."""

    def __init__(self, lang: str | None = None) -> None:
        self.lang = detect_host_lang(lang)

    def __call__(self, key: str, **kwargs: Any) -> str:
        table = MESSAGES.get(self.lang, MESSAGES["en"])
        template = table.get(key) or MESSAGES["en"].get(key, key)
        return template.format(**kwargs) if kwargs else template

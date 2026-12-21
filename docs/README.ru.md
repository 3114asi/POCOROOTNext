<div align="center">

# 🛡️ POCOROOTNext — Автоматический Root, Debloat и Play Integrity для POCO в один клик

**Кроссплатформенный (Windows · macOS · Linux) инструмент для чистой установки KernelSU-Next + SUSFS, удаления рекламы, настройки стандартных параметров и прохождения детекторов на устройствах POCO и Xiaomi HyperOS — со строгой защитой от прошивки чужой модели.**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Languages](https://img.shields.io/badge/Docs-20%20Languages-purple?style=for-the-badge)](#-20-языков)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

🌐 **Читать на другом языке (20 языков):**
[English](../README.md) · **Русский** · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Português](README.pt-BR.md) · [Bahasa Indonesia](README.id.md) · [Türkçe](README.tr.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · [Tiếng Việt](README.vi.md) · [ไทย](README.th.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Українська](README.uk.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [فارسی](README.fa.md)

</div>

---

## ✨ Зачем нужен POCOROOTNext?

Ручная настройка свежепрошитого смартфона **POCO / Xiaomi HyperOS** отнимает часы и легко приводит к ошибкам: нужно патчить `init_boot.img`, прошивать правильный A/B-слот, удалять рекламу и мусор так, чтобы не сломать системное «Обновление компонентов», ставить связку Zygisk + Vector + HMA-OSS + Integrity-Box + SUSFS и прописывать десятки скрытых флагов.

**POCOROOTNext** превращает всю чистую установку в **одну безопасную автоматическую команду**:

* 🛡️ **Защита от окирпичивания (Model Guard):** Перед прошивкой или изменением системы `device_guard.py` проверяет `fastboot getvar product` и `adb getprop ro.product.device` по выбранному профилю (например, `HOS4` → `onyx`). Прошить образ от другого телефона **невозможно**.
* 💻 **Работает на любой ОС:** Написан на чистом Python 3 (только стандартная библиотека) с готовыми запускаторами `install.bat` (Windows) и `install.sh` (Linux / macOS).
* 🧹 **Только базовый минимум:** Сохраняет **100% стандартных приложений Xiaomi и Google** (Обновление компонентов, Очистка, Телефон, Сообщения, Галерея, Камера, Play Маркет), удаляя только рекламу, MSA, аналитику и предустановленные игры. Никаких сторонних и личных программ.
* 🧩 **Полная связка модулей и детекторов:** Устанавливает и настраивает **KernelSU-Next (uapi 6)**, **SUSFS 2.3.0**, **Hybrid-Mount**, **Zygisk-Next**, **Vector**, **HMA-OSS**, **Integrity-Box**, **Keybox AutoPilot**, **VPN Hide** и **POCOCNLauncher**.
* ⚡ **Моментальный авто-патч OTA без паузы:** Сразу после завершения установки OTA на неактивный A/B-слот скрипт на телефоне (`service.d/zz-ota-autopatch.sh`) **мгновенно и без участия пользователя** патчит новый слот через `ksud boot-patch --ota --flash` ещё до перезагрузки, а `boot-completed.d/zz-pocoroot-ota-heal.sh` лечит кэш и настройки после загрузки.

---

## 🔥 Было / Стало

| Возможность | Стоковая HyperOS Global / RU | 🛡️ **POCOROOTNext** |
| :--- | :---: | :---: |
| **Root и скрытие в ядре** | ❌ Нет | ✅ **KernelSU-Next LKM + SUSFS 2.3.0** |
| **Play Integrity и детекторы** | ❌ Не проходит при разблокировке | ✅ **Integrity-Box + PIF + HMA-OSS + SUSFS** |
| **Системная реклама и мусор** | 📢 MSA, аналитика, игры | 🧹 **Полностью очищено (обратимо, штатные приложения целы)** |
| **Стандартные настройки HyperOS** | ⚠️ Предупреждения громкости, лишние уведомления | ⚙️ **Автонастройка (громкость, панель, уведомления, фонарик)** |
| **Защита от прошивки чужой модели** | ❌ Риск ошибки вручную | 🛡️ **Строгий контроль `codename` и ОС в Fastboot и ADB** |
| **Поддержка ОС компьютера** | Только bash-скрипты на Linux | 💻 **Windows (`install.bat`), macOS и Linux (`install.sh`)** |

---

## 📦 Версионность по моделям и ОС (`profiles/`)

У каждого телефона и ветки HyperOS есть свой изолированный профиль со своим образом `boot` / `init_boot` и правилами проверки железа:

| ID профиля | Модель | Кодовое имя | ОС / Android | Root / KMI | Статус |
| :--- | :--- | :---: | :--- | :--- | :---: |
| **`HOS4`** | **POCO F7** | `onyx` | **HyperOS 4** (`OS4.*` / Android 17) | KSU-Next v3.4.2 uapi 6 + SUSFS 2.3.0 (`android15-6.6`) | ✅ Готово |
| `_template` | *Любой POCO / Xiaomi* | `custom` | HyperOS 3 / 4 | Расширяемый шаблон профиля | 🧩 Шаблон |

> 💡 **Хотите добавить другой телефон?** Скопируйте `profiles/_template/` в `profiles/<МОДЕЛЬ>_HOS<ВЕРСИЯ>/`, укажите `codename` и `rom_prefix` в `profile.json` и положите `init_boot.img` этой модели в папку `boot/`.

---

## 📥 Быстрый старт (Windows · macOS · Linux)

### 1. Скачайте и распакуйте архив
Скачайте архив для вашей модели (например, `POCOROOTNext-HOS4.zip`) со страницы [**GitHub Releases**](https://github.com/3114asi/POCOROOTNext/releases) и распакуйте его, либо клонируйте репозиторий:
```bash
git clone https://github.com/3114asi/POCOROOTNext.git
cd POCOROOTNext
```

### 2. Запустите автоматическую установку
Включите телефон в обычный режим с **отладкой по USB (ADB)** (или загрузите кастомный recovery с ADB) и подключите по USB *(режим Fastboot нужен только если `init_boot.img` уже пропатчен заранее)*:

* **Windows:**
  ```bat
  install.bat --profile HOS4 --auto
  ```
* **Linux / macOS:**
  ```bash
  ./install.sh --profile HOS4 --auto
  ```

### 3. Подробное описание всех команд и флагов

| Флаг / Команда | Что делает |
| :--- | :--- |
| `--profile <ID>` | Выбрать профиль устройства вручную (например, `HOS4`). Если не указывать, скрипт сам определит подключённый телефон. |
| `--list-profiles` | Показать таблицу всех доступных профилей устройств и версий ОС. |
| `--check` | Безопасная проверка (только чтение): сверяет модель, версию HyperOS, наличие root (`ksud`) и версию SUSFS. |
| `--pull-boot` | Снимает стоковый `init_boot`/`boot` прямо с подключённого телефона (при наличии root или кастомного recovery) и сразу патчит его под KernelSU-Next LKM |
| `--patch-boot <путь>` | Патчит стоковый `init_boot.img`, папку с распакованной прошивкой или Fastboot-архив `.tgz` под KernelSU-Next LKM (извлекает `ksuinit` + `kernelsu.ko` и перепаковывает через `magiskboot`) |
| `--flash` | Проверяет кодовое имя устройства и статус разблокировки в Fastboot, определяет активный слот (`_a`/`_b`) и прошивает пропатченный `init_boot`. |
| `--debloat` | Однократно удаляет рекламу, MSA, аналитику и предустановленный мусор (`pm uninstall -k --user 0`), сохраняя все стандартные приложения из `debloat.keep`. |
| `--debloat-restore` | Полностью возвращает все ранее удалённые системные приложения (`pm install-existing --user 0`). |
| `--userspace` | Устанавливает бинарники `ksud` и `ksu_susfs` на устройство и включает автозагрузку SUSFS (`susfs autoload enable`). |
| `--modules` | Устанавливает всю связку модулей: Hybrid-Mount, Zygisk-Next, Vector, HMA-OSS, Integrity-Box, Keybox AutoPilot, susfs4ksu, VPN Hide, POCOCNLauncher. |
| `--apps` | Устанавливает только базовый минимум приложений-компаньонов и Xposed-модулей (KernelSU-Next, HMA-OSS, VPN Hide, HyperIsland, HideMockLocation). |
| `--settings` | Применяет стандартные системные настройки: ставит обои с островом по умолчанию, убирает предупреждение безопасной громкости, отключает персонализированную рекламу, настраивает фонарик по двойному нажатию кнопки питания, глушит навязчивые уведомления «Контроллера разрешений». |
| `--detectors` | Настраивает скрытие от детекторов: флаги Integrity-Box (`Box-Brain`), профиль PIF (`custom.pif.prop`), права RW для конфига HMA-OSS, фичи KSU (`kernel_umount`, `selinux_hide`, `avc_spoof` + `feature save`), профиль `com.miui.home`, а также `spoof_uname=2`, `sus_path` и скрытие `dex2oat64` Vector через SUSFS. |
| `--lang <код>` | Переопределить язык вывода скрипта (20 языков; по умолчанию определяется язык ОС с fallback на `en`) |
| `--auto` | Полный автоматический цикл чистой установки: проверка модели → снятие/патч boot (если нужно) → прошивка → ожидание загрузки Android → userspace → debloat → модули → приложения → настройки → детекторы. |
| `--dry-run` | Режим «сухого прогона»: показывает, какие команды будут выполнены, ничего не меняя на телефоне. |

---

## 🌍 20 языков

Вся документация переведена на **20 языков** (базовый fallback — `en`):
`en` · `ru` · `zh-CN` · `zh-TW` · `es` · `pt-BR` · `id` · `tr` · `hi` · `ar` · `vi` · `th` · `de` · `fr` · `it` · `pl` · `uk` · `ja` · `ko` · `fa`

---

## 💖 Поддержка проекта

За проектом **POCOROOTNext** стоят десятки часов тестирования ядер и LKM, отладки Play Integrity, разработки кроссплатформенного установщика и поддержки документации на 20 языках — **100% бесплатно, с открытым исходным кодом и без рекламы**.

> 💭 *Даже небольшая сумма — это не просто перевод. Это знак того, что наша работа экономит ваше время каждый день, и лучший стимул быстрее добавлять поддержку новых устройств POCO и Xiaomi.*

* 💳 **International Card (Mastercard):** `5324 1030 0026 8490` *(вне РФ)*
* 💳 **Карта РФ (МИР):** `2204 3206 8152 8073` *(РФ)*
* 🌐 **Страница поддержки:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **Подробные реквизиты:** [DONATE.md](../DONATE.md) (синхронизируются через [`donate.json`](../donate.json)).

---

## ❓ FAQ и технические детали

<details>
<summary><b>Как работает защита от прошивки не того телефона?</b></summary>

Перед прошивкой в Fastboot модуль `core/device_guard.py` запрашивает `fastboot getvar product` и `fastboot getvar unlocked`. В режиме ADB проверяются `ro.product.device`, `ro.product.vendor.device` и `ro.mi.os.version.incremental`. Если подключённый смартфон не совпадает с `codename` профиля (например, `onyx` для `HOS4`), скрипт немедленно останавливается до любых операций записи.
</details>

<details>
<summary><b>Не сломает ли debloat «Обновление компонентов», звонилку или Play Маркет?</b></summary>

Нет. Файл `config/debloat.keep` жёстко защищает `com.xiaomi.discover` (Обновление компонентов), `com.miui.cleaner`, `com.mi.globalminusscreen`, `com.android.contacts`, `com.android.incallui`, `com.android.mms`, `com.android.camera`, `com.miui.gallery`, `com.miui.securitycenter`, `com.android.vending` и `com.google.android.gms`. Любое удалённое приложение можно вернуть одной командой `--debloat-restore`.
</details>

<details>
<summary><b>SEO-ключи и поддерживаемый стек</b></summary>

`POCOROOTNext`, `POCO F7`, `onyx`, `HyperOS 4`, `HyperOS 3`, `Android 17`, `KernelSU-Next`, `SUSFS 2.3.0`, `init_boot.img`, `Zygisk-Next`, `Vector LSPosed`, `HMA-OSS`, `Hide My Applist`, `Integrity-Box`, `Play Integrity Fix`, `Keybox AutoPilot`, `Kknd Root Detector`, `Duck Detector`, `Key Attestation`, `Xiaomi Debloat`, `Windows`, `macOS`, `Linux`.
</details>

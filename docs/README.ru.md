<div align="center">

# 🛡️ POCOROOTNext — Автоматический Root, Debloat и Play Integrity для POCO в один клик

**Кроссплатформенный (Windows · macOS · Linux) инструмент для чистой установки KernelSU-Next + SUSFS, удаления рекламы, настройки стандартных параметров и прохождения детекторов на устройствах POCO и Xiaomi HyperOS — со строгой защитой от прошивки чужой модели.**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%7C%203%20%7C%202-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Languages](https://img.shields.io/badge/Docs-20%20Languages-purple?style=for-the-badge)](#-20-языков)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

🌐 **Читать на другом языке (20 языков):**
[English](../README.md) · **Русский** · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Português](README.pt-BR.md) · [Bahasa Indonesia](README.id.md) · [Türkçe](README.tr.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · [Tiếng Việt](README.vi.md) · [ไทย](README.th.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Українська](README.uk.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [فارسی](README.fa.md)

<br/>

<img src="../assets/poster.png" alt="POCOROOTNext — One-Click Clean Root, Debloat & Play Integrity Suite" width="640" />

</div>

---

## ✨ Зачем нужен POCOROOTNext?

Ручная настройка свежепрошитого смартфона **POCO / Xiaomi HyperOS** отнимает часы и легко приводит к ошибкам: нужно патчить `init_boot.img`, прошивать правильный A/B-слот, удалять рекламу и мусор так, чтобы не сломать системное «Обновление компонентов», ставить связку Zygisk + Vector + HMA-OSS + Integrity-Box + SUSFS и прописывать десятки скрытых флагов.

**POCOROOTNext** превращает всю чистую установку в **одну безопасную автоматическую команду**:

* 🛡️ **Защита от окирпичивания (Model Guard):** Перед прошивкой или изменением системы `device_guard.py` проверяет `fastboot getvar product` и `adb getprop ro.product.device` по выбранному профилю (например, `HOS4` → `onyx`). Прошить образ от другого телефона **невозможно**.
* 💻 **Работает на любой ОС:** Написан на чистом Python 3 (только стандартная библиотека) с готовыми запускаторами `install.bat` (Windows) и `install.sh` (Linux / macOS).
* 🧹 **Только базовый минимум:** Сохраняет **100% стандартных приложений Xiaomi и Google** (Обновление компонентов, Очистка, Телефон, Сообщения, Галерея, Камера, Play Маркет), удаляя рекламу, MSA, аналитику и любой неизвестный preload-мусор по белому списку.
* 🧩 **Полная связка модулей и детекторов:** Устанавливает и настраивает **KernelSU-Next (uapi 6)**, **SUSFS 2.3.0**, **Hybrid-Mount**, **Zygisk-Next**, **Vector**, **HMA-OSS**, **Integrity-Box**, **Keybox AutoPilot**, **iOS Font** и **POCOCNLauncher**.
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

## 📦 Универсальные профили ОС и поддержка POCO (`profiles/`)

**POCOROOTNext** использует универсальные профили HyperOS (`HOS4`, `HOS3`, `HOS2`), которые автоматически определяют модель POCO (`codename`), KMI ядра (`uname -r`) и раздел прошивки (`init_boot` на Android 13+ GKI или `boot` на более старых моделях):

| ID профиля | ОС / Android | Поддержка устройств | Root / KMI | Статус |
| :--- | :--- | :--- | :--- | :---: |
| **`HOS4`** | **HyperOS 4** (`OS4.*` / Android 17) | **Все POCO на HOS4** *(протестировано на POCO F7 `onyx`)* | KSU-Next v3.4.2 uapi 6 + SUSFS 2.3.0 (авто-KMI) | ✅ Готово |
| **`HOS3`** | **HyperOS 3** (`OS3.*` / Android 15–16) | **Все POCO на HOS3** *(авто-синхронизация `init_boot`/`boot`)* | KSU-Next v3.4.2 uapi 6 + SUSFS 2.3.0 (авто-KMI) | ✅ Готово |
| **`HOS2`** | **HyperOS 2** (`OS2.*` / Android 14–15) | **Все POCO на HOS2** *(авто-синхронизация `init_boot`/`boot`)* | KSU-Next v3.4.2 uapi 6 + SUSFS 2.3.0 (авто-KMI) | ✅ Готово |
| `_template` | *Своя HyperOS* | *Любой POCO / Xiaomi* | Расширяемый шаблон профиля | 🧩 Шаблон |

> 💡 **Другой смартфон POCO?** Просто подключите его в режиме ADB и запустите `install.bat` / `./install.sh`! `sync_boots.py` автоматически подтягивает стоковые `init_boot`/`boot` для POCO на `OS4`/`OS3`/`OS2` в релиз `boots`, либо можно указать свой образ/прошивку через `--patch-boot <путь>`.

---

## 📥 Быстрый старт (Windows · macOS · Linux)

### ⚠️ Обязательные требования перед началом
1. **Чистая установка HyperOS через Fastboot:** Рекомендуется предварительно прошить чистую официальную прошивку через Fastboot (чтобы на телефоне не оставалось старых root-модулей и конфликтующих настроек).
2. **Разблокированный загрузчик (Bootloader):** Загрузчик телефона должен быть разблокирован.
3. **Включённый режим ADB (Отладка по USB):**
   * После прошивки быстро пройдите начальную настройку телефона (Wi‑Fi и аккаунты можно пропустить).
   * Откройте **Настройки → О телефоне** и нажмите **7 раз** на **Версия ОС**, чтобы включить меню разработчика.
   * Откройте **Настройки → Расширенные настройки → Для разработчиков** и включите **Отладка по USB**.
   * Подключите телефон к ПК кабелем USB и на экране телефона отметьте **«Всегда разрешать отладку с этого компьютера» → ОК**.

### 1. Скачайте и распакуйте архив
Скачайте архив для вашей модели (например, `POCOROOTNext-HOS4.zip`) со страницы [**GitHub Releases**](https://github.com/3114asi/POCOROOTNext/releases) и распакуйте его, либо клонируйте репозиторий:
```bash
git clone https://github.com/3114asi/POCOROOTNext.git
cd POCOROOTNext
```

### 2. Запустите автоматическую установку
Держите телефон включённым в обычном режиме **Android (с активным ADB)** и запустите:

* **Windows:**
  ```bat
  install.bat
  ```
* **Linux / macOS:**
  ```bash
  ./install.sh
  ```

> 💡 Скрипт сам скачает и пропатчит `init_boot.img`, перезагрузит телефон в Fastboot для прошивки, дождётся загрузки Android, удалит рекламу и лишние приложения, установит модули, применит настройки, выполнит повторную очистку (на случай фоновой доустановки из Play Маркета / GetApps) и финальную перезагрузку. *(Не отключайте кабель USB до завершения работы скрипта.)*

### 3. Основные флаги

| Флаг | Что делает |
| :--- | :--- |
| *(без флагов)* / `--auto` | Полный автоматический цикл из Android (ADB): патч и прошивка `init_boot`, debloat, модули, настройки и детекторы |
| `--check` | Безопасная проверка (только чтение): модель, версия HyperOS, root (`ksud`) и SUSFS |
| `--flash` | Проверка `codename` и разблокировки в Fastboot и прошивка `init_boot` |
| `--debloat` / `--debloat-restore` | Удаление рекламы, MSA и preload-мусора (или восстановление удалённых системных приложений) |
| `--settings` | Повторное применение визуальных и системных настроек (обои, компактный поиск, кнопка питания, громкость, экран блокировки) |
| `--detectors` | Повторное применение правил Play Integrity (IB/PIF/TSOSS), HMA, KSU-фич и SUSFS |
| `--dry-run` | Показать действия без изменения устройства *(дополнительные флаги см. в `--help`)* |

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

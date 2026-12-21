<div align="center">

# 🛡️ POCOROOTNext — Автоматичний Root, Debloat і Play Integrity для POCO

**Кросплатформний (Windows · macOS · Linux) інструмент для чистого встановлення KernelSU-Next + SUSFS, видалення реклами, налаштування та приховування від детекторів на POCO і Xiaomi HyperOS.**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Languages](https://img.shields.io/badge/Docs-20%20Languages-purple?style=for-the-badge)](#--20)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

🌐 **Читати іншою мовою (20 мов):**
[English](../README.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Português](README.pt-BR.md) · [Bahasa Indonesia](README.id.md) · [Türkçe](README.tr.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · [Tiếng Việt](README.vi.md) · [ไทย](README.th.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · **Українська** · [日本語](README.ja.md) · [한국어](README.ko.md) · [فارسی](README.fa.md)

<br/>

<img src="../assets/poster.png" alt="POCOROOTNext — One-Click Clean Root, Debloat & Play Integrity Suite" width="640" />

</div>

---

## ✨ Навіщо потрібен POCOROOTNext?

Ручне налаштування свіжопрошитого **POCO / Xiaomi HyperOS** займає години: потрібно патчити `init_boot.img`, прошивати правильний A/B-слот, видаляти рекламу без пошкодження оновлення компонентів та налаштовувати Zygisk + Vector + HMA-OSS + Integrity-Box + SUSFS.

**POCOROOTNext** перетворює все на **одну безпечну автоматичну команду**:

* 🛡️ **Захист від цегли (Model Guard):** Перед прошивкою `device_guard.py` перевіряє `fastboot getvar product` і `adb getprop ro.product.device` (`HOS4` → `onyx`). Прошити чужу модель **неможливо**.
* 💻 **Кросплатформність:** Чистий Python 3 (`core/pocoroot.py`) із запускаторами `install.bat` (Windows) та `install.sh` (Linux / macOS).
* 🧹 **Тільки базовий мінімум:** Зберігає **100% стандартних програм** (Оновлення компонентів, Очищення, Телефон і Повідомлення Xiaomi, Галерея, Камера, Play Маркет), видаляючи рекламу, MSA, аналітику та невідомі preload-ігри (білий список).
* 🧩 **Повний стек модулів:** Встановлює та налаштовує **KernelSU-Next (uapi 6)**, **SUSFS 2.3.0**, **Hybrid-Mount**, **Zygisk-Next**, **Vector**, **HMA-OSS**, **Integrity-Box**, **Keybox AutoPilot**, **iOS Font** і **POCOCNLauncher**.
* 🎨 **Сучасний CLI + Візуал HOSF7:** Кольорові прогрес-бари, **шпалери Island**, **AOD/Екран блокування** (без ярлика камери), **Blur**, **сітка 4×6 з компактним пошуком**, **не вимикати екран на USB**, **без попереджень гучності** і **ліхтарик/меню на кнопці живлення**.
* ⚡ **Миттєвий авто-патч OTA:** `service.d/zz-ota-autopatch.sh` відстежує зміну SHA256 неактивного слота після завершення `update_engine_lazy` і одразу патчить його через `ksud boot-patch --ota --flash --allow-shell` до перезавантаження.

---

## 🔥 Було / Стало

| Можливість | Стокова HyperOS Global / RU | 🛡️ **POCOROOTNext** |
| :--- | :---: | :---: |
| **Root і приховування в ядрі** | ❌ Немає | ✅ **KernelSU-Next LKM + SUSFS 2.3.0** |
| **Play Integrity і детектори** | ❌ Не проходить при розблокуванні | ✅ **Integrity-Box + PIF + TSOSS + HMA-OSS + SUSFS** |
| **Системна реклама та сміття** | 📢 MSA, аналітика, ігри | 🧹 **Повністю очищено (зворотно, штатні програми цілі)** |
| **Налаштування HyperOS** | ⚠️ Попередження гучності, камера | ⚙️ **Автоналаштування (гучність, компактний пошук, USB, ліхтарик)** |
| **Захист від чужої моделі** | ❌ Ризик помилки | 🛡️ **Суворий контроль `codename` і ОС у Fastboot та ADB** |
| **Підтримка ОС ПК** | Тільки bash на Linux | 💻 **Windows (`install.bat`), macOS і Linux (`install.sh`)** |

---

## 📦 Профілі пристроїв та ОС (`profiles/`)

Універсальні профілі з автоматичним завантаженням стокового 8 МБ `init_boot.img` із GitHub Release `boots`:

| ID профілю | Модель | Codename | ОС / Android | Root / KMI | Статус |
| :--- | :--- | :---: | :--- | :--- | :---: |
| **`HOS4`** | **POCO F7** | `onyx` | **HyperOS 4** (`OS4.*` / Android 17) | KSU-Next v3.4.2 uapi 6 + SUSFS 2.3.0 (`android15-6.6`) | ✅ Готово |
| `_template` | *Будь-який POCO / Xiaomi* | `custom` | HyperOS 3 / 4 | `profiles/_template/` | 🧩 Шаблон |

---

## 📥 Швидкий старт (Windows · macOS · Linux)

### ⚠️ Обов'язкові вимоги перед початком
1. **Чиста установка HyperOS через Fastboot:** Спочатку прошийте чисту офіційну прошивку HyperOS через Fastboot (без старих root-модулів).
2. **Розблокований Bootloader:** Завантажувач має бути розблокованим.
3. **Увімкнений ADB в Android (Налагодження по USB):**
   * Швидко пройдіть початкове налаштування (Wi‑Fi і акаунти можна пропустити).
   * Відкрийте **Налаштування → Про телефон** і натисніть 7 разів на **Версія ОС**.
   * Відкрийте **Налаштування → Розширені налаштування → Для розробників → Налагодження по USB**.
   * Підключіть кабель USB і підтвердьте **«Завжди дозволяти з цього комп'ютера»**.

### 1. Завантажте та розпакуйте
Завантажте архів (напр. `POCOROOTNext-HOS4.zip`) зі сторінки [**GitHub Releases**](https://github.com/3114asi/POCOROOTNext/releases) або клонуйте репозиторій:
```bash
git clone https://github.com/3114asi/POCOROOTNext.git
cd POCOROOTNext
```

### 2. Запустіть автоматичне встановлення
Тримайте телефон у звичайному режимі **Android (з активним та авторизованим ADB)** і запустіть:

* **Windows:**
  ```bat
  install.bat
  ```
* **Linux / macOS:**
  ```bash
  ./install.sh
  ```

> 💡 Скрипт сам завантажить і пропатчить `init_boot.img`, перезавантажить у Fastboot для прошивки, повернеться в Android, видалить рекламу/preload, встановить модулі, застосує налаштування і виконає фінальний ребут. *(Не відключайте кабель USB до завершення.)*

### 3. Основні прапори
| Прапор | Що робить |
| :--- | :--- |
| *(без прапорів)* / `--auto` | Повний автоматичний цикл з Android (ADB): патч і прошивка `init_boot`, debloat, модулі, налаштування та детектори |
| `--check` | Перевірка (тільки читання): модель, HyperOS, root (`ksud`) і SUSFS |
| `--flash` | Перевірка `codename` і розблокування у Fastboot та прошивка `init_boot` |
| `--debloat` / `--debloat-restore` | Видалення реклами/MSA/preload (або відновлення системних програм) |
| `--settings` | Повторне застосування візуальних і системних налаштувань |
| `--detectors` | Повторне застосування Play Integrity (IB/PIF/TSOSS), HMA, KSU і SUSFS |
| `--dry-run` | Показати дії без зміни пристрою *(додаткові прапори див. у `--help`)* |

---

## 🌍 20 мов

Уся документація перекладена на **20 мов** (базовий fallback — `en`):
`en` · `ru` · `zh-CN` · `zh-TW` · `es` · `pt-BR` · `id` · `tr` · `hi` · `ar` · `vi` · `th` · `de` · `fr` · `it` · `pl` · `uk` · `ja` · `ko` · `fa`

---

## 💖 Підтримка проєкту

За **POCOROOTNext** стоять десятки годин тестування ядер/LKM та Play Integrity — **100% безкоштовно, відкритий код і без реклами**.

> 💭 *Навіть невелика підтримка мотивує нас додавати нові пристрої POCO та Xiaomi.*

* 💳 **Міжнародна картка (Mastercard):** `5324 1030 0026 8490`
* 💳 **Картка РФ (МИР):** `2204 3206 8152 8073`
* 🌐 **Сторінка підтримки:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **Повні реквізити:** [DONATE.md](../DONATE.md) ([`donate.json`](../donate.json))

---

## ❓ Питання та відповіді

<details>
<summary><b>Як працює захист від прошивки чужої моделі?</b></summary>

Перед прошивкою у Fastboot `core/device_guard.py` перевіряє `product` і `unlocked`, а в ADB — `ro.product.device` і `ro.mi.os.version.incremental`. При невідповідності робота негайно переривається.
</details>

<details>
<summary><b>Чи не зламає debloat Оновлення компонентів, Телефон або Play Маркет?</b></summary>

Ні. `config/debloat.keep` захищає `com.xiaomi.discover`, Телефон, Повідомлення, Галерею, Камеру, Безпеку, `com.android.vending` і `com.google.android.gms`. Усе можна повернути через `--debloat-restore`.
</details>

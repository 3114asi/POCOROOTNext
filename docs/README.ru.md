<div align="center">

# 🛡️ POCOROOTNext — Автоматический Root, Debloat и Play Integrity для POCO

**Кроссплатформенный (Windows · macOS · Linux) инструмент для чистой установки KernelSU-Next + SUSFS, удаления рекламы, настройки стандартных параметров и прохождения детекторов на POCO и Xiaomi HyperOS — со строгой защитой от прошивки чужой модели.**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

[← Back to English](../README.md)

</div>

---

## ✨ Зачем нужен POCOROOTNext?

Настройка нового смартфона **POCO / Xiaomi HyperOS** вручную занимает часы: патч `init_boot.img`, прошивка нужного A/B-слота, удаление рекламы без поломки «Обновления компонентов», установка связки Zygisk + Vector + HMA-OSS + Integrity-Box + SUSFS и десятки системных флагов.

**POCOROOTNext** делает всё это **одной безопасной командой**:

* 🛡️ **Защита от прошивки не того телефона:** Перед любыми действиями `device_guard.py` сверяет `fastboot getvar product` и `adb getprop ro.product.device` с профилем (например, `POCOF7_HOS4` → `onyx`). Прошить образ от другой модели **невозможно**.
* 💻 **Работает на любой ОС:** Написан на чистом Python 3 (stdlib) с удобными запускаторами `install.bat` (Windows) и `install.sh` (Linux / macOS).
* 🧹 **Только базовый минимум:** Оставляет **все стандартные приложения** (Обновление компонентов, Очистка, Телефон, Сообщения, Галерея, Камера, Play Маркет), удаляя только рекламу, аналитику, MSA и предустановленные игры.
* 🧩 **Полная связка модулей и детекторов:** Ставит и настраивает **KernelSU-Next (uapi 6)**, **SUSFS 2.3.0**, **Hybrid-Mount**, **Zygisk-Next**, **Vector**, **HMA-OSS**, **Integrity-Box**, **Keybox AutoPilot**, **VPN Hide** и **POCOCNLauncher**.

---

## 📦 Версионность по моделям (`profiles/`)

| Профиль | Модель | Кодовое имя | ОС / Android | Root / KMI | Статус |
| :--- | :--- | :---: | :--- | :--- | :---: |
| **`POCOF7_HOS4`** | **POCO F7** | `onyx` | **HyperOS 4** (`OS4.*` / Android 17) | KSU-Next uapi 6 + SUSFS 2.3.0 (`android15-6.6`) | ✅ Готово |
| `_template` | *Любой POCO / Xiaomi* | `custom` | HyperOS 3 / 4 | Шаблон для новых моделей | 🧩 Шаблон |

---

## 📥 Быстрый старт

1. Скачайте архив для вашей модели (например, `POCOROOTNext-POCOF7_HOS4.zip`) из [**GitHub Releases**](https://github.com/3114asi/POCOROOTNext/releases) и распакуйте его.
2. Подключите телефон по USB (в режиме Fastboot для прошивки `init_boot`, или в системе с отладкой по USB).
3. Запустите установку:
   * **Windows:** `install.bat --profile POCOF7_HOS4 --auto`
   * **Linux / macOS:** `./install.sh --profile POCOF7_HOS4 --auto`

---

## 💖 Поддержка проекта

* 💳 **International Card (Mastercard):** `5324 1030 0026 8490` *(вне РФ)*
* 💳 **Карта РФ (МИР):** `2204 3206 8152 8073` *(РФ)*
* 🌐 **Страница поддержки:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **Подробнее:** [DONATE.md](../DONATE.md)

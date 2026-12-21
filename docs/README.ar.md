<div align="center">

# 🛡️ POCOROOTNext — حزمة الروت النظيف وإزالة التطبيقات و Play Integrity بنقرة واحدة

**أداة متعددة المنصات (Windows · macOS · Linux) لأجهزة POCO و Xiaomi HyperOS مع KernelSU-Next و SUSFS 2.3.0 وحماية صارمة من تفليش جهاز خاطئ.**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

[← English Documentation](../README.md) · [Русский](README.ru.md)

</div>

---

## 📥 البدء السريع

1. **تثبيت HyperOS نظيف عبر Fastboot:** قم بتفليش روم HyperOS رسمي نظيف عبر Fastboot أولاً.
2. **فتح البوتلودر (Unlocked Bootloader):** يجب أن يكون البوتلودر مفتوحاً.
3. **تشغيل Android وتفعيل ADB:** أكمل الإعداد الأولي السريع، فعّل **خيارات المطور** (7 نقرات على إصدار النظام) → فعّل **تصحيح أخطاء USB** → وصّل الهاتف بالكمبيوتر واضغط **السماح دائماً**.
4. قم بتشغيل التثبيت التلقائي:

* **Windows:** `install.bat`
* **Linux / macOS:** `./install.sh`
---

## ⚙️ الأوامر والخيارات

| Flag | Description |
| :--- | :--- |
| *(no flags)* / `--auto` | Run full automated setup from Android (ADB): patch & flash `init_boot`, debloat, modules, settings, and detector hardening |
| `--check` | Read-only check: device model, HyperOS version, root (`ksud`), and SUSFS |
| `--flash` | Verify codename & unlock state in Fastboot and flash `init_boot` |
| `--debloat` / `--debloat-restore` | Remove ads/MSA/preload bloatware (or restore removed system apps) |
| `--settings` | Re-apply visual, launcher, lockscreen, volume, and power-button settings |
| `--detectors` | Re-apply Play Integrity (IB/PIF/TSOSS), HMA, KSU features, and SUSFS rules |
| `--dry-run` | Preview actions without modifying the device *(see `--help` for advanced flags)* |
---

## 💖 دعم المشروع

* 💳 **International Card (Mastercard):** `5324 1030 0026 8490`
* 💳 **Russian Card (МИР):** `2204 3206 8152 8073`
* 🌐 **Support Page:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **[DONATE.md](../DONATE.md)**

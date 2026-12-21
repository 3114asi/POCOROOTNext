<div align="center">

# 🛡️ POCOROOTNext — वन-क्लिक क्लीन रूट, डीब्लोट और Play Integrity सूट

**POCO और Xiaomi HyperOS के लिए क्रॉस-प्लेटफ़ॉर्म (Windows · macOS · Linux) KernelSU-Next + SUSFS इंस्टॉलर, सख्त डिवाइस मॉडल सुरक्षा के साथ।**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

[← English Documentation](../README.md) · [Русский](README.ru.md)

</div>

---

## 📥 त्वरित शुरुआत

1. **Fastboot से क्लीन HyperOS:** पहले Fastboot के ज़रिए साफ़ आधिकारिक HyperOS ROM फ्लैश करें।
2. **अनलॉक्ड बूटलोडर:** डिवाइस का बूटलोडर अनलॉक होना चाहिए।
3. **Android बूट करें और ADB चालू करें:** शुरुआती सेटअप पूरा करें, **Developer Options** (OS वर्ज़न पर 7 बार टैप) → **USB Debugging** चालू करें → USB से जोड़ें और **"Always allow from this computer"** स्वीकार करें।
4. इंस्टॉलर चलाएँ:

* **Windows:** `install.bat`
* **Linux / macOS:** `./install.sh`
---

## ⚙️ सभी कमांड और फ़्लैग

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

## 💖 प्रोजेक्ट का समर्थन करें

* 💳 **International Card (Mastercard):** `5324 1030 0026 8490`
* 💳 **Russian Card (МИР):** `2204 3206 8152 8073`
* 🌐 **Support Page:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **[DONATE.md](../DONATE.md)**

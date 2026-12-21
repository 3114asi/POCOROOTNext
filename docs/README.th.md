<div align="center">

# 🛡️ POCOROOTNext — ชุดเครื่องมือ Root, Debloat และ Play Integrity ในคลิกเดียว

**ตัวติดตั้งข้ามแพลตฟอร์ม (Windows · macOS · Linux) สำหรับ POCO และ Xiaomi HyperOS พร้อม KernelSU-Next, SUSFS 2.3.0 และระบบป้องกันรุ่นผิดพลาด**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

[← English Documentation](../README.md) · [Русский](README.ru.md)

</div>

---

## 📥 เริ่มต้นอย่างรวดเร็ว

1. **ติดตั้ง HyperOS แบบคลีนผ่าน Fastboot:** แฟลชรอม HyperOS ทางการแบบคลีนผ่าน Fastboot ก่อน
2. **ปลดล็อก Bootloader แล้ว:** ต้องปลดล็อก Bootloader ก่อน
3. **เปิดเข้า Android และเปิด ADB:** ข้ามการตั้งค่าเริ่มต้น เปิด **ตัวเลือกนักพัฒนา** (แตะเวอร์ชัน OS 7 ครั้ง) → เปิด **การแก้ไขข้อบกพร่อง USB** → เชื่อมต่อสาย USB และกด **"อนุญาตจากคอมพิวเตอร์เครื่องนี้เสมอ"**
4. รันคำสั่ง:

* **Windows:** `install.bat`
* **Linux / macOS:** `./install.sh`
---

## ⚙️ คำสั่งและแฟล็กทั้งหมด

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

## 💖 สนับสนุนโปรเจกต์

* 💳 **International Card (Mastercard):** `5324 1030 0026 8490`
* 💳 **Russian Card (МИР):** `2204 3206 8152 8073`
* 🌐 **Support Page:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **[DONATE.md](../DONATE.md)**

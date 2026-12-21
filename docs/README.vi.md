<div align="center">

# 🛡️ POCOROOTNext — Bộ Cài Đặt Root Sạch, Debloat & Play Integrity Một Chạm

**Công cụ đa nền tảng (Windows · macOS · Linux) cho POCO & Xiaomi HyperOS với KernelSU-Next, SUSFS 2.3.0 và khóa bảo vệ đúng model máy.**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

[← English Documentation](../README.md) · [Русский](README.ru.md)

</div>

---

## 📥 Bắt Đầu Nhanh

1. **Cài sạch HyperOS qua Fastboot:** Trước tiên hãy flash ROM HyperOS chính thức sạch qua Fastboot.
2. **Đã mở khóa Bootloader:** Bootloader phải được mở khóa (Unlocked).
3. **Vào Android và bật ADB:** Bỏ qua thiết lập ban đầu, bật **Tùy chọn nhà phát triển** (chạm 7 lần vào phiên bản OS) → bật **Gỡ lỗi USB** → kết nối cáp USB và chọn **"Luôn cho phép từ máy tính này"**.
4. Chạy cài đặt:

* **Windows:** `install.bat`
* **Linux / macOS:** `./install.sh`
---

## ⚙️ Danh Sách Lệnh & Cờ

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

## 💖 Ủng Hộ Dự Án

* 💳 **International Card (Mastercard):** `5324 1030 0026 8490`
* 💳 **Russian Card (МИР):** `2204 3206 8152 8073`
* 🌐 **Support Page:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **[DONATE.md](../DONATE.md)**

<div align="center">

# 🛡️ POCOROOTNext — 一鍵純淨 Root、精簡與 Play Integrity 套件

**跨平台 (Windows · macOS · Linux) POCO / Xiaomi HyperOS 自動 Root、去廣告精簡與檢測隱藏工具，內建嚴格機型校驗。**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

[← English Documentation](../README.md) · [Русский](README.ru.md)

</div>

---

## 📥 快速開始

1. **Fastboot 線刷純淨 HyperOS：** 請先透過 Fastboot 線刷乾淨的官方 HyperOS 韌體。
2. **已解鎖 Bootloader：** 裝置 Bootloader 必須已解鎖。
3. **進入系統並開啟 ADB：** 快速略過開機設定，連點 **OS 版本 7 次** 開啟 **開發人員選項** → 開啟 **USB 偵錯** → 連接電腦並在手機上確認 **「一律允許透過這台電腦進行偵錯」**。
4. 執行自動腳本：

* **Windows:** `install.bat`
* **Linux / macOS:** `./install.sh`
---

## ⚙️ 所有命令與參數說明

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

## 💖 支持專案

* 💳 **International Card (Mastercard):** `5324 1030 0026 8490`
* 💳 **Russian Card (МИР):** `2204 3206 8152 8073`
* 🌐 **Support Page:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **[DONATE.md](../DONATE.md)**

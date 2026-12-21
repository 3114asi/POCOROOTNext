<div align="center">

# 🛡️ POCOROOTNext — 一键纯净 Root、精简与 Play Integrity 套件

**跨平台 (Windows · macOS · Linux) POCO / Xiaomi HyperOS 自动 Root、去广告精简与检测隐藏工具，内置严格机型校验。**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

[← English Documentation](../README.md) · [Русский](README.ru.md)

</div>

---

## 📥 快速开始

1. **Fastboot 线刷纯净 HyperOS：** 请先通过 Fastboot 线刷干净的官方 HyperOS 固件。
2. **已解锁 Bootloader：** 设备 Bootloader 必须已解锁。
3. **进入系统并开启 ADB：** 快速跳过开机向导，连续点击 **OS 版本 7 次** 开启 **开发者选项** → 开启 **USB 调试** → 连接电脑并在手机上确认 **“一律允许使用这台计算机进行调试”**。
4. 运行自动脚本：

* **Windows:** `install.bat`
* **Linux / macOS:** `./install.sh`
---

## ⚙️ 所有命令与参数说明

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

## 💖 支持项目

* 💳 **International Card (Mastercard):** `5324 1030 0026 8490`
* 💳 **Russian Card (МИР):** `2204 3206 8152 8073`
* 🌐 **Support Page:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **[DONATE.md](../DONATE.md)**

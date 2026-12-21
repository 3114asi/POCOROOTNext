<div align="center">

# 🛡️ POCOROOTNext — ワンクリック Root・Debloat・Play Integrity スイート

**Windows・macOS・Linux 対応の POCO / Xiaomi HyperOS 用自動セットアップツール（KernelSU-Next + SUSFS 2.3.0、誤フラッシュ防止機能付き）。**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

[← English Documentation](../README.md) · [Русский](README.ru.md)

</div>

---

## 📥 クイックスタート

1. **Fastboot でクリーンな HyperOS を導入:** 先に公式 Fastboot ROM をクリーンフラッシュしてください。
2. **ブートローダー アンロック済み:** Bootloader がアンロックされている必要があります。
3. **Android を起動して ADB を有効化:** 初期設定をスキップして進み、**開発者向けオプション**（OSバージョンを7回タップ）→ **USB デバッグ** をオン → USB接続して **「このパソコンからの USB デバッグを常に許可する」** を許可してください。
4. 実行:

* **Windows:** `install.bat`
* **Linux / macOS:** `./install.sh`
---

## ⚙️ コマンド・フラグ一覧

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

## 💖 プロジェクトを支援

* 💳 **International Card (Mastercard):** `5324 1030 0026 8490`
* 💳 **Russian Card (МИР):** `2204 3206 8152 8073`
* 🌐 **Support Page:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **[DONATE.md](../DONATE.md)**

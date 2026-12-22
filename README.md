<div align="center">

# 🛡️ POCOROOTNext — One-Click Clean Root, Debloat & Play Integrity Suite

**Automated, cross-platform (Windows · macOS · Linux) root, debloat, module stack, and detector hardening for POCO & Xiaomi HyperOS devices — with strict model-verification guards.**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%7C%203%20%7C%202-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Languages](https://img.shields.io/badge/Docs-20%20Languages-purple?style=for-the-badge)](#-20-languages)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](DONATE.md)

🌐 **Read in your language (20 Languages):**
**English** · [Русский](docs/README.ru.md) · [简体中文](docs/README.zh-CN.md) · [繁體中文](docs/README.zh-TW.md) · [Español](docs/README.es.md) · [Português](docs/README.pt-BR.md) · [Bahasa Indonesia](docs/README.id.md) · [Türkçe](docs/README.tr.md) · [हिन्दी](docs/README.hi.md) · [العربية](docs/README.ar.md) · [Tiếng Việt](docs/README.vi.md) · [ไทย](docs/README.th.md) · [Deutsch](docs/README.de.md) · [Français](docs/README.fr.md) · [Italiano](docs/README.it.md) · [Polski](docs/README.pl.md) · [Українська](docs/README.uk.md) · [日本語](docs/README.ja.md) · [한국어](docs/README.ko.md) · [فارسی](docs/README.fa.md)

<br/>

<img src="assets/poster.png" alt="POCOROOTNext — One-Click Clean Root, Debloat & Play Integrity Suite" width="640" />

</div>

---

## ✨ Why POCOROOTNext?

Setting up a freshly flashed **POCO / Xiaomi HyperOS** smartphone manually takes hours of error-prone steps: patching `init_boot.img`, flashing the right A/B slot, removing ads and bloatware without breaking HyperOS System Updater, installing Zygisk + Vector + HMA-OSS + Integrity-Box + SUSFS, and tuning dozens of hidden flags.

**POCOROOTNext** turns the entire clean-install workflow into **one safe, automated command**:

* 🛡️ **Zero-Brick Model Guard:** Before flashing or modifying anything, `device_guard.py` checks `fastboot getvar product` and `adb getprop ro.product.device` against the selected profile (e.g. `HOS4` → `onyx`). Flashing an image from the wrong phone is **impossible**.
* 💻 **Truly Cross-Platform:** Pure Python 3 standard-library orchestrator (`core/pocoroot.py`) with `install.bat` (Windows) and `install.sh` (Linux / macOS).
* 🧹 **Base Minimum Only:** Keeps **100% of standard Xiaomi/Google apps** (Updater, Cleaner, Xiaomi Dialer & Messages, Gallery, Camera, Play Store) while removing ads, MSA, analytics, and unknown ROM preload apps (whitelist filter).
* 🧩 **Full Module & Detector Stack:** Installs and configures **KernelSU-Next (uapi 6)**, **SUSFS 2.3.0**, **Hybrid-Mount**, **Zygisk-Next**, **Vector**, **HMA-OSS**, **Integrity-Box**, **Keybox AutoPilot**, **iOS Font**, and **POCOCNLauncher**.
* 🎨 **Modern CLI + Full HOSF7 Visual Look:** Colored Unicode terminal UI with live download progress bars (`speed` & `ETA`), plus automatic **Island Wallpaper**, **AOD/Lockscreen** (no camera shortcut), **Liquid Glass Blur**, **iOS Font**, **Clean 4×6 Desktop Layout** (compact bottom search pill), **USB Stay-Awake**, **High-Volume Bypass**, and **Power-Button Torch & Menu**.
* ⚡ **Instant Zero-Pause OTA Auto-Patcher:** Automatically detects when HyperOS finishes writing an OTA to the inactive A/B slot and patches it with KernelSU-Next **immediately before reboot** (`service.d/zz-ota-autopatch.sh`), plus heals launcher cache and settings on first boot (`boot-completed.d/zz-pocoroot-ota-heal.sh`).

---

## 🔥 Before vs. After

| Feature | Stock HyperOS Global / RU | 🛡️ **POCOROOTNext** |
| :--- | :---: | :---: |
| **Root & Kernel Hiding** | ❌ None | ✅ **KernelSU-Next LKM + SUSFS 2.3.0** |
| **Play Integrity & Detectors** | ❌ Fails on unlocked bootloader | ✅ **Integrity-Box + PIF + HMA-OSS + SUSFS** |
| **System Ads & Bloatware** | 📢 MSA, Analytics, Games | 🧹 **100% Cleaned (Reversible, Standard Apps Kept)** |
| **Standard HyperOS Tweaks** | ⚠️ Safe volume warnings, background nag | ⚙️ **Auto-tuned (Volume, Nav Bar, Notifications, Torch)** |
| **Wrong-Device Flash Protection** | ❌ Manual risk | 🛡️ **Strict `codename` + OS Guard in Fastboot & ADB** |
| **Host OS Support** | Linux bash scripts | 💻 **Windows (`install.bat`), macOS & Linux (`install.sh`)** |

---

## 📦 Universal OS Profiles & Device Support (`profiles/`)

**POCOROOTNext** uses universal HyperOS profiles (`HOS4`, `HOS3`, `HOS2`) that auto-detect your POCO model (`codename`), kernel KMI (`uname -r`), and flash partition (`init_boot` on Android 13+ GKI or `boot` on older devices):

| Profile ID | OS / Android | Target Devices | Root / KMI | Status |
| :--- | :--- | :--- | :--- | :---: |
| **`HOS4`** | **HyperOS 4** (`OS4.*` / Android 17) | **All POCO on HOS4** *(tested on POCO F7 `onyx`)* | KSU-Next v3.4.2 uapi 6 + SUSFS 2.3.0 (auto KMI) | ✅ Ready |
| **`HOS3`** | **HyperOS 3** (`OS3.*` / Android 15–16) | **All POCO on HOS3** *(auto-synced `init_boot`/`boot`)* | KSU-Next v3.4.2 uapi 6 + SUSFS 2.3.0 (auto KMI) | ✅ Ready |
| **`HOS2`** | **HyperOS 2** (`OS2.*` / Android 14–15) | **All POCO on HOS2** *(auto-synced `init_boot`/`boot`)* | KSU-Next v3.4.2 uapi 6 + SUSFS 2.3.0 (auto KMI) | ✅ Ready |
| `_template` | *Custom HyperOS* | *Any POCO / Xiaomi* | Extensible profile template | 🧩 Template |

> 💡 **Using another POCO?** Just connect it in ADB mode and run `install.bat` / `./install.sh`! `sync_boots.py` automatically syncs stock `init_boot`/`boot` images for POCO `OS4`/`OS3`/`OS2` devices into the `boots` release, or you can pass your own stock image/ROM via `--patch-boot <path>`.

---

## 📥 Quick Start (Windows · macOS · Linux)

### ⚠️ Before You Start (Required)
1. **Clean HyperOS via Fastboot:** Flash a clean official HyperOS Fastboot ROM first (so no old root modules or conflicting settings remain).
2. **Unlocked Bootloader:** Your device bootloader must be unlocked.
3. **Boot into Android & Enable ADB:**
   * Complete the initial setup screen (you can skip Wi-Fi and accounts).
   * Open **Settings → About phone** and tap **OS version** 7 times until *"You are now a developer"* appears.
   * Open **Settings → Additional settings → Developer options** and turn on **USB debugging**.
   * Connect the phone to your PC via USB and tap **"Always allow from this computer"** on the phone screen.

### 1. Download & Extract
Download the release archive for your device (e.g. `POCOROOTNext-HOS4.zip`) from [**GitHub Releases**](https://github.com/3114asi/POCOROOTNext/releases) and extract it, or clone this repository:
```bash
git clone https://github.com/3114asi/POCOROOTNext.git
cd POCOROOTNext
```

### 2. Run Automated Setup
Keep the phone unlocked and connected in **Android (ADB mode)**, then run:

* **Windows:**
  ```bat
  install.bat
  ```
* **Linux / macOS:**
  ```bash
  ./install.sh
  ```

> 💡 The script will automatically download and patch `init_boot.img`, reboot into Fastboot to flash it, boot back into Android, remove ads/bloatware, install all modules, apply settings, run a final debloat pass (catching any Play Store / GetApps background installs), and reboot once more. *(Do not disconnect the USB cable until the script prints `finished`.)*

### 3. Essential Flags
| Flag | What it does |
| :--- | :--- |
| *(no flags)* / `--auto` | Run full automated setup from Android (ADB): patch & flash `init_boot`, debloat, modules, settings, and detector hardening |
| `--check` | Read-only check of connected phone model, HyperOS version, root (`ksud`), and SUSFS |
| `--flash` | Verify codename & unlock state in Fastboot and flash `init_boot` |
| `--debloat` / `--debloat-restore` | Remove ads/MSA/preload bloatware (or restore removed system apps) |
| `--settings` | Re-apply visual, launcher, lockscreen, volume, and power-button settings |
| `--detectors` | Re-apply Play Integrity (IB/PIF/TSOSS), HMA, KSU features, and SUSFS rules |
| `--dry-run` | Preview actions without modifying the device *(see `--help` for advanced flags)* |

---

## 🌍 20 Languages

All documentation is available in **20 languages** (`en` fallback):
`en` · `ru` · `zh-CN` · `zh-TW` · `es` · `pt-BR` · `id` · `tr` · `hi` · `ar` · `vi` · `th` · `de` · `fr` · `it` · `pl` · `uk` · `ja` · `ko` · `fa`

---

## 💖 Support the Project

Behind **POCOROOTNext** are dozens of hours of kernel/LKM testing, Play Integrity debugging, cross-platform scripting, and maintaining 20-language documentation — **100% free and open-source with zero ads**.

> 💭 *Even a small contribution isn't just a transfer — it's a signal that our work saves you time every day, and the best motivation to support more POCO & Xiaomi devices.*

* 💳 **International Card (Mastercard):** `5324 1030 0026 8490` *(outside Russia)*
* 💳 **Russian Card (МИР):** `2204 3206 8152 8073` *(Russia)*
* 🌐 **Support Page:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **Full Details:** [DONATE.md](DONATE.md) (synced via [`donate.json`](donate.json)).

---

## ❓ FAQ & Technical Details

<details>
<summary><b>How does the wrong-device protection work?</b></summary>

Before flashing in Fastboot, `core/device_guard.py` queries `fastboot getvar product` and `fastboot getvar unlocked`. In ADB mode, it checks `ro.product.device`, `ro.product.vendor.device`, and `ro.mi.os.version.incremental`. If your connected phone does not match the profile's `codename` (e.g., `onyx` for `HOS4`), the script aborts immediately before any write operation.
</details>

<details>
<summary><b>Will debloating break HyperOS System App Updater, Dialer, or Play Store?</b></summary>

No. `config/debloat.keep` explicitly protects `com.xiaomi.discover` (System Apps Updater), `com.miui.cleaner`, `com.mi.globalminusscreen`, `com.android.contacts`, `com.android.incallui`, `com.android.mms`, `com.android.camera`, `com.miui.gallery`, `com.miui.securitycenter`, `com.android.vending`, and `com.google.android.gms`. Everything removed is also 100% reversible with `--debloat-restore`.
</details>

<details>
<summary><b>SEO Keywords & Supported Stack</b></summary>

`POCOROOTNext`, `POCO F7`, `onyx`, `HyperOS 4`, `HyperOS 3`, `Android 17`, `KernelSU-Next`, `SUSFS 2.3.0`, `init_boot.img`, `Zygisk-Next`, `Vector LSPosed`, `HMA-OSS`, `Hide My Applist`, `Integrity-Box`, `Play Integrity Fix`, `Keybox AutoPilot`, `Kknd Root Detector`, `Duck Detector`, `Key Attestation`, `Xiaomi Debloat`, `Windows`, `macOS`, `Linux`.
</details>

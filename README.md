<div align="center">

# 🛡️ POCOROOTNext — One-Click Clean Root, Debloat & Play Integrity Suite

**Automated, cross-platform (Windows · macOS · Linux) root, debloat, module stack, and detector hardening for POCO & Xiaomi HyperOS devices — with strict model-verification guards.**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Languages](https://img.shields.io/badge/Docs-20%20Languages-purple?style=for-the-badge)](#-20-languages)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](DONATE.md)

🌐 **Read in your language (20 Languages):**
**English** · [Русский](docs/README.ru.md) · [简体中文](docs/README.zh-CN.md) · [繁體中文](docs/README.zh-TW.md) · [Español](docs/README.es.md) · [Português](docs/README.pt-BR.md) · [Bahasa Indonesia](docs/README.id.md) · [Türkçe](docs/README.tr.md) · [हिन्दी](docs/README.hi.md) · [العربية](docs/README.ar.md) · [Tiếng Việt](docs/README.vi.md) · [ไทย](docs/README.th.md) · [Deutsch](docs/README.de.md) · [Français](docs/README.fr.md) · [Italiano](docs/README.it.md) · [Polski](docs/README.pl.md) · [Українська](docs/README.uk.md) · [日本語](docs/README.ja.md) · [한국어](docs/README.ko.md) · [فارسی](docs/README.fa.md)

</div>

---

## ✨ Why POCOROOTNext?

Setting up a freshly flashed **POCO / Xiaomi HyperOS** smartphone manually takes hours of error-prone steps: patching `init_boot.img`, flashing the right A/B slot, removing ads and bloatware without breaking HyperOS System Updater, installing Zygisk + Vector + HMA-OSS + Integrity-Box + SUSFS, and tuning dozens of hidden flags.

**POCOROOTNext** turns the entire clean-install workflow into **one safe, automated command**:

* 🛡️ **Zero-Brick Model Guard:** Before flashing or modifying anything, `device_guard.py` checks `fastboot getvar product` and `adb getprop ro.product.device` against the selected profile (e.g. `HOS4` → `onyx`). Flashing an image from the wrong phone is **impossible**.
* 💻 **Truly Cross-Platform:** Pure Python 3 standard-library orchestrator (`core/pocoroot.py`) with `install.bat` (Windows) and `install.sh` (Linux / macOS).
* 🧹 **Base Minimum Only:** Keeps **100% of standard Xiaomi/Google apps** (Updater, Cleaner, Xiaomi Dialer & Messages, Gallery, Camera, Play Store) while removing ads, MSA, analytics, Google Home/Dialer/Contacts/Messages, and preloaded games. Zero third-party personal bloat.
* 🧩 **Full Module & Detector Stack:** Installs and configures **KernelSU-Next (uapi 6)**, **SUSFS 2.3.0**, **Hybrid-Mount**, **Zygisk-Next**, **Vector**, **HMA-OSS**, **Integrity-Box**, **Keybox AutoPilot**, **VPN Hide**, **iOS Font**, and **POCOCNLauncher**.
* 🎨 **Modern CLI + Full HOSF7 Visual Look:** Colored Unicode terminal UI with live download progress bars (`speed` & `ETA`), plus automatic **Island Wallpaper**, **AOD/Lockscreen**, **Liquid Glass Blur**, **HyperIsland**, **iOS Font**, **Clean 4×6 Desktop Layout**, and **Power-Button Torch**.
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

## 📦 Device & OS Versioning (`profiles/`)

Every device and HyperOS branch has its own isolated profile with its own `boot` / `init_boot` image and hardware verification rules:

| Profile ID | Device | Codename | OS / Android | Root / KMI | Status |
| :--- | :--- | :---: | :--- | :--- | :---: |
| **`HOS4`** | **POCO F7** | `onyx` | **HyperOS 4** (`OS4.*` / Android 17) | KSU-Next v3.4.2 uapi 6 + SUSFS 2.3.0 (`android15-6.6`) | ✅ Ready |
| `_template` | *Any POCO / Xiaomi* | `custom` | HyperOS 3 / 4 | Extensible profile template | 🧩 Template |

> 💡 **Want to add another phone?** Copy `profiles/_template/` to `profiles/<MODEL>_HOS<VER>/`, set `codename` and `rom_prefix` in `profile.json`, and place the device's `init_boot.img` in `boot/`.

---

## 📥 Quick Start (Windows · macOS · Linux)

### 1. Download & Extract
Download the release archive for your device (e.g. `POCOROOTNext-HOS4.zip`) from [**GitHub Releases**](https://github.com/3114asi/POCOROOTNext/releases) and extract it, or clone this repository:
```bash
git clone https://github.com/3114asi/POCOROOTNext.git
cd POCOROOTNext
```

### 2. Run Automated Setup
Boot your phone into Android with **USB Debugging (ADB)** enabled (or custom recovery ADB) and connect it via USB *(use `--flash` in Fastboot only if you want to flash `init_boot.img` manually)*:

* **Windows:**
  ```bat
  install.bat --profile HOS4 --auto
  ```
* **Linux / macOS:**
  ```bash
  ./install.sh --profile HOS4 --auto
  ```

### 3. Useful Individual Commands & Flags
| Flag / Command | What it does |
| :--- | :--- |
| `--profile <ID>` | Select device profile manually (e.g. `HOS4`). Auto-detected if omitted. |
| `--list-profiles` | List all supported device & OS profiles |
| `--check` | Safely verify connected phone model, OS, root (`ksud`), and SUSFS (read-only) |
| `--pull-boot` | Dump stock `init_boot`/`boot` directly from the connected phone (root or custom recovery) and patch it with KSU-Next LKM |
| `--patch-boot <src>` | Patch a stock `init_boot.img`, extracted ROM folder, or Fastboot `.tgz` archive with KernelSU-Next LKM |
| `--flash` | Verify device codename & unlock state in Fastboot, detect active slot, and flash `init_boot` |
| `--debloat` / `--debloat-restore` | Remove ads/MSA/bloatware while keeping standard apps (or restore all removed apps) |
| `--userspace` | Push `ksud` and `ksu_susfs` binaries and enable SUSFS autoload |
| `--modules` | Install Hybrid-Mount, Zygisk-Next, Vector, HMA-OSS, Integrity-Box, Keybox AutoPilot, susfs4ksu, VPN Hide, iOS Font, POCOCNLauncher (auto-reboots to activate) |
| `--apps` | Install base minimum companion & Xposed APKs (KSU-Next, HMA-OSS, VPN Hide, HyperIsland, HideMockLocation) and configure HyperIsland |
| `--settings` | Apply full HOSF7 visual & UX stack (Island wallpaper, AOD/Lockscreen, Liquid Glass Blur, 4×6 desktop layout, swipe-down shade, no Google Discover, no categories/recents, power-button torch, safe volume, silence Permission Controller) |
| `--detectors` | Apply IB flags, PIF profile, HMA RW config, KSU features (`kernel_umount`, `selinux_hide`, `avc_spoof`), and SUSFS rules |
| `--lang <code >` | Override CLI language (20 languages, auto-detects host OS language with `en` fallback) |
| `--auto` | Run full automated clean-install pipeline starting from Android (ADB) to detector hardening |
| `--dry-run` | Preview all actions without modifying the connected device |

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

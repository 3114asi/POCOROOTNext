<div align="center">

# 🛡️ POCOROOTNext — ชุดเครื่องมือ Root, Debloat และ Play Integrity ในคลิกเดียว

**ตัวติดตั้งข้ามแพลตฟอร์ม (Windows · macOS · Linux) สำหรับ POCO และ Xiaomi HyperOS พร้อม KernelSU-Next, SUSFS 2.3.0 และระบบป้องกันรุ่นผิดพลาด**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

[← English Documentation](../README.md) · [Русский](README.ru.md)

</div>

---

## 📥 เริ่มต้นอย่างรวดเร็ว

1. ดาวน์โหลดไฟล์โปรไฟล์รุ่นของคุณ (เช่น `POCOROOTNext-POCOF7_HOS4.zip`) จาก GitHub Releases แล้วแตกไฟล์
2. เชื่อมต่อมือถือผ่าน USB (Fastboot หรือ USB Debugging)
3. รันคำสั่ง:

* **Windows:** `install.bat --profile POCOF7_HOS4 --auto`
* **Linux / macOS:** `./install.sh --profile POCOF7_HOS4 --auto`

---

## ⚙️ คำสั่งและแฟล็กทั้งหมด

| Flag / Command | Description |
| :--- | :--- |
| `--profile <ID>` | Select device profile manually (e.g. `POCOF7_HOS4`). Auto-detected if omitted. |
| `--list-profiles` | List all supported device & OS profiles. |
| `--check` | Read-only check: verifies device model, HyperOS version, `ksud`, and SUSFS. |
| `--patch-boot <init_boot.img>` | Patch stock `init_boot.img` with KernelSU-Next LKM (`ksuinit` + `kernelsu.ko`). |
| `--flash` | Verify device codename & unlock state in Fastboot and flash `init_boot` to active slot. |
| `--debloat` / `--debloat-restore` | Remove ads/MSA/bloatware while keeping standard apps (or restore all removed apps). |
| `--userspace` | Install `ksud` and `ksu_susfs` binaries and enable SUSFS autoload. |
| `--modules` | Install Hybrid-Mount, Zygisk-Next, Vector, HMA-OSS, Integrity-Box, Keybox AutoPilot, susfs4ksu, VPN Hide, POCOCNLauncher. |
| `--apps` | Install base minimum companion & Xposed APKs (KSU-Next, HMA-OSS, VPN Hide, HyperIsland, HideMockLocation). |
| `--settings` | Apply standard HyperOS tweaks (safe volume, no ads, power-button torch, silence Permission Controller nags). |
| `--detectors` | Apply IB flags, PIF profile, HMA RW config, KSU features (`kernel_umount`, `selinux_hide`, `avc_spoof`), and SUSFS rules. |
| `--auto` | Full automated clean-install pipeline from Fastboot/ADB to detector hardening. |
| `--dry-run` | Preview all actions without modifying the connected device. |

---

## 💖 สนับสนุนโปรเจกต์

* 💳 **International Card (Mastercard):** `5324 1030 0026 8490`
* 💳 **Russian Card (МИР):** `2204 3206 8152 8073`
* 🌐 **Support Page:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **[DONATE.md](../DONATE.md)**

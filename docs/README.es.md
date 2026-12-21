<div align="center">

# 🛡️ POCOROOTNext — Suite Root, Debloat y Play Integrity en Un Clic

**Instalador multiplataforma (Windows · macOS · Linux) para POCO y Xiaomi HyperOS con KernelSU-Next, SUSFS 2.3.0 y protección estricta contra flasheo erróneo.**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

[← English Documentation](../README.md) · [Русский](README.ru.md)

</div>

---

## 📥 Inicio Rápido

1. **HyperOS limpio por Fastboot:** Flashea primero una ROM oficial limpia de HyperOS por Fastboot.
2. **Bootloader desbloqueado:** El bootloader debe estar desbloqueado.
3. **Iniciar Android y activar ADB:** Completa la configuración inicial rápida, activa **Opciones de desarrollador** (7 toques en versión del SO) → activa **Depuración USB** → conecta por USB y acepta **«Permitir siempre desde esta computadora»**.
4. Ejecuta la instalación:

* **Windows:** `install.bat`
* **Linux / macOS:** `./install.sh`
---

## ⚙️ Comandos y Banderas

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

## 💖 Apoyar el Proyecto

* 💳 **International Card (Mastercard):** `5324 1030 0026 8490`
* 💳 **Russian Card (МИР):** `2204 3206 8152 8073`
* 🌐 **Support Page:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **[DONATE.md](../DONATE.md)**

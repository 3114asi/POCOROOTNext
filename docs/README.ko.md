<div align="center">

# 🛡️ POCOROOTNext — 원클릭 클린 루트, 디블로트 & Play Integrity 스위트

**Windows · macOS · Linux 지원 POCO / Xiaomi HyperOS 자동 설치 도구 (KernelSU-Next + SUSFS 2.3.0, 기기 모델 오작동 방지).**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

[← English Documentation](../README.md) · [Русский](README.ru.md)

</div>

---

## 📥 빠른 시작

1. **Fastboot 클린 HyperOS 설치:** 먼저 공식 HyperOS Fastboot ROM을 클린 플래시하세요.
2. **부트로더 언락(Unlocked):** 부트로더가 잠금 해제되어 있어야 합니다.
3. **Android 부팅 및 ADB 활성화:** 초기 설정을 빠르게 마친 뒤 **개발자 옵션**(OS 버전 7번 탭) → **USB 디버깅** 활성화 → PC와 USB 연결 후 **"이 컴퓨터에서 항상 허용"**을 승인하세요.
4. 실행:

* **Windows:** `install.bat`
* **Linux / macOS:** `./install.sh`
---

## ⚙️ 명령어 및 플래그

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

## 💖 프로젝트 후원

* 💳 **International Card (Mastercard):** `5324 1030 0026 8490`
* 💳 **Russian Card (МИР):** `2204 3206 8152 8073`
* 🌐 **Support Page:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **[DONATE.md](../DONATE.md)**

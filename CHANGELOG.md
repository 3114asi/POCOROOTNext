# Changelog

## v1.0.0 (2026-12-21)
- Initial public release of **POCOROOTNext**.
- Added cross-platform Python 3 orchestrator (`core/pocoroot.py`) with `install.sh` (Linux/macOS) and `install.bat` (Windows).
- Added universal OS profiles (`profiles/HOS4/`) with per-device boot directories (`profiles/HOS4/boots/<codename>/`), starting with `onyx` (POCO F7).
- Added strict hardware & OS verification (`core/device_guard.py`) in both Fastboot (`getvar product`) and ADB (`ro.product.device`, `ro.mi.os.version.incremental`) modes, with automatic HyperOS version detection.
- Added universal `--pull-boot` (dump & patch directly from connected device) and `--patch-boot` (supports `.img`, extracted ROM dir, or Fastboot `.tgz`/`.tar.gz`).
- Added instant zero-pause on-device OTA inactive-slot auto-patcher (`config/settings/ota-autopatch.sh` via `ksud boot-patch --ota --flash`) and post-OTA healer (`config/settings/ota-heal.sh`).
- Added 20-language host OS localization (`core/i18n.py`) with automatic `en` fallback and 20-language documentation (`docs/README.<lang>.md`).
- Added GitHub Pages support (`docs/donate.html`, `donate.json`, `DONATE.md`) and GitHub Actions release builder (`.github/workflows/release.yml`).

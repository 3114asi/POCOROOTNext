# Changelog

## v1.0.0 (2026-12-21)
- Initial public release of **POCOROOTNext**.
- Added cross-platform Python 3 orchestrator (`core/pocoroot.py`) with `install.sh` (Linux/macOS) and `install.bat` (Windows).
- Added strict hardware & OS verification (`core/device_guard.py`) in both Fastboot and ADB modes to prevent flashing wrong device images.
- Added `POCOF7_HOS4` profile (`onyx` / POCO F7 / HyperOS 4 / Android 17 / KernelSU-Next uapi 6 + SUSFS 2.3.0).
- Added clean base-minimum app manifest, standard HyperOS settings, safe debloat with protected system apps, full Zygisk/Vector/HMA-OSS/Integrity-Box/SUSFS detector stack.
- Added 20-language documentation and GitHub Pages support (`docs/donate.html`).

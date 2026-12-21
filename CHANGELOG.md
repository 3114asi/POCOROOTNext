# Changelog

## v1.0.0 (2026-12-21)
- Initial public release of **POCOROOTNext**.
- Added cross-platform Python 3 orchestrator (`core/pocoroot.py`) with `install.sh` (Linux/macOS) and `install.bat` (Windows), defaulting to `--auto` when invoked without flags.
- Added universal OS profiles (`profiles/HOS4/`) supporting any POCO device on HyperOS 4 without requiring pre-registered per-device metadata.
- Added strict hardware & OS verification (`core/device_guard.py`) in both Fastboot (`getvar product`) and ADB (`ro.product.device`, `ro.mi.os.version.incremental`) modes, with automatic HyperOS version detection.
- Added client-side boot patching (`core/boot_patcher.py`) with automatic `ksud`/`magiskboot` fetching, `--pull-boot` (ADB root/recovery), `--patch-boot` (`.img`/ROM/`.tgz`), and automatic 8 MB stock `init_boot` download from GitHub Release `boots`.
- Added automated GitHub Actions OTA sync (`.github/workflows/sync-boots.yml` + `tools/sync_boots.py`) that extracts 8 MB `init_boot.img` for all POCO HyperOS 3/4 devices via HTTP Range (`remotezip` + `payload.bin`) and publishes them to the `boots` release.
- Added automated GitHub Actions stack & docs updater (`.github/workflows/auto-update-stack.yml` + `tools/update_stack_versions.py`) that keeps `config/modules.lock`, `profiles/HOS4/profile.json`, `README.md`, and all 20-language docs synced with latest upstream KernelSU-Next, SUSFS, and module releases.
- Added default island wallpaper (`config/wallpaper/`) applied automatically in `--settings` and `--auto`, plus smart multi-asset release selection (`-release.zip`, `vpnhide-kmod-<kmi>`).
- Switched to KernelSU-Next `33455` (`uapi 6`, `v3.4.2-100-ga6c81fa4`) via `tools` release for Android 17 / `6.6.118` compatibility, embedded `allow_shell=1 force_feature=su_compat:1,shell_su_adb_only:0 bundled=1` in `init_boot`, added idempotent repeat-run check (`is_stack_installed`), and added CI integrity verification (`tools/verify_repo.py`, `.github/workflows/ci.yml`).
- Fixed explicit `/data/adb/ksud` invocation across all module/feature/profile commands on fresh devices and ensured `ksud` is always fetched in `cmd_install_userspace()`.
- Added automatic post-`hybrid_mount` reboot, `sys.boot_completed=1` check in `wait_for_adb()` (preventing `Android is Booting!` errors), atomic `.part` downloads with size verification, loud failure on missing required modules/settings, and a 19-test multi-layer suite (`tests/test_pocoroot.py`).
- Added automatic `ksud module risk disable/enable` around module installs, pre-created `/data/adb/Box-Brain/skip` + closed `stdin` for unattended `Integrity-Box` installation, and routed all CLI output through `core/i18n.py`.
- Added instant zero-pause on-device OTA inactive-slot auto-patcher (`config/settings/ota-autopatch.sh` via `ksud boot-patch --ota --flash`) and post-OTA healer (`config/settings/ota-heal.sh`).
- Added 20-language host OS localization (`core/i18n.py`) with automatic `en` fallback and 20-language documentation (`docs/README.<lang>.md`).
- Added GitHub Pages support (`docs/donate.html`, `donate.json`, `DONATE.md`) and GitHub Actions release builder (`.github/workflows/release.yml`).

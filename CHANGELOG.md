# Changelog

## v1.0.2 (2026-12-21)
- **Integrity-Box v54 Unattended Fix:** Added `_prepare_unattended_ib_zip()` in `core/pocoroot.py` to strip blocking `getevent -ql` volume-key prompts (`manage_safemode`, `manage_adblock`, `manage_bootloop_saver`) and cap `key.sh` at `timeout 20` before pushing `Integrity-Box` to the device, preventing 300s `ksud module install` timeouts on offline or fresh devices.
- **ADB-First `--auto` Guard:** `--auto` (default `./install.sh` / `install.bat` mode) now requires starting from Android (ADB) with USB Debugging authorized, instead of flashing in Fastboot and hanging when ADB is not yet enabled on a fresh ROM (`--flash` remains available for manual Fastboot flashing).
- **Power Menu Fix:** Fixed `power_button_long_press` in `core/pocoroot.py`, `zz-pocoroot-gestures.sh`, and `config/settings/ota-heal.sh` from `0` (`LONG_PRESS_POWER_NOTHING`) to `1` (`LONG_PRESS_POWER_GLOBAL_ACTIONS`) so long-pressing the power button reliably opens the power off / reboot menu.
- **Self-Healing & Retry Guard:** Added `verify_and_heal_settings()` in `core/pocoroot.py` (verifies `power_button_long_press=1`, `long_press_power_key=none`, `double_click_power_key=turn_on_torch`, `dumpsys window policy` `LONG_PRESS_POWER_GLOBAL_ACTIONS`, and `755` permissions on boot scripts, auto-healing any drift), automatic single-retry on transient ADB/step failures in `--auto`, and post-reboot final verification.
- **Regression Checks:** Added `power_button_long_press 1` invariant check in `tools/verify_repo.py` and `test_verify_and_heal_settings_fixes_power_button_drift` in `tests/test_pocoroot.py`.

## v1.0.1 (2026-12-21)
- **Desktop & Search Bar:** Updated `config/desktop/launcher4x6.db` (`Apps` folder, 2-icon dock: Phone & Messages) and added `config/desktop/search-bar.env` (`home_screen_search_bar_sp_mirror=2` compact search pill); `core/pocoroot.py` applies both automatically.
- **Lockscreen & Wallpaper Fix:** Added `config/wallpaper/theme_magic.tgz` (`crop_subject`, `image/*`, `data/*`) + `wallpaper_orig`/`wallpaper_lock_orig` restoration in `core/pocoroot.py`, and synced `config/lockscreen/` so `MiuiKeyguardPictorialWallpaper` never renders black (`alpha=0.0`).
- **Power Button Fix:** Fixed `config/settings/ota-heal.sh` (`double_click_power_key turn_on_torch`, `long_press_power_key none`, `power_button_very_long_press 0`) and added delayed (15s) boot guard in `zz-pocoroot-gestures.sh` so HyperOS 4 does not reset double-press to `torch`.
- **Module Self-Healing:** `cmd_modules()` now automatically ensures `/data/adb/zygisksu`, sets `755` on module `.sh` scripts, clears stale `.injecting`/`.abort_msg`/`disable`, restores `service.d/tricky.sh` for Integrity-Box, and restores `sources.conf` for Keybox AutoPilot.
- **Removed Optional Apps:** Removed HyperIsland, VPN Hide (`vpnhide_kmod`), and HideMockLocation from `config/apps.manifest` and `config/modules.lock`.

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

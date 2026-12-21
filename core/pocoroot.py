#!/usr/bin/env python3
"""POCOROOTNext — Cross-platform automated root, debloat, module & detector installer."""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path
from typing import Any

CORE_DIR = Path(__file__).resolve().parent
REPO_ROOT = CORE_DIR.parent
sys.path.insert(0, str(CORE_DIR))

from adb_fastboot import (  # noqa: E402
    adb_available,
    adb_has_root,
    adb_shell,
    fastboot_available,
    find_tool,
    run_cmd,
    wait_for_adb,
)
from boot_patcher import patch_init_boot  # noqa: E402
from device_guard import (  # noqa: E402
    DeviceMismatchError,
    auto_detect_profile,
    list_profiles,
    load_profile,
    verify_adb,
    verify_fastboot,
)


def log(msg: str) -> None:
    print(f"[*] {msg}")


def ok(msg: str) -> None:
    print(f"[+] {msg}")


def warn(msg: str) -> None:
    print(f"[!] {msg}")


def die(msg: str, code: int = 1) -> None:
    print(f"[-] {msg}", file=sys.stderr)
    raise SystemExit(code)


def resolve_profile(profile_id: str | None, adb_bin: str, fastboot_bin: str) -> dict[str, Any]:
    profiles_dir = REPO_ROOT / "profiles"
    if profile_id:
        pdir = profiles_dir / profile_id
        return load_profile(pdir)
    return auto_detect_profile(profiles_dir, adb_bin, fastboot_bin)


def cmd_list_profiles() -> None:
    profiles = list_profiles(REPO_ROOT / "profiles")
    if not profiles:
        warn("No profiles found.")
        return
    print(f"{'PROFILE':<18} {'MODEL':<16} {'CODENAME':<10} {'OS':<14} {'ANDROID'}")
    print("-" * 68)
    for p in profiles:
        print(
            f"{p['id']:<18} {p['device']['model']:<16} "
            f"{p['device']['codename']:<10} {p['os']['name']:<14} {p['os']['android']}"
        )


def cmd_check(profile: dict[str, Any], adb_bin: str, fastboot_bin: str) -> None:
    if fastboot_available(fastboot_bin):
        info = verify_fastboot(fastboot_bin, profile, require_unlocked=False)
        ok(f"Fastboot verified: product={info['product']} unlocked={info['unlocked']} slot={info['slot']}")
        return

    if not adb_available(adb_bin):
        die("No device connected in ADB or Fastboot mode.")

    info = verify_adb(adb_bin, profile, strict_os=False)
    ok(f"ADB verified: device={info['device']} model={info['model']} os={info['os_version']} android={info['android']}")
    log(f"Kernel: {info['kernel']}")
    if adb_has_root(adb_bin):
        ksud_ver = adb_shell(adb_bin, "/data/adb/ksud -V || ksud -V", su=True, check=False)
        susfs_ver = adb_shell(adb_bin, "ksud susfs version", su=True, check=False)
        ok(f"Root active: ksud={ksud_ver or 'unknown'} susfs={susfs_ver or 'n/a'}")
    else:
        warn("Root (su) is not active yet.")


def cmd_flash(profile: dict[str, Any], fastboot_bin: str, *, dry_run: bool = False) -> None:
    if not fastboot_available(fastboot_bin):
        die("Device must be in Fastboot mode to flash boot/init_boot.")

    fb_info = verify_fastboot(fastboot_bin, profile, require_unlocked=True)
    slot = fb_info.get("slot") or "a"
    boot_cfg = profile["boot"]
    partition = boot_cfg.get("flash_partition", "init_boot")
    target_part = f"{partition}_{slot}" if slot in ("a", "b") else partition

    boot_img = REPO_ROOT / profile["_dir"] / "boot" / boot_cfg["patched_image"]
    if not boot_img.is_file():
        die(
            f"Patched boot image not found: {boot_img}\n"
            "Download the pre-built profile release ZIP or generate it with:\n"
            f"  --patch-boot <path/to/stock_{partition}.img>"
        )

    ok(f"Device verified: {fb_info['product']} (unlocked={fb_info['unlocked']}, slot={slot})")
    log(f"Flashing {boot_img.name} -> {target_part}")
    if dry_run:
        log(f"[DRY-RUN] {fastboot_bin} flash {target_part} {boot_img}")
        return

    run_cmd([fastboot_bin, "flash", target_part, str(boot_img)], check=True, capture=False)
    ok(f"Flashed {target_part}. Rebooting device...")
    run_cmd([fastboot_bin, "reboot"], check=True, capture=False)


def _read_lines(path: Path) -> list[str]:
    if not path.is_file():
        return []
    lines = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line and not line.startswith("#"):
            lines.append(line)
    return lines


def cmd_debloat(profile: dict[str, Any], adb_bin: str, *, restore: bool = False, dry_run: bool = False) -> None:
    verify_adb(adb_bin, profile, strict_os=False)
    keep = set(_read_lines(REPO_ROOT / "config" / "debloat.keep"))
    pkgs = (
        _read_lines(REPO_ROOT / "config" / "debloat-system.txt")
        + _read_lines(REPO_ROOT / "config" / "debloat-user.txt")
    )
    targets = [p for p in pkgs if p not in keep]

    installed_raw = adb_shell(adb_bin, "pm list packages", check=True)
    installed = {line.replace("package:", "").strip() for line in installed_raw.splitlines()}

    if restore:
        for pkg in targets:
            if pkg not in installed:
                log(f"Restoring {pkg}...")
                if not dry_run:
                    adb_shell(adb_bin, f"pm install-existing --user 0 {pkg}", check=False)
        for req in sorted(keep):
            if req not in installed:
                if not dry_run:
                    adb_shell(adb_bin, f"pm install-existing --user 0 {req}", check=False)
        ok("Debloat restore completed.")
        return

    removed = 0
    for pkg in targets:
        if pkg in installed:
            if dry_run:
                log(f"[DRY-RUN] Would uninstall: {pkg}")
            else:
                res = run_cmd([adb_bin, "shell", "pm", "uninstall", "-k", "--user", "0", pkg], check=False)
                if res.returncode == 0:
                    removed += 1
                    print(f"  - {pkg}")

    if not dry_run:
        # Ensure essential Xiaomi system components remain intact
        for essential in ("com.xiaomi.discover", "com.miui.cleaner", "com.android.contacts", "com.android.incallui", "com.android.mms"):
            if essential not in installed:
                adb_shell(adb_bin, f"pm install-existing --user 0 {essential}", check=False)
        if adb_has_root(adb_bin):
            adb_shell(adb_bin, "settings put global personalized_ad_enabled 0", su=True, check=False)
            adb_shell(adb_bin, "settings put global com.miui.home.setting_recommend_app 0", su=True, check=False)
        ok(f"Debloat complete: {removed} packages removed (standard apps preserved).")


def _download_github_asset(repo: str, ext: str, dest_dir: Path) -> Path | None:
    api_url = f"https://api.github.com/repos/{repo}/releases/latest"
    try:
        req = urllib.request.Request(api_url, headers={"User-Agent": "POCOROOTNext/1.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        for asset in data.get("assets", []):
            name = asset.get("name", "")
            if name.endswith(ext):
                url = asset["browser_download_url"]
                out = dest_dir / name
                log(f"Downloading {repo}: {name}")
                urllib.request.urlretrieve(url, out)
                return out
    except Exception as exc:
        warn(f"Failed to download from github:{repo}: {exc}")
    return None


def cmd_install_userspace(profile: dict[str, Any], adb_bin: str) -> None:
    verify_adb(adb_bin, profile, strict_os=False)
    if not adb_has_root(adb_bin):
        die("Root (su) is required. Flash patched init_boot.img and reboot first.")

    userspace_dir = REPO_ROOT / "userspace"
    ksud_bin = userspace_dir / "ksud-uapi6-arm64"
    susfs_bin = userspace_dir / "ksu_susfs-arm64"
    kmi = profile["os"].get("kernel_kmi", "android15-6.6")

    if ksud_bin.is_file():
        run_cmd([adb_bin, "push", str(ksud_bin), "/data/local/tmp/ksud"], check=True)
        adb_shell(
            adb_bin,
            "mkdir -p /data/adb/ksu/bin && cp /data/local/tmp/ksud /data/adb/ksud && chmod 755 /data/adb/ksud && rm -f /data/local/tmp/ksud",
            su=True,
        )
        adb_shell(adb_bin, f"/data/adb/ksud susfs autoload enable --kmi {kmi} || true", su=True, check=False)
        ok("Installed ksud + enabled SUSFS autoload.")
    else:
        warn(f"Optional binary not found locally: {ksud_bin} (using device ksud if present).")

    if susfs_bin.is_file():
        run_cmd([adb_bin, "push", str(susfs_bin), "/data/local/tmp/ksu_susfs"], check=True)
        adb_shell(
            adb_bin,
            "mkdir -p /data/adb/ksu/bin && cp /data/local/tmp/ksu_susfs /data/adb/ksu/bin/ksu_susfs && chmod 755 /data/adb/ksu/bin/ksu_susfs && rm -f /data/local/tmp/ksu_susfs",
            su=True,
        )
        ok("Installed ksu_susfs.")


def cmd_modules(profile: dict[str, Any], adb_bin: str, *, dry_run: bool = False) -> None:
    verify_adb(adb_bin, profile, strict_os=False)
    if not adb_has_root(adb_bin):
        die("Root (su) is required to install KSU modules.")

    mod_dir = REPO_ROOT / "userspace" / "modules"
    mod_dir.mkdir(parents=True, exist_ok=True)
    installed_json = adb_shell(adb_bin, "ksud module list", su=True, check=False)

    for line in _read_lines(REPO_ROOT / "config" / "modules.lock"):
        parts = line.split("|")
        if len(parts) < 5:
            continue
        mod_id, ver, src, _phase, req = parts[:5]
        if f'"{mod_id}"' in installed_json:
            ok(f"Module {mod_id}: already installed")
            continue

        zip_path: Path | None = None
        if src.startswith("local:"):
            candidate = REPO_ROOT / src.removeprefix("local:")
            if candidate.is_file():
                zip_path = candidate
        elif src.startswith("github:"):
            repo = src.removeprefix("github:")
            for local_zip in sorted(mod_dir.glob("*.zip")):
                try:
                    with zipfile.ZipFile(local_zip) as zf:
                        prop = zf.read("module.prop").decode("utf-8", errors="ignore")
                        if f"id={mod_id}" in prop:
                            zip_path = local_zip
                            break
                except Exception:
                    continue
            if zip_path is None and not dry_run:
                zip_path = _download_github_asset(repo, ".zip", mod_dir)

        if zip_path is None:
            msg = f"Module {mod_id} ({ver}) archive missing ({src})"
            if req == "1":
                warn(msg)
            else:
                log(f"Skipping optional {msg}")
            continue

        if dry_run:
            log(f"[DRY-RUN] Would install module {mod_id} from {zip_path.name}")
            continue

        remote_zip = f"/data/local/tmp/{zip_path.name}"
        run_cmd([adb_bin, "push", str(zip_path), remote_zip], check=True)
        adb_shell(adb_bin, f"ksud module install '{remote_zip}' && rm -f '{remote_zip}'", su=True)
        ok(f"Installed module {mod_id} ({zip_path.name})")


def cmd_xposed_and_apps(profile: dict[str, Any], adb_bin: str, *, dry_run: bool = False) -> None:
    verify_adb(adb_bin, profile, strict_os=False)
    apps_dir = REPO_ROOT / "userspace" / "apps"
    apps_dir.mkdir(parents=True, exist_ok=True)
    installed_pkgs = adb_shell(adb_bin, "pm list packages", check=True)

    for line in _read_lines(REPO_ROOT / "config" / "apps.manifest"):
        parts = line.split("|")
        if len(parts) < 3:
            continue
        pkg, src_type, src_val = parts[:3]
        if f"package:{pkg}" in installed_pkgs:
            ok(f"App {pkg}: already installed")
            continue

        apk_path: Path | None = None
        if src_type == "local":
            candidate = REPO_ROOT / src_val
            if candidate.is_file():
                apk_path = candidate
        elif src_type == "github":
            apk_path = _download_github_asset(src_val, ".apk", apps_dir)

        if apk_path is None:
            warn(f"App {pkg} not found locally ({src_val}); install manually if needed.")
            continue

        if dry_run:
            log(f"[DRY-RUN] Would install APK {apk_path.name} ({pkg})")
            continue

        run_cmd([adb_bin, "install", "-r", "--no-incremental", str(apk_path)], check=True)
        ok(f"Installed {pkg} ({apk_path.name})")


def cmd_settings(profile: dict[str, Any], adb_bin: str, *, dry_run: bool = False) -> None:
    verify_adb(adb_bin, profile, strict_os=False)
    if not adb_has_root(adb_bin):
        die("Root (su) is required to apply system settings.")

    cmds = [
        # 1. Disable safe volume warnings
        "settings put global audio_safe_volume_state 2",
        "settings put global bt_on_boot_safety_volume 0",
        # 2. Disable personalized ads
        "settings put global personalized_ad_enabled 0",
        "settings put global com.miui.home.setting_recommend_app 0",
        # 3. Power button double-press -> flashlight
        "settings put system double_click_power_key torch",
        # 4. Disable Permission Controller background location & Safety Center notifications
        "cmd device_config override privacy bg_location_check_is_enabled false",
        "cmd device_config override privacy safety_center_notifications_enabled false",
        "am force-stop com.google.android.permissioncontroller",
    ]

    if dry_run:
        for c in cmds:
            log(f"[DRY-RUN] su: {c}")
        return

    for c in cmds:
        adb_shell(adb_bin, c, su=True, check=False)

    # Install boot script for volume safety persistence
    vol_script = REPO_ROOT / "config" / "settings" / "volume-safety.sh"
    if vol_script.is_file():
        run_cmd([adb_bin, "push", str(vol_script), "/data/local/tmp/zz-volume-safety.sh"], check=True)
        adb_shell(
            adb_bin,
            "mkdir -p /data/adb/service.d && cp /data/local/tmp/zz-volume-safety.sh /data/adb/service.d/zz-volume-safety.sh && chmod 755 /data/adb/service.d/zz-volume-safety.sh && rm -f /data/local/tmp/zz-volume-safety.sh",
            su=True,
        )

    ok("Standard HyperOS & Android settings applied.")


def cmd_detectors(profile: dict[str, Any], adb_bin: str, *, dry_run: bool = False) -> None:
    verify_adb(adb_bin, profile, strict_os=False)
    if not adb_has_root(adb_bin):
        die("Root (su) is required to apply detector hardening.")

    pdir = Path(profile["_dir"])
    if dry_run:
        log("[DRY-RUN] Would apply IB flags, PIF profile, HMA scope, KSU features, and SUSFS rules.")
        return

    # 1. Integrity-Box flags
    adb_shell(
        adb_bin,
        "mkdir -p /data/adb/Box-Brain/PIF && "
        "for f in skip NoLineageProp spoof-custom-rom-boot enablegms enablevending keep_pif autopilot; do touch /data/adb/Box-Brain/$f; done && "
        "rm -f /data/adb/Box-Brain/auto-key /data/adb/Box-Brain/hidehook /data/adb/Box-Brain/disablegms /data/adb/Box-Brain/disablevending",
        su=True,
        check=False,
    )

    # 2. PIF profile
    pif_file = pdir / "pif" / "custom.pif.prop"
    if pif_file.is_file():
        run_cmd([adb_bin, "push", str(pif_file), "/data/local/tmp/custom.pif.prop"], check=True)
        adb_shell(
            adb_bin,
            "[ -d /data/adb/modules/integrity-box ] && cp /data/local/tmp/custom.pif.prop /data/adb/modules/integrity-box/integrity.box.prop; "
            "[ -d /data/adb/modules/playintegrityfix ] && cp /data/local/tmp/custom.pif.prop /data/adb/modules/playintegrityfix/custom.pif.prop; "
            "rm -f /data/local/tmp/custom.pif.prop; am force-stop com.google.android.gms; am force-stop com.android.vending",
            su=True,
            check=False,
        )
        ok("Applied PIF profile.")

    # 3. KSU-Next persistent features & com.miui.home profile
    adb_shell(
        adb_bin,
        "ksud feature set kernel_umount 1; ksud feature set selinux_hide 1; ksud feature set avc_spoof 1; ksud feature save",
        su=True,
        check=False,
    )
    miui_prof = pdir / "ksu" / "miui-home-profile.json"
    if miui_prof.is_file():
        run_cmd([adb_bin, "push", str(miui_prof), "/data/local/tmp/miui-home-profile.json"], check=True)
        adb_shell(
            adb_bin,
            "ksud profile set /data/local/tmp/miui-home-profile.json; rm -f /data/local/tmp/miui-home-profile.json",
            su=True,
            check=False,
        )

    # 4. SUSFS spoof_uname + Vector dex2oat64 hide mount + sus_path
    adb_shell(
        adb_bin,
        "sed -i 's/^spoof_uname=.*/spoof_uname=2/' /data/adb/susfs4ksu/config.sh 2>/dev/null || true",
        su=True,
        check=False,
    )
    hide_vec = REPO_ROOT / "config" / "settings" / "susfs-hide-vector.sh"
    if hide_vec.is_file():
        run_cmd([adb_bin, "push", str(hide_vec), "/data/local/tmp/zz-susfs-hide-vector.sh"], check=True)
        adb_shell(
            adb_bin,
            "mkdir -p /data/adb/post-fs-data.d /data/adb/service.d && "
            "cp /data/local/tmp/zz-susfs-hide-vector.sh /data/adb/post-fs-data.d/zz-susfs-hide-vector.sh && "
            "cp /data/local/tmp/zz-susfs-hide-vector.sh /data/adb/service.d/zz-susfs-hide-vector.sh && "
            "chmod 755 /data/adb/post-fs-data.d/zz-susfs-hide-vector.sh /data/adb/service.d/zz-susfs-hide-vector.sh && "
            "sh /data/adb/service.d/zz-susfs-hide-vector.sh && rm -f /data/local/tmp/zz-susfs-hide-vector.sh",
            su=True,
            check=False,
        )

    sus_path = pdir / "detectors" / "kknd-sus_path.txt"
    if sus_path.is_file():
        run_cmd([adb_bin, "push", str(sus_path), "/data/local/tmp/sus_path.txt"], check=True)
        adb_shell(
            adb_bin,
            "mkdir -p /data/adb/susfs4ksu && cp /data/local/tmp/sus_path.txt /data/adb/susfs4ksu/sus_path.txt && chmod 644 /data/adb/susfs4ksu/sus_path.txt && rm -f /data/local/tmp/sus_path.txt",
            su=True,
            check=False,
        )

    # 5. HMA-OSS config RW permissions
    adb_shell(
        adb_bin,
        "for f in /data/misc/hide_my_applist_*/config.json; do [ -f \"$f\" ] && chown system:system \"$f\" && chmod 666 \"$f\"; done",
        su=True,
        check=False,
    )
    ok("Detector hardening applied (IB, PIF, KSU features, SUSFS, HMA).")


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="pocoroot",
        description="POCOROOTNext — Universal Cross-Platform Root, Debloat & Detector Installer for POCO / HyperOS",
    )
    parser.add_argument("--profile", help="Device profile ID (e.g. POCOF7_HOS4). Auto-detected if omitted.")
    parser.add_argument("--list-profiles", action="store_true", help="List available device profiles.")
    parser.add_argument("--check", action="store_true", help="Verify connected device model, OS, and root status.")
    parser.add_argument("--flash", action="store_true", help="Verify device model in Fastboot and flash patched boot/init_boot.")
    parser.add_argument("--patch-boot", metavar="STOCK_IMG", help="Patch a stock init_boot.img with KSU-Next LKM.")
    parser.add_argument("--debloat", action="store_true", help="Remove bloatware while preserving standard system apps.")
    parser.add_argument("--debloat-restore", action="store_true", help="Restore debloated system apps.")
    parser.add_argument("--userspace", action="store_true", help="Install ksud and ksu_susfs binaries.")
    parser.add_argument("--modules", action="store_true", help="Install full KSU-Next/SUSFS/Zygisk/IB module stack.")
    parser.add_argument("--apps", action="store_true", help="Install base minimum companion & Xposed APKs.")
    parser.add_argument("--settings", action="store_true", help="Apply standard HyperOS/Android settings.")
    parser.add_argument("--detectors", action="store_true", help="Apply Play Integrity, SUSFS, HMA, and KSU detector hardening.")
    parser.add_argument("--auto", action="store_true", help="Run full automated clean-install pipeline.")
    parser.add_argument("--dry-run", action="store_true", help="Show actions without modifying the device.")

    args = parser.parse_args()

    if args.list_profiles:
        cmd_list_profiles()
        return 0

    adb_bin = find_tool("adb", REPO_ROOT)
    fastboot_bin = find_tool("fastboot", REPO_ROOT)

    try:
        profile = resolve_profile(args.profile, adb_bin, fastboot_bin)
    except DeviceMismatchError as exc:
        die(str(exc), 2)

    log(f"Using profile: {profile['id']} ({profile['device']['model']} / {profile['os']['name']})")

    if args.patch_boot:
        ksud = REPO_ROOT / "userspace" / "ksud-uapi6-arm64"
        out_img = REPO_ROOT / profile["_dir"] / "boot" / profile["boot"]["patched_image"]
        patch_init_boot(Path(args.patch_boot), out_img, ksud, REPO_ROOT)
        ok(f"Patched boot image saved to: {out_img}")
        return 0

    if args.check:
        cmd_check(profile, adb_bin, fastboot_bin)
        return 0

    if args.flash:
        cmd_flash(profile, fastboot_bin, dry_run=args.dry_run)
        return 0

    if args.debloat or args.debloat_restore:
        cmd_debloat(profile, adb_bin, restore=args.debloat_restore, dry_run=args.dry_run)
    if args.userspace:
        cmd_install_userspace(profile, adb_bin)
    if args.modules:
        cmd_modules(profile, adb_bin, dry_run=args.dry_run)
    if args.apps:
        cmd_xposed_and_apps(profile, adb_bin, dry_run=args.dry_run)
    if args.settings:
        cmd_settings(profile, adb_bin, dry_run=args.dry_run)
    if args.detectors:
        cmd_detectors(profile, adb_bin, dry_run=args.dry_run)

    if args.auto:
        if fastboot_available(fastboot_bin):
            cmd_flash(profile, fastboot_bin, dry_run=args.dry_run)
            if not args.dry_run:
                log("Waiting for device to boot into Android (ADB)...")
                wait_for_adb(adb_bin, timeout_sec=180)
        cmd_install_userspace(profile, adb_bin)
        cmd_debloat(profile, adb_bin, dry_run=args.dry_run)
        cmd_modules(profile, adb_bin, dry_run=args.dry_run)
        cmd_xposed_and_apps(profile, adb_bin, dry_run=args.dry_run)
        cmd_settings(profile, adb_bin, dry_run=args.dry_run)
        cmd_detectors(profile, adb_bin, dry_run=args.dry_run)
        ok("POCOROOTNext automated setup finished! Reboot once to activate all modules.")

    if not any([
        args.check, args.flash, args.patch_boot, args.debloat, args.debloat_restore,
        args.userspace, args.modules, args.apps, args.settings, args.detectors, args.auto,
    ]):
        parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

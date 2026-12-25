#!/usr/bin/env python3
"""POCOROOTNext — Universal Cross-Platform Root, Debloat & Detector Suite for POCO / HyperOS."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shlex
import subprocess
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
    download_with_progress,
    fastboot_available,
    find_tool,
    run_cmd,
    wait_for_adb,
)
from boot_patcher import (  # noqa: E402
    download_stock_boot_from_release,
    ensure_ksud,
    has_boot_magic,
    is_ksu_patched_image,
    patch_init_boot,
    pull_boot_from_device,
)
from device_guard import (  # noqa: E402
    DeviceMismatchError,
    detect_flash_partition,
    detect_kernel_kmi,
    find_device_boot,
    is_gki_kernel,
    list_profiles,
    resolve_profile_and_device,
    verify_adb,
    verify_fastboot,
)
from i18n import Translator  # noqa: E402
import ui  # noqa: E402

T = Translator()


def log(msg: str) -> None:
    ui.log(msg)


def ok(msg: str) -> None:
    ui.ok(msg)


def warn(msg: str) -> None:
    ui.warn(msg)


def die(msg: str, code: int = 1) -> None:
    ui.die(msg, code=code)


def cmd_list_profiles() -> None:
    profiles = list_profiles(REPO_ROOT / "profiles")
    if not profiles:
        warn("No OS profiles found.")
        return
    ui.banner("POCOROOTNext — OS Profiles", "Universal HyperOS / POCO Root & Detector Profiles")
    print(f"  {ui.bold('PROFILE'.ljust(12))} {ui.bold('HYPEROS'.ljust(12))} {ui.bold('ANDROID'.ljust(9))} {ui.bold('KSU / SUSFS'.ljust(22))} {ui.bold('DEVICE BOOTS')}")
    print("  " + ui.dim("─" * 76))
    for p in profiles:
        boots = ", ".join(
            f"{b['codename']} ({b['model']})" for b in p.get("_boots", {}).values()
        ) or "any (auto-sync OTA)"
        root_str = f"{p['root']['framework']} / {p['root']['susfs']}"
        pid_col = f"{p['id']:<12}"
        print(
            f"  {ui.cyan(ui.bold(pid_col))} {p['os']['name']:<12} {p['os']['android']:<9} {ui.magenta(f'{root_str:<22}')} {boots}"
        )


def cmd_check(profile: dict[str, Any], codename: str, adb_bin: str, fastboot_bin: str) -> None:
    if fastboot_available(fastboot_bin):
        info = verify_fastboot(fastboot_bin, profile, expected_codename=codename or None, require_unlocked=False)
        boot_entry = find_device_boot(profile, info["product"])
        ui.kv_card("Fastboot Device", [
            ("Product", ui.cyan(ui.bold(info["product"]))),
            ("Bootloader", ui.green("unlocked") if info["unlocked"] == "yes" else ui.red(info["unlocked"])),
            ("Active Slot", info["slot"]),
            ("Boot Entry", ui.green("ready") if boot_entry else ui.yellow("auto-sync OTA")),
        ])
        return

    if not adb_available(adb_bin):
        die("No device connected in ADB or Fastboot mode.")

    info = verify_adb(adb_bin, profile, expected_codename=codename or None, strict_os=False)
    rows = [
        ("Device", f"{ui.cyan(ui.bold(info['codename']))} ({info['model']})"),
        ("OS / Tag", f"{info['os_version']} ({info['hos_tag'] or 'n/a'}) • Android {info['android']}"),
        ("Kernel", info["kernel"]),
    ]
    if adb_has_root(adb_bin):
        ksud_ver = adb_shell(adb_bin, "/data/adb/ksud -V || ksud -V", su=True, check=False)
        susfs_ver = adb_shell(adb_bin, "ksud susfs version", su=True, check=False)
        rows.append(("Root (su)", ui.green(f"● ACTIVE (ksud={ksud_ver or 'unknown'}, susfs={susfs_ver or 'n/a'})")))
    else:
        rows.append(("Root (su)", ui.yellow("○ NOT ACTIVE YET")))
    ui.kv_card("ADB Device Status", rows)


def _resolve_profile_file(profile: dict[str, Any], *rel_parts: str) -> Path:
    """Resolve a profile file (pif/detectors/ksu), falling back to HOS4 defaults if not overridden."""
    candidate = Path(profile["_dir"]).joinpath(*rel_parts)
    if candidate.is_file():
        return candidate
    return REPO_ROOT / "profiles" / "HOS4" / Path(*rel_parts)


def _resolve_device_kmi(
    profile: dict[str, Any],
    adb_bin: str,
    requested_kmi: str | None = None,
) -> str:
    """Resolve GKI KMI from --kmi, ADB uname -r (rejecting non-GKI), or profile fallback."""
    if requested_kmi:
        return requested_kmi.strip()
    fallback = str(profile.get("os", {}).get("kernel_kmi", "android15-6.6"))
    if adb_available(adb_bin):
        kernel_rel = adb_shell(adb_bin, "uname -r", check=False).strip()
        if kernel_rel:
            if not is_gki_kernel(kernel_rel):
                die(
                    f"Unsupported non-GKI kernel '{kernel_rel}'. "
                    "POCOROOTNext LKM requires a GKI 2.0 kernel (5.10+ with -androidN)."
                )
            return detect_kernel_kmi(kernel_rel, fallback=fallback)
    return fallback


def ensure_patched_boot(
    profile: dict[str, Any],
    codename: str,
    adb_bin: str,
    *,
    fastboot_bin: str = "fastboot",
    kmi: str | None = None,
    dry_run: bool = False,
) -> Path:
    """Ensure a patched init_boot/boot image exists on the client PC, fetching & patching locally if missing or ROM/KMI changed."""
    dev_meta = find_device_boot(profile, codename)
    partition = detect_flash_partition(adb_bin, fastboot_bin, dev_meta)
    img_name = dev_meta.get("patched_image", f"{partition}.img") if dev_meta else f"{partition}.img"
    boot_dir = Path(dev_meta["_dir"]) if dev_meta else (Path(profile["_dir"]) / "boots" / codename)
    boot_img = boot_dir / img_name
    rom_ver = ""
    if adb_available(adb_bin):
        rom_ver = adb_shell(adb_bin, "getprop ro.mi.os.version.incremental", check=False).strip()
    if not rom_ver and dev_meta:
        rom_ver = dev_meta.get("rom_version", "")

    kmi_marker = boot_dir / ".kmi"
    cached_kmi = kmi_marker.read_text(encoding="utf-8").strip() if kmi_marker.is_file() else ""
    if kmi:
        effective_kmi = kmi.strip()
    elif adb_available(adb_bin):
        effective_kmi = _resolve_device_kmi(profile, adb_bin)
    elif cached_kmi:
        effective_kmi = cached_kmi
    else:
        effective_kmi = str((dev_meta or {}).get("kernel_kmi") or profile.get("os", {}).get("kernel_kmi", "android15-6.6"))

    ver_marker = boot_dir / ".rom_version"
    cached_ver = ver_marker.read_text(encoding="utf-8").strip() if ver_marker.is_file() else ""
    kmi_matches = not cached_kmi or cached_kmi == effective_kmi
    if boot_img.is_file() and (not rom_ver or cached_ver == rom_ver) and kmi_matches:
        return boot_img

    if dry_run:
        log(
            f"[DRY-RUN] Would locate/download stock {partition}.img for '{codename}' "
            f"({rom_ver or 'auto'}, kmi={effective_kmi}) and patch it on this PC."
        )
        return boot_img

    log(T("auto_pull_patch"))
    # 1. Try pulling stock init_boot/boot directly from the connected phone (ADB with root or custom recovery)
    stock_out = boot_dir / f"stock_{partition}.img"
    try:
        mb_bin: str | None = find_tool("magiskboot", REPO_ROOT)
    except Exception:
        mb_bin = None
    if stock_out.is_file() and is_ksu_patched_image(stock_out, mb_bin):
        stock_out.unlink(missing_ok=True)
    if adb_available(adb_bin):
        try:
            pull_boot_from_device(adb_bin, stock_out, partition=partition, repo_root=REPO_ROOT)
            patch_init_boot(stock_out, boot_img, REPO_ROOT, partition=partition, kmi=effective_kmi)
            if rom_ver:
                ver_marker.write_text(f"{rom_ver}\n", encoding="utf-8")
            kmi_marker.write_text(f"{effective_kmi}\n", encoding="utf-8")
            ok(T("patched_boot", path=boot_img))
            return boot_img
        except RuntimeError:
            pass

    # 2. Download 8 MB stock init_boot.img for this codename/OS from GitHub Release 'boots' and patch on client PC
    downloaded = download_stock_boot_from_release(
        codename,
        rom_ver,
        profile["os"].get("hos_tag", ""),
        stock_out,
        partition=partition,
        allow_major_fallback=not bool(rom_ver),
    )
    if downloaded and downloaded.is_file():
        patch_init_boot(downloaded, boot_img, REPO_ROOT, partition=partition, kmi=effective_kmi)
        if rom_ver:
            ver_marker.write_text(f"{rom_ver}\n", encoding="utf-8")
        kmi_marker.write_text(f"{effective_kmi}\n", encoding="utf-8")
        ok(T("patched_boot", path=boot_img))
        return boot_img

    die(T("need_root_or_recovery_for_pull", partition=partition))
    return boot_img


def cmd_flash(
    profile: dict[str, Any],
    codename: str,
    adb_bin: str,
    fastboot_bin: str,
    *,
    kmi: str | None = None,
    dry_run: bool = False,
) -> None:
    if not fastboot_available(fastboot_bin):
        die("Device must be in Fastboot mode to flash boot/init_boot.")

    fb_info = verify_fastboot(fastboot_bin, profile, expected_codename=codename or None, require_unlocked=True)
    actual_codename = fb_info["product"]
    dev_meta = find_device_boot(profile, actual_codename)

    slot = (fb_info.get("slot") or "a").strip().lstrip("_").lower() or "a"
    partition = detect_flash_partition(adb_bin, fastboot_bin, dev_meta)
    target_part = f"{partition}_{slot}" if slot in ("a", "b") else partition
    boot_img = ensure_patched_boot(
        profile,
        actual_codename,
        adb_bin,
        fastboot_bin=fastboot_bin,
        kmi=kmi,
        dry_run=dry_run,
    )

    model_name = dev_meta["model"] if dev_meta else actual_codename
    ok(f"Device verified: {actual_codename} ({model_name}, unlocked={fb_info['unlocked']}, slot={slot})")
    log(f"Flashing {boot_img} -> {target_part}")
    if dry_run:
        log(f"[DRY-RUN] {fastboot_bin} flash {target_part} {boot_img}")
        return

    run_cmd([fastboot_bin, "flash", target_part, str(boot_img)], check=True, capture=False)
    (Path(boot_img).parent / ".flashed").write_text(f"{target_part}\n", encoding="utf-8")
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


_SAFE_PRELOAD_PREFIXES = (
    "com.android.",
    "com.miui.",
    "com.xiaomi.",
    "com.google.android.",
    "com.qualcomm.",
    "com.qti.",
    "com.mediatek.",
)
_SAFE_PRELOAD_EXACT = {
    "com.duokan.phone.remotecontroller",
    "com.rifsxd.ksunext",
    "org.frknkrc44.hma_oss",
}
_PRELOAD_INSTALLERS = {"", "null", "com.xiaomi.mipicks", "com.miui.analytics", "preload"}


def _find_unknown_preload_bloat(adb_bin: str, keep: set[str], known_targets: set[str]) -> list[str]:
    """Return 3rd-party ROM preload packages not in whitelist (debloat.keep / apps.manifest / safe prefixes)."""
    manifest_pkgs = {
        line.split("|")[0].strip()
        for line in _read_lines(REPO_ROOT / "config" / "apps.manifest")
        if line.split("|")[0].strip()
    }
    whitelist = keep | manifest_pkgs | _SAFE_PRELOAD_EXACT
    raw = adb_shell(adb_bin, "pm list packages -i -3 --user 0", check=False) or ""
    extra: list[str] = []
    for line in raw.splitlines():
        line = line.strip()
        if not line.startswith("package:"):
            continue
        parts = line.split()
        pkg = parts[0].replace("package:", "").strip()
        if not pkg or pkg in whitelist or pkg in known_targets:
            continue
        if any(pkg.startswith(pref) for pref in _SAFE_PRELOAD_PREFIXES):
            continue
        installer = ""
        for token in parts[1:]:
            if token.startswith("installer="):
                installer = token.split("=", 1)[1].strip()
                break
        if installer in _PRELOAD_INSTALLERS:
            extra.append(pkg)
    return extra


def cmd_debloat(profile: dict[str, Any], codename: str, adb_bin: str, *, restore: bool = False, dry_run: bool = False) -> None:
    verify_adb(adb_bin, profile, expected_codename=codename or None, strict_os=False)
    keep = set(_read_lines(REPO_ROOT / "config" / "debloat.keep"))
    pkgs = (
        _read_lines(REPO_ROOT / "config" / "debloat-system.txt")
        + _read_lines(REPO_ROOT / "config" / "debloat-user.txt")
    )
    targets = [p for p in pkgs if p not in keep]

    installed_raw = adb_shell(adb_bin, "pm list packages --user 0", check=True)
    installed = {line.replace("package:", "").strip() for line in installed_raw.splitlines()}
    has_root = adb_has_root(adb_bin)

    if restore:
        for pkg in targets:
            if pkg not in installed:
                log(f"Restoring {pkg}...")
                if not dry_run:
                    adb_shell(adb_bin, f"pm install-existing --user 0 {pkg}", su=has_root, check=False)
        for req in sorted(keep):
            if req not in installed:
                if not dry_run:
                    adb_shell(adb_bin, f"pm install-existing --user 0 {req}", su=has_root, check=False)
        ok(T("debloat_restored"))
        return

    extra_preload = _find_unknown_preload_bloat(adb_bin, keep, set(targets))
    all_targets = targets + [p for p in extra_preload if p not in targets]

    removed = 0
    for pkg in all_targets:
        if pkg in installed or pkg in extra_preload:
            if dry_run:
                log(f"[DRY-RUN] Would uninstall: {pkg}")
            else:
                if has_root:
                    out = adb_shell(adb_bin, f"pm uninstall -k --user 0 {pkg}", su=True, check=False)
                    success = "Success" in out
                    if not success:
                        dis = adb_shell(adb_bin, f"pm disable-user --user 0 {pkg}", su=True, check=False)
                        success = "disabled" in dis.lower() or "new state" in dis.lower()
                else:
                    res = run_cmd([adb_bin, "shell", "pm", "uninstall", "-k", "--user", "0", pkg], check=False)
                    success = res.returncode == 0 and "Success" in res.stdout
                if success:
                    removed += 1
                    print(f"  {ui.dim('−')}  {pkg}")

    if not dry_run:
        for essential in ("com.xiaomi.discover", "com.miui.cleaner", "com.android.contacts", "com.android.incallui", "com.xiaomi.incallui", "com.android.mms"):
            if essential not in installed:
                adb_shell(adb_bin, f"pm install-existing --user 0 {essential}", su=has_root, check=False)
        if has_root:
            adb_shell(
                adb_bin,
                "pm enable com.android.contacts >/dev/null 2>&1 || true; "
                "pm enable com.android.incallui >/dev/null 2>&1 || true; "
                "pm enable com.android.mms >/dev/null 2>&1 || true; "
                "cmd role add-role-holder android.app.role.DIALER com.android.contacts >/dev/null 2>&1 || true; "
                "cmd role add-role-holder android.app.role.SMS com.android.mms >/dev/null 2>&1 || true; "
                "settings put global personalized_ad_enabled 0; "
                "settings put global com.miui.home.setting_recommend_app 0",
                su=True,
                check=False,
            )
        ok(T("debloat_done", count=removed))


def _get_installed_ksu_version_code(adb_bin: str) -> int:
    out = adb_shell(adb_bin, "dumpsys package com.rifsxd.ksunext | grep -m1 versionCode=", check=False)
    m = re.search(r"versionCode=(\d+)", out)
    return int(m.group(1)) if m else 0


def ensure_ksu_manager_and_shell_su(
    adb_bin: str,
    *,
    min_version_code: int = 33455,
    dry_run: bool = False,
) -> None:
    """Install or upgrade KernelSU-Next Manager APK to match ksud (33455+) and ensure Shell root."""
    if dry_run:
        return

    has_root = adb_has_root(adb_bin)
    pkgs = adb_shell(adb_bin, "pm list packages com.rifsxd.ksunext", check=False)
    installed = "package:com.rifsxd.ksunext" in pkgs
    cur_code = _get_installed_ksu_version_code(adb_bin) if installed else 0

    if not installed or cur_code < min_version_code:
        apps_dir = REPO_ROOT / "userspace" / "apps"
        apps_dir.mkdir(parents=True, exist_ok=True)
        apk = _download_github_asset("3114asi/POCOROOTNext", ".apk", apps_dir, tag="tools")
        if apk is None:
            apk = _download_github_asset("KernelSU-Next/KernelSU-Next", ".apk", apps_dir)
        if apk and apk.is_file():
            run_cmd([adb_bin, "install", "-r", "--no-incremental", str(apk)], check=True)
            ok(T("app_installed", pkg="com.rifsxd.ksunext", file=apk.name))

    if has_root:
        return

    adb_shell(adb_bin, "monkey -p com.rifsxd.ksunext -c android.intent.category.LAUNCHER 1", check=False)
    warn(T("grant_shell_su"))

    import time
    for _ in range(180):
        if adb_has_root(adb_bin):
            ok("Shell root (su) granted!")
            return
        time.sleep(1)
    die(T("need_root"))


def is_stack_installed(adb_bin: str) -> bool:
    """Return True if root, required modules, base apps, OTA scripts, and detector flags are already present."""
    if not adb_available(adb_bin) or not adb_has_root(adb_bin):
        return False

    installed_mods = adb_shell(adb_bin, "/data/adb/ksud module list || ksud module list", su=True, check=False)
    for line in _read_lines(REPO_ROOT / "config" / "modules.lock"):
        parts = line.split("|")
        if len(parts) >= 5 and parts[4] == "1":
            if f'"{parts[0]}"' not in installed_mods:
                return False

    installed_pkgs = adb_shell(adb_bin, "pm list packages", check=False)
    for line in _read_lines(REPO_ROOT / "config" / "apps.manifest"):
        parts = line.split("|")
        if parts and f"package:{parts[0]}" not in installed_pkgs:
            return False

    marker_check = adb_shell(
        adb_bin,
        "[ -f /data/adb/service.d/zz-ota-autopatch.sh ] && "
        "[ -f /data/adb/boot-completed.d/zz-pocoroot-ota-heal.sh ] && "
        "[ -f /data/adb/boot-completed.d/zz-pocoroot-gestures.sh ] && "
        "[ -f /data/adb/service.d/zz-susfs-hide-vector.sh ] && "
        "[ -f /data/adb/Box-Brain/skip ] && echo OK",
        su=True,
        check=False,
    )
    return marker_check.strip() == "OK"


def _download_github_asset(repo: str, ext: str, dest_dir: Path, *, hint: str = "", tag: str = "") -> Path | None:
    api_url = (
        f"https://api.github.com/repos/{repo}/releases/tags/{tag}"
        if tag
        else f"https://api.github.com/repos/{repo}/releases/latest"
    )
    try:
        req = urllib.request.Request(api_url, headers={"User-Agent": "POCOROOTNext/1.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        candidates = [a for a in data.get("assets", []) if a.get("name", "").endswith(ext)]
        if not candidates:
            return None

        chosen = None
        if hint:
            for a in candidates:
                if hint.lower() in a["name"].lower():
                    chosen = a
                    break
        if chosen is None:
            non_debug = [a for a in candidates if "debug" not in a["name"].lower() and "spoofed" not in a["name"].lower()]
            pool = non_debug or candidates
            release_pref = [a for a in pool if "release" in a["name"].lower()]
            chosen = (release_pref or pool)[0]

        out = dest_dir / chosen["name"]
        expected_size = chosen.get("size")
        if out.is_file() and (not expected_size or out.stat().st_size == expected_size):
            return out
        log(T("downloading", repo=repo, name=chosen["name"]))
        return download_with_progress(
            chosen["browser_download_url"],
            out,
            expected_size=expected_size,
            label=chosen["name"],
        )
    except Exception as exc:
        warn(T("dl_failed", repo=repo, err=exc))
    return None


def cmd_install_userspace(profile: dict[str, Any], codename: str, adb_bin: str) -> None:
    verify_adb(adb_bin, profile, expected_codename=codename or None, strict_os=False)
    if not adb_has_root(adb_bin):
        die(T("need_root"))

    userspace_dir = REPO_ROOT / "userspace"
    ksud_bin = ensure_ksud(REPO_ROOT)
    susfs_bin = userspace_dir / "ksu_susfs-arm64"
    kernel_rel = adb_shell(adb_bin, "uname -r", check=False)
    kmi = detect_kernel_kmi(kernel_rel, fallback=profile["os"].get("kernel_kmi", "android15-6.6"))

    if ksud_bin.is_file():
        run_cmd([adb_bin, "push", str(ksud_bin), "/data/local/tmp/ksud"], check=True)
        adb_shell(
            adb_bin,
            "mkdir -p /data/adb/ksu/bin && cp /data/local/tmp/ksud /data/adb/ksud && chmod 755 /data/adb/ksud && rm -f /data/local/tmp/ksud",
            su=True,
        )
        adb_shell(adb_bin, f"/data/adb/ksud susfs autoload enable --kmi {kmi} || true", su=True, check=False)
        ok(T("userspace_ok"))
    else:
        warn(f"Optional binary not found locally: {ksud_bin}")

    if susfs_bin.is_file():
        run_cmd([adb_bin, "push", str(susfs_bin), "/data/local/tmp/ksu_susfs"], check=True)
        adb_shell(
            adb_bin,
            "mkdir -p /data/adb/ksu/bin && cp /data/local/tmp/ksu_susfs /data/adb/ksu/bin/ksu_susfs && chmod 755 /data/adb/ksu/bin/ksu_susfs && rm -f /data/local/tmp/ksu_susfs",
            su=True,
        )
        ok(T("susfs_ok"))


def _prepare_unattended_ib_zip(src_zip: Path, out_zip: Path) -> Path:
    """Strip interactive getevent volume prompts and cap key.sh network timeout in Integrity-Box ZIPs."""
    if not zipfile.is_zipfile(src_zip):
        return src_zip
    with zipfile.ZipFile(src_zip, "r") as zin:
        if "customize.sh" not in zin.namelist():
            return src_zip
        raw_cust = zin.read("customize.sh").decode("utf-8", errors="replace")
        patched_cust = re.sub(
            r'read -r -t "\$timeout_seconds" line < <\(getevent -ql[^\n]*\)',
            "false",
            raw_cust,
        )
        patched_cust = patched_cust.replace('sh "$SCRIPT/key.sh"', 'timeout 20 sh "$SCRIPT/key.sh" || true')
        if patched_cust == raw_cust:
            return src_zip

        cust_bytes = patched_cust.encode("utf-8")
        cust_sha = hashlib.sha256(cust_bytes).hexdigest()
        with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zout:
            for info in zin.infolist():
                data = zin.read(info.filename)
                if info.filename == "customize.sh":
                    data = cust_bytes
                elif info.filename == "hash":
                    lines = []
                    for line in data.decode("utf-8", errors="replace").splitlines():
                        if line.startswith("customize.sh|"):
                            lines.append(f"customize.sh|{cust_sha}")
                        else:
                            lines.append(line)
                    data = ("\n".join(lines) + "\n").encode("utf-8")
                zout.writestr(info, data)
    return out_zip


def cmd_modules(profile: dict[str, Any], codename: str, adb_bin: str, *, dry_run: bool = False) -> None:
    verify_adb(adb_bin, profile, expected_codename=codename or None, strict_os=False)
    if not adb_has_root(adb_bin):
        die("Root (su) is required to install KSU modules.")

    mod_dir = REPO_ROOT / "userspace" / "modules"
    mod_dir.mkdir(parents=True, exist_ok=True)
    if not dry_run:
        adb_shell(adb_bin, "/data/adb/ksud module risk disable || true", su=True, check=False)
    installed_json = adb_shell(adb_bin, "/data/adb/ksud module list || ksud module list", su=True, check=False)
    missing_required = 0

    hos_tag = profile["os"].get("hos_tag", "HOS4")
    kernel_rel = adb_shell(adb_bin, "uname -r", check=False) if adb_available(adb_bin) else ""
    kmi = detect_kernel_kmi(kernel_rel, fallback=profile["os"].get("kernel_kmi", "android15-6.6"))

    for line in _read_lines(REPO_ROOT / "config" / "modules.lock"):
        parts = line.split("|")
        if len(parts) < 5:
            continue
        mod_id, ver, src, _phase, req = parts[:5]
        if mod_id == "poco_cn_launcher" and hos_tag not in ("HOS4", "HOS3"):
            log(f"Skipping optional module {mod_id} (only supported on HOS4/HOS3, current={hos_tag}).")
            continue
        if f'"{mod_id}"' in installed_json:
            ok(T("mod_exists", mod=mod_id))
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
                    if mod_id == "poco_cn_launcher" and hos_tag not in local_zip.name.upper():
                        continue
                    with zipfile.ZipFile(local_zip) as zf:
                        prop = zf.read("module.prop").decode("utf-8", errors="ignore")
                        if f"id={mod_id}" in prop:
                            zip_path = local_zip
                            break
                except Exception:
                    continue
            if zip_path is None and not dry_run:
                hint = ""
                tag = ""
                if "@" in repo:
                    repo, tag = repo.split("@", 1)
                if mod_id == "vpnhide_kmod":
                    hint = f"kmod-{kmi}"
                elif mod_id == "poco_cn_launcher":
                    hint = hos_tag
                elif tag == "tools":
                    hint = "IOS.Fonts" if mod_id == "iosfont" else mod_id
                zip_path = _download_github_asset(repo, ".zip", mod_dir, hint=hint, tag=tag)

        if zip_path is None:
            if req == "1":
                warn(T("mod_missing_req", mod=mod_id, ver=ver, src=src))
                missing_required += 1
            else:
                log(T("mod_skip_opt", mod=mod_id, ver=ver, src=src))
            continue

        if dry_run:
            log(f"[DRY-RUN] Would install module {mod_id} from {zip_path.name}")
            continue

        if mod_id == "integrity-box":
            adb_shell(
                adb_bin,
                "mkdir -p /data/adb/Box-Brain && touch /data/adb/Box-Brain/skip /data/adb/Box-Brain/.bootloop_prompted /data/adb/Box-Brain/.adblock_prompted",
                su=True,
                check=False,
            )

        push_zip = zip_path
        tmp_ib_dir: tempfile.TemporaryDirectory[str] | None = None
        if mod_id == "integrity-box":
            tmp_ib_dir = tempfile.TemporaryDirectory()
            push_zip = _prepare_unattended_ib_zip(zip_path, Path(tmp_ib_dir.name) / zip_path.name)

        remote_zip = f"/data/local/tmp/{zip_path.name}"
        try:
            run_cmd([adb_bin, "push", str(push_zip), remote_zip], check=True)
        finally:
            if tmp_ib_dir is not None:
                tmp_ib_dir.cleanup()
        res = run_cmd(
            [adb_bin, "shell", f"su -c '/data/adb/ksud module install \"{remote_zip}\" </dev/null && rm -f \"{remote_zip}\"'"],
            check=False,
            input_text="",
            timeout=300,
        )
        if res.returncode != 0:
            adb_shell(adb_bin, f"rm -f '{remote_zip}'", su=True, check=False)
            if req == "1":
                die(T("mod_install_fail", mod=mod_id, out=f"{res.stdout}\n{res.stderr}".strip()))
            warn(T("mod_opt_fail", mod=mod_id))
            continue
        ok(T("mod_installed", mod=mod_id, file=zip_path.name))

        # Hybrid Mount metainstall fails to mv sepolicy.rule into zygisksu (Permission denied),
        # causing zn-daemon64 verify1 to abort with "Module files corrupted".
        if mod_id == "zygisksu" and zipfile.is_zipfile(zip_path):
            with zipfile.ZipFile(zip_path, "r") as zf:
                if "sepolicy.rule" in zf.namelist():
                    with tempfile.TemporaryDirectory() as tmp_sp:
                        sp_local = Path(tmp_sp) / "sepolicy.rule"
                        sp_local.write_bytes(zf.read("sepolicy.rule"))
                        run_cmd([adb_bin, "push", str(sp_local), "/data/local/tmp/zn_sepolicy.rule"], check=True)
                    adb_shell(
                        adb_bin,
                        "mkdir -p /data/adb/pocoroot && cp -f /data/local/tmp/zn_sepolicy.rule /data/adb/pocoroot/zn_sepolicy.rule && chmod 644 /data/adb/pocoroot/zn_sepolicy.rule; "
                        "for d in /data/adb/modules_update/zygisksu /data/adb/modules/zygisksu; do "
                        "  [ -d \"$d\" ] && cp -f /data/local/tmp/zn_sepolicy.rule \"$d/sepolicy.rule\" && chmod 644 \"$d/sepolicy.rule\"; "
                        "done; rm -f /data/local/tmp/zn_sepolicy.rule",
                        su=True,
                        check=False,
                    )

        # Hybrid-Mount metamodule requires a reboot before KernelSU-Next allows installing other modules
        if mod_id == "hybrid_mount":
            log(T("mod_reboot_hm"))
            run_cmd([adb_bin, "reboot"], check=True)
            wait_for_adb(adb_bin, timeout_sec=180)
            installed_json = adb_shell(adb_bin, "/data/adb/ksud module list || ksud module list", su=True, check=False)

    if not dry_run:
        adb_shell(adb_bin, "/data/adb/ksud module risk enable || true", su=True, check=False)
        # Self-heal KSU module script modes, /data/adb/zygisksu, IB tricky.sh & keybox-autopilot sources.conf
        adb_shell(
            adb_bin,
            "mkdir -p /data/adb/zygisksu; "
            "for base in /data/adb/modules /data/adb/modules_update; do "
            "  for m in zygisksu zygisk_vector hma_oss_zygisk integrity-box keybox-autopilot susfs4ksu poco_cn_launcher; do "
            "    [ -d \"$base/$m\" ] && chmod 755 \"$base/$m\"/*.sh 2>/dev/null || true; "
            "  done; "
            "done; "
            "rm -f /data/adb/zygisksu/.injecting /data/adb/zygisksu/.abort_msg /data/adb/modules/zygisksu/disable; "
            "for base in /data/adb/modules /data/adb/modules_update; do "
            "  IB_BOOT=\"$base/integrity-box/webroot/common_scripts/boot\"; "
            "  if [ -d \"$IB_BOOT\" ] && [ ! -x /data/adb/service.d/tricky.sh ]; then "
            "    mkdir -p /data/adb/service.d; "
            "    for f in prop.sh lineage.sh hash.sh .box_cleanup.sh tricky.sh; do "
            "      [ -f \"$IB_BOOT/$f\" ] && cp -f \"$IB_BOOT/$f\" \"/data/adb/service.d/$f\" && chmod 755 \"/data/adb/service.d/$f\"; "
            "    done; "
            "  fi; "
            "  KA_SRC=\"$base/keybox-autopilot/config/sources.conf\"; "
            "  if [ -f \"$KA_SRC\" ] && [ ! -s /data/adb/keybox-autopilot/sources.conf ]; then "
            "    mkdir -p /data/adb/keybox-autopilot; cp -f \"$KA_SRC\" /data/adb/keybox-autopilot/sources.conf; chmod 644 /data/adb/keybox-autopilot/sources.conf; "
            "  fi; "
            "  VEC=\"$base/zygisk_vector\"; "
            "  if [ -d \"$VEC\" ]; then "
            "    [ -f \"$VEC/service.sh\" ] && sed -i 's/unshare --propagation slave -m/unshare -m/' \"$VEC/service.sh\"; "
            "    [ -f \"$VEC/daemon\" ] && sed -i 's|^mount tmpfs -t tmpfs /data/resource-cache|# HOSF7: tmpfs mount removed|' \"$VEC/daemon\" && chmod 755 \"$VEC/daemon\"; "
            "  fi; "
            "done",
            su=True,
            check=False,
        )

    if missing_required and not dry_run:
        die(T("mod_missing_abort", count=missing_required))

    if not dry_run:
        pending = adb_shell(adb_bin, "ls -A /data/adb/modules_update 2>/dev/null", su=True, check=False)
        if pending:
            log("Rebooting once to activate installed modules (Vector, CN Launcher, iOS Font, SUSFS)...")
            run_cmd([adb_bin, "reboot"], check=True)
            wait_for_adb(adb_bin, timeout_sec=180)


def cmd_xposed_and_apps(profile: dict[str, Any], codename: str, adb_bin: str, *, dry_run: bool = False) -> None:
    verify_adb(adb_bin, profile, expected_codename=codename or None, strict_os=False)
    apps_dir = REPO_ROOT / "userspace" / "apps"
    apps_dir.mkdir(parents=True, exist_ok=True)
    installed_pkgs = adb_shell(adb_bin, "pm list packages", check=True)

    for line in _read_lines(REPO_ROOT / "config" / "apps.manifest"):
        parts = line.split("|")
        if len(parts) < 3:
            continue
        pkg, src_type, src_val = parts[:3]
        if f"package:{pkg}" in installed_pkgs:
            ok(T("app_exists", pkg=pkg))
            continue

        apk_path: Path | None = None
        if src_type == "local":
            candidate = REPO_ROOT / src_val
            if candidate.is_file():
                apk_path = candidate
        elif src_type == "github":
            if "@" in src_val:
                gh_repo, gh_tag = src_val.split("@", 1)
                apk_path = _download_github_asset(gh_repo, ".apk", apps_dir, tag=gh_tag)
            else:
                apk_path = _download_github_asset(src_val, ".apk", apps_dir)

        if apk_path is None:
            warn(T("app_not_found", pkg=pkg, src=src_val))
            continue

        if dry_run:
            log(f"[DRY-RUN] Would install APK {apk_path.name} ({pkg})")
            continue

        run_cmd([adb_bin, "install", "-r", "--no-incremental", str(apk_path)], check=True)
        ok(T("app_installed", pkg=pkg, file=apk_path.name))

    if not dry_run and adb_has_root(adb_bin):
        if "io.github.hyperisland" in adb_shell(adb_bin, "pm list packages io.github.hyperisland", check=False):
            _configure_hyperisland(adb_bin)


def _grant_ksu_root(adb_bin: str, pkg: str) -> None:
    """Grant root (allow_su=true) to a package via ksud profile get/set."""
    raw = adb_shell(adb_bin, f"/data/adb/ksud profile get {pkg}", su=True, check=False)
    if not raw or "{" not in raw:
        return
    try:
        d = json.loads(raw[raw.index("{"):])
    except Exception:
        return
    root_sec = d.get("root") or {
        "use_default": True,
        "uid": 0,
        "gid": 0,
        "groups": [],
        "capabilities": [],
        "selinux_domain": "u:r:ksu:s0",
        "namespace": "inherited",
        "flags": ["NO_NEW_PRIVS"],
    }
    payload = json.dumps({"key": d["key"], "uid": d["uid"], "allow_su": True, "root": root_sec}, ensure_ascii=False)
    import tempfile  # noqa: PLC0415

    with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".json", delete=False) as tf:
        tf.write(payload)
        tmp_path = Path(tf.name)
    try:
        run_cmd([adb_bin, "push", str(tmp_path), "/data/local/tmp/ksu-profile.json"], check=True)
        adb_shell(adb_bin, "/data/adb/ksud profile set /data/local/tmp/ksu-profile.json && rm -f /data/local/tmp/ksu-profile.json", su=True, check=False)
    finally:
        tmp_path.unlink(missing_ok=True)


def _configure_hyperisland(adb_bin: str) -> None:
    """Configure HyperIsland Vector scope, KSU root, prefs, and privacy XML."""
    hi_dir = REPO_ROOT / "config" / "hyperisland"
    scope_file = hi_dir / "scope.txt"
    prefs_file = hi_dir / "prefs.xml"
    privacy_file = hi_dir / "privacy.xml"
    if not scope_file.is_file():
        return
    pkg = "io.github.hyperisland"
    scope = _read_lines(scope_file)
    if scope:
        args = " ".join(f"{p}/0" for p in scope)
        adb_shell(
            adb_bin,
            f"VCLI=/data/adb/modules/zygisk_vector/cli; [ -f \"$VCLI\" ] && sh \"$VCLI\" scope set {pkg} {args} >/dev/null 2>&1 || true",
            su=True,
            check=False,
        )
    _grant_ksu_root(adb_bin, pkg)
    if prefs_file.is_file() and privacy_file.is_file():
        run_cmd([adb_bin, "push", str(prefs_file), "/data/local/tmp/hi-FlutterSharedPreferences.xml"], check=True)
        run_cmd([adb_bin, "push", str(privacy_file), "/data/local/tmp/hi-HyperIslandPrivacy.xml"], check=True)
        adb_shell(
            adb_bin,
            f"D=/data/data/{pkg}/shared_prefs; mkdir -p \"$D\" && "
            "cp /data/local/tmp/hi-FlutterSharedPreferences.xml \"$D/FlutterSharedPreferences.xml\" && "
            "cp /data/local/tmp/hi-HyperIslandPrivacy.xml \"$D/HyperIslandPrivacy.xml\" && "
            f"U=$(stat -c %u /data/data/{pkg}) && "
            "chown $U:$U \"$D/FlutterSharedPreferences.xml\" \"$D/HyperIslandPrivacy.xml\" && "
            "chmod 660 \"$D/FlutterSharedPreferences.xml\" \"$D/HyperIslandPrivacy.xml\" && "
            "restorecon -R \"$D\" >/dev/null 2>&1 || true; "
            "rm -f /data/local/tmp/hi-FlutterSharedPreferences.xml /data/local/tmp/hi-HyperIslandPrivacy.xml",
            su=True,
            check=False,
        )
    ok("HyperIsland configured (Vector scope, KSU root, prefs).")


def cmd_settings(profile: dict[str, Any], codename: str, adb_bin: str, *, dry_run: bool = False) -> None:
    verify_adb(adb_bin, profile, expected_codename=codename or None, strict_os=False)
    if not adb_has_root(adb_bin):
        die("Root (su) is required to apply system settings.")

    cmds = [
        "settings put global audio_safe_volume_state 2",
        "settings put global bt_on_boot_safety_volume 0",
        "settings put global personalized_ad_enabled 0",
        "settings put global com.miui.home.setting_recommend_app 0",
        # Power button: double click -> flashlight (turn_on_torch), long press -> power menu (1 = GLOBAL_ACTIONS)
        "settings put system double_click_power_key turn_on_torch",
        "settings put system support_double_press_mode 1",
        "settings put system long_press_power_key none",
        "settings put global power_button_long_press 1",
        "settings put global power_button_very_long_press 0",
        # Gestures: double-tap to wake, ambient wake
        "settings put secure double_tap_to_wake 1",
        "settings put secure double_tap_to_sleep 0",
        "settings put secure wake_gesture_enabled 0",
        "settings put system gesture_wakeup 1",
        "settings put global ambient_touch_to_wake 1",
        "settings put global ambient_tilt_to_wake 1",
        # Launcher: disable minus-screen (Google Discover) on swipe right; swipe down -> notification shade; compact search bar
        "settings put system open_personal_assistant 0",
        "settings put system switch_personal_assistant none",
        "settings put system com.miui.home.preferences.launcher_pulldown_gesture notification_bar",
        "settings put system auto_add_app_shortcut 0",
        "settings put system recommend_app_enable 0",
        "settings put system app_category_enable 0",
        "settings put system key_home_screen_search_bar 2",
        "settings put secure key_home_screen_search_bar 2",
        "settings put system launcher_search_icon_status 1",
        # Keep screen awake while plugged in over USB
        "settings put global stay_on_while_plugged_in 2",
        # Lockscreen: remove left/right shortcuts (including right-side camera icon)
        "settings put secure keyguard_shortcut_left '{\"isOverlay\":false,\"isSystemDefault\":false}'",
        "settings put secure keyguard_shortcut_right '{\"isOverlay\":false,\"isSystemDefault\":false}'",
        # Control Center QS tiles
        "settings put secure sysui_qs_tiles wifi,cell,bt,flashlight,autobrightness,airplane,nfc,scanner,rotation,settings,edit",
        "settings put system tile_host_edited_by_user 1",
        "settings put system use_control_panel 1",
        # Suppress PermissionController & Activity Control background-activity reminders
        "cmd device_config override privacy bg_location_check_is_enabled false",
        "cmd device_config override privacy safety_center_notifications_enabled false",
        "am force-stop com.google.android.permissioncontroller",
        "settings put global battery_tip_constants app_restriction_enabled=false",
        "am force-stop com.miui.securitycenter >/dev/null 2>&1 || true; "
        "SC=/data/data/com.miui.securitycenter/shared_prefs/remote_provider_preferences.xml; "
        "if [ -f \"$SC\" ]; then "
        "sed -i 's|<boolean name=\"key_battery_abnormal_noti_enable\" value=\"true\" />|<boolean name=\"key_battery_abnormal_noti_enable\" value=\"false\" />|g' \"$SC\"; "
        "grep -q 'key_battery_abnormal_noti_enable' \"$SC\" || sed -i 's|</map>|    <boolean name=\"key_battery_abnormal_noti_enable\" value=\"false\" /></map>|' \"$SC\"; "
        "chown system:system \"$SC\" 2>/dev/null || true; chmod 660 \"$SC\" 2>/dev/null || true; fi",
    ]

    if dry_run:
        for c in cmds:
            log(f"[DRY-RUN] su: {c}")
        return

    for c in cmds:
        adb_shell(adb_bin, c, su=True, check=False)

    # Persist power button & launcher gestures across HyperOS reboots (2-pass guard against late boot reset)
    adb_shell(
        adb_bin,
        "mkdir -p /data/adb/boot-completed.d && cat > /data/adb/boot-completed.d/zz-pocoroot-gestures.sh <<'EOF'\n"
        "#!/system/bin/sh\n"
        "(\n"
        "  for delay in 15 30; do\n"
        "    sleep $delay\n"
        "    [ \"$(settings get system double_click_power_key)\" = \"turn_on_torch\" ] || settings put system double_click_power_key turn_on_torch\n"
        "    [ \"$(settings get system support_double_press_mode)\" = \"1\" ] || settings put system support_double_press_mode 1\n"
        "    [ \"$(settings get system long_press_power_key)\" = \"none\" ] || settings put system long_press_power_key none\n"
        "    [ \"$(settings get global power_button_long_press)\" = \"1\" ] || settings put global power_button_long_press 1\n"
        "    [ \"$(settings get global power_button_very_long_press)\" = \"0\" ] || settings put global power_button_very_long_press 0\n"
        "    [ \"$(settings get system open_personal_assistant)\" = \"0\" ] || settings put system open_personal_assistant 0\n"
        "    [ \"$(settings get system com.miui.home.preferences.launcher_pulldown_gesture)\" = \"notification_bar\" ] || settings put system com.miui.home.preferences.launcher_pulldown_gesture notification_bar\n"
        "  done\n"
        ") >/dev/null 2>&1 &\n"
        "EOF\n"
        "chmod 755 /data/adb/boot-completed.d/zz-pocoroot-gestures.sh && rm -f /data/adb/boot-completed.d/zz-power-button.sh && sync",
        su=True,
        check=False,
    )

    vol_script = REPO_ROOT / "config" / "settings" / "volume-safety.sh"
    if vol_script.is_file():
        run_cmd([adb_bin, "push", str(vol_script), "/data/local/tmp/zz-volume-safety.sh"], check=True)
        adb_shell(
            adb_bin,
            "mkdir -p /data/adb/post-fs-data.d /data/adb/service.d && "
            "cp /data/local/tmp/zz-volume-safety.sh /data/adb/post-fs-data.d/zz-volume-safety.sh && "
            "cp /data/local/tmp/zz-volume-safety.sh /data/adb/service.d/zz-volume-safety.sh && "
            "chmod 755 /data/adb/post-fs-data.d/zz-volume-safety.sh /data/adb/service.d/zz-volume-safety.sh && "
            "sh /data/adb/service.d/zz-volume-safety.sh && rm -f /data/local/tmp/zz-volume-safety.sh",
            su=True,
        )

    ota_patch = REPO_ROOT / "config" / "settings" / "ota-autopatch.sh"
    if ota_patch.is_file():
        import hashlib
        run_cmd([adb_bin, "push", str(ota_patch), "/data/local/tmp/zz-ota-autopatch.sh"], check=True)
        adb_shell(
            adb_bin,
            "mkdir -p /data/adb/service.d /data/adb/pocoroot && "
            "cp /data/local/tmp/zz-ota-autopatch.sh /data/adb/service.d/zz-ota-autopatch.sh && "
            "chmod 755 /data/adb/service.d/zz-ota-autopatch.sh && "
            "rm -f /data/local/tmp/zz-ota-autopatch.sh && "
            "if ! grep -qs ' waiting$' /dev/pocoroot-ota-watch.health 2>/dev/null && "
            "[ ! -e /data/adb/pocoroot/swapped_active_to_stock_a ] && "
            "[ ! -e /data/adb/pocoroot/swapped_active_to_stock_b ]; then "
            "if [ -r /data/adb/pocoroot/ota_autopatch.pid ]; then "
            "read -r _opid < /data/adb/pocoroot/ota_autopatch.pid 2>/dev/null || _opid=; "
            "case \"$_opid\" in ''|*[!0-9]*) ;; *) kill \"$_opid\" 2>/dev/null || true ;; esac; "
            "fi; "
            "sh /data/adb/service.d/zz-ota-autopatch.sh >/dev/null 2>&1 || true; "
            "fi",
            su=True,
        )
        dev_meta = find_device_boot(profile, codename)
        partition = detect_flash_partition(adb_bin, "fastboot", dev_meta)
        boot_dir = Path(profile["_dir"]) / "boots" / codename
        stock_img = boot_dir / f"stock_{partition}.img"
        raw_rom = adb_shell(adb_bin, "getprop ro.mi.os.version.incremental", check=False)
        rom_ver = raw_rom.strip() if isinstance(raw_rom, str) else ""
        rom_marker = boot_dir / ".stock_rom_version"
        if stock_img.is_file() and (not has_boot_magic(stock_img) or is_ksu_patched_image(stock_img)):
            stock_img.unlink(missing_ok=True)
            rom_marker.unlink(missing_ok=True)
        if rom_ver and (not stock_img.is_file() or (rom_marker.is_file() and rom_marker.read_text(encoding="utf-8").strip() != rom_ver) or not rom_marker.is_file()):
            try:
                dl_res = download_stock_boot_from_release(
                    codename,
                    rom_ver,
                    profile["os"]["hos_tag"],
                    stock_img,
                    partition=partition,
                    allow_major_fallback=False,
                )
                if dl_res and dl_res.is_file():
                    rom_marker.write_text(rom_ver + "\n", encoding="utf-8")
            except Exception:
                pass
        if stock_img.is_file() and has_boot_magic(stock_img) and not is_ksu_patched_image(stock_img):
            exp_sha = hashlib.sha256(stock_img.read_bytes()).hexdigest()
            run_cmd([adb_bin, "push", str(stock_img), "/data/local/tmp/stock_init_boot.img"], check=True)
            adb_shell(
                adb_bin,
                f"_got=$(sha256sum /data/local/tmp/stock_init_boot.img 2>/dev/null | cut -d' ' -f1); "
                f"if [ \"$_got\" = \"{exp_sha}\" ]; then "
                "mv -f /data/local/tmp/stock_init_boot.img /data/adb/pocoroot/stock_init_boot.img && "
                "chown 0:0 /data/adb/pocoroot/stock_init_boot.img && "
                "chmod 600 /data/adb/pocoroot/stock_init_boot.img && "
                "getprop ro.build.fingerprint > /data/adb/pocoroot/stock_init_boot.fp && "
                "sync; "
                "else rm -f /data/local/tmp/stock_init_boot.img; fi",
                su=True,
                check=False,
            )

    ota_heal = REPO_ROOT / "config" / "settings" / "ota-heal.sh"
    if ota_heal.is_file():
        run_cmd([adb_bin, "push", str(ota_heal), "/data/local/tmp/zz-pocoroot-ota-heal.sh"], check=True)
        adb_shell(
            adb_bin,
            "mkdir -p /data/adb/boot-completed.d && cp /data/local/tmp/zz-pocoroot-ota-heal.sh /data/adb/boot-completed.d/zz-pocoroot-ota-heal.sh && chmod 755 /data/adb/boot-completed.d/zz-pocoroot-ota-heal.sh && rm -f /data/local/tmp/zz-pocoroot-ota-heal.sh",
            su=True,
        )

    blur_script = REPO_ROOT / "config" / "settings" / "zz-blur.sh"
    if blur_script.is_file():
        run_cmd([adb_bin, "push", str(blur_script), "/data/local/tmp/zz-blur.sh"], check=True)
        adb_shell(
            adb_bin,
            "mkdir -p /data/adb/post-fs-data.d /data/adb/service.d && "
            "cp /data/local/tmp/zz-blur.sh /data/adb/post-fs-data.d/zz-blur.sh && "
            "cp /data/local/tmp/zz-blur.sh /data/adb/service.d/zz-blur.sh && "
            "chmod 755 /data/adb/post-fs-data.d/zz-blur.sh /data/adb/service.d/zz-blur.sh && "
            "sh /data/adb/service.d/zz-blur.sh && rm -f /data/local/tmp/zz-blur.sh",
            su=True,
            check=False,
        )

    aod_settings = REPO_ROOT / "config" / "lockscreen" / "aod-settings.txt"
    if aod_settings.is_file():
        for raw in aod_settings.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or "=" not in line:
                continue
            k, v = line.split("=", 1)
            if v == "null":
                continue
            adb_shell(adb_bin, f"settings put secure {k} '{v.replace(chr(39), chr(39) + chr(92) + chr(39) + chr(39))}'", su=True, check=False)
        aod_dir = REPO_ROOT / "config" / "lockscreen"
        aod_tgz = aod_dir / "lockscreen-aod.tgz"
        if not aod_tgz.is_file():
            aod_tgz = _download_github_asset("3114asi/POCOROOTNext", ".tgz", aod_dir, hint="lockscreen-aod", tag="tools") or aod_tgz
        if aod_tgz.is_file():
            run_cmd([adb_bin, "push", str(aod_tgz), "/data/local/tmp/lockscreen-aod.tgz"], check=True)
            adb_shell(
                adb_bin,
                "AOD=/data/user_de/0/com.miui.aod; mkdir -p \"$AOD\" && "
                "tar xzf /data/local/tmp/lockscreen-aod.tgz -C \"$AOD\" && "
                "U=$(stat -c %u \"$AOD\") && chown -R $U:$U \"$AOD/files\" \"$AOD/shared_prefs\" && "
                "restorecon -R \"$AOD\" >/dev/null 2>&1 || true; "
                "rm -f /data/local/tmp/lockscreen-aod.tgz",
                su=True,
                check=False,
            )

    ime_script = REPO_ROOT / "config" / "settings" / "zz-ime-nav-bar.sh"
    if ime_script.is_file():
        run_cmd([adb_bin, "push", str(ime_script), "/data/local/tmp/zz-ime-nav-bar.sh"], check=True)
        adb_shell(
            adb_bin,
            "mkdir -p /data/adb/boot-completed.d && cp /data/local/tmp/zz-ime-nav-bar.sh /data/adb/boot-completed.d/zz-ime-nav-bar.sh && chmod 755 /data/adb/boot-completed.d/zz-ime-nav-bar.sh && sh /data/adb/boot-completed.d/zz-ime-nav-bar.sh && rm -f /data/local/tmp/zz-ime-nav-bar.sh",
            su=True,
            check=False,
        )

    usb_awake = REPO_ROOT / "config" / "settings" / "zz-usb-stay-awake.sh"
    if usb_awake.is_file():
        run_cmd([adb_bin, "push", str(usb_awake), "/data/local/tmp/zz-usb-stay-awake.sh"], check=True)
        adb_shell(
            adb_bin,
            "mkdir -p /data/adb/service.d && cp /data/local/tmp/zz-usb-stay-awake.sh /data/adb/service.d/zz-usb-stay-awake.sh && chmod 755 /data/adb/service.d/zz-usb-stay-awake.sh && sh /data/adb/service.d/zz-usb-stay-awake.sh && rm -f /data/local/tmp/zz-usb-stay-awake.sh",
            su=True,
            check=False,
        )

    desk_dir = REPO_ROOT / "config" / "desktop"
    desk_db = desk_dir / "launcher4x6.db"
    if desk_db.is_file():
        adb_shell(adb_bin, "am force-stop com.miui.home >/dev/null 2>&1 || true", su=True, check=False)
        run_cmd([adb_bin, "push", str(desk_db), "/data/local/tmp/desk-new.db"], check=True)
        adb_shell(
            adb_bin,
            "PKG=com.miui.home; D=/data/user_de/0/$PKG; DB=$D/databases/drawer/launcher4x6.db; "
            "if [ -d \"$D\" ]; then "
            "mkdir -p \"$D/databases/drawer\" \"$D/shared_prefs\"; "
            "OWN=$(stat -c %u:%g \"$D\"); "
            "rm -f \"$DB-wal\" \"$DB-shm\" \"$DB-journal\"; "
            "cp /data/local/tmp/desk-new.db \"$DB\" && chown $OWN \"$DB\" && chmod 660 \"$DB\" && "
            "restorecon -R \"$D/databases\" >/dev/null 2>&1 || true; "
            "for f in allapps.xml com.miui.home_preferences.xml launcher_sharedpreference.xml; do "
            "SP=\"$D/shared_prefs/$f\"; "
            "[ -f \"$SP\" ] || echo '<map></map>' > \"$SP\"; "
            "for k in auto_add_app_shortcut recommend_app_enable app_category_enable key_enable_recommend_apps_view_; do "
            "sed -i \"s|<boolean name=\\\"$k\\\" value=\\\"true\\\"/>|<boolean name=\\\"$k\\\" value=\\\"false\\\"/>|g\" \"$SP\"; "
            "grep -q \"name=\\\"$k\\\"\" \"$SP\" || sed -i \"s|</map>|<boolean name=\\\"$k\\\" value=\\\"false\\\"/></map>|\" \"$SP\"; "
            "done; chown $OWN \"$SP\" && chmod 660 \"$SP\"; done; "
            "LSP=\"$D/shared_prefs/launcher_sharedpreference.xml\"; "
            "sed -i 's|<int name=\"home_screen_search_bar_sp_mirror\" value=\"[0-9]*\"/>|<int name=\"home_screen_search_bar_sp_mirror\" value=\"2\"/>|g' \"$LSP\"; "
            "grep -q 'name=\"home_screen_search_bar_sp_mirror\"' \"$LSP\" || sed -i 's|</map>|<int name=\"home_screen_search_bar_sp_mirror\" value=\"2\"/></map>|' \"$LSP\"; "
            "sed -i 's|<boolean name=\"launcher_search_icon_status_sp_mirror\" value=\"false\"/>|<boolean name=\"launcher_search_icon_status_sp_mirror\" value=\"true\"/>|g' \"$LSP\"; "
            "grep -q 'name=\"launcher_search_icon_status_sp_mirror\"' \"$LSP\" || sed -i 's|</map>|<boolean name=\"launcher_search_icon_status_sp_mirror\" value=\"true\"/></map>|' \"$LSP\"; "
            "chown $OWN \"$LSP\" && chmod 660 \"$LSP\"; "
            "fi; rm -f /data/local/tmp/desk-new.db",
            su=True,
            check=False,
        )
        maml_tgz = desk_dir / "maml-res.tgz"
        if not maml_tgz.is_file():
            maml_tgz = _download_github_asset("3114asi/POCOROOTNext", ".tgz", desk_dir, hint="maml-res", tag="tools") or maml_tgz
        if maml_tgz.is_file():
            run_cmd([adb_bin, "push", str(maml_tgz), "/data/local/tmp/maml-res.tgz"], check=True)
            adb_shell(
                adb_bin,
                "PKG=com.miui.home; D=/data/user_de/0/$PKG; M=$D/files/maml/res; "
                "if [ -d \"$D\" ]; then "
                "mkdir -p \"$M\"; OWN=$(stat -c %u:%g \"$D\"); "
                "tar xzf /data/local/tmp/maml-res.tgz -C \"$M\" && chown -R $OWN \"$M\" && "
                "restorecon -R \"$M\" >/dev/null 2>&1 || true; "
                "fi; rm -f /data/local/tmp/maml-res.tgz",
                su=True,
                check=False,
            )

    adb_shell(adb_bin, "am force-stop com.miui.home >/dev/null 2>&1 || true; am start -a android.intent.action.MAIN -c android.intent.category.HOME >/dev/null 2>&1 || true; killall com.android.systemui >/dev/null 2>&1 || true", su=True, check=False)

    wall_dir = REPO_ROOT / "config" / "wallpaper"
    home_wp = wall_dir / "home.webp"
    lock_wp = wall_dir / "lock.webp"
    info_wp = wall_dir / "wallpaper_info.xml"
    tm_tgz = wall_dir / "theme_magic.tgz"
    if home_wp.is_file() and lock_wp.is_file() and info_wp.is_file():
        run_cmd([adb_bin, "push", str(home_wp), "/data/local/tmp/w1"], check=True)
        run_cmd([adb_bin, "push", str(lock_wp), "/data/local/tmp/w2"], check=True)
        run_cmd([adb_bin, "push", str(info_wp), "/data/local/tmp/w.xml"], check=True)
        adb_shell(
            adb_bin,
            "cp /data/local/tmp/w1 /data/system/users/0/wallpaper && "
            "cp /data/local/tmp/w2 /data/system/users/0/wallpaper_lock && "
            "cp /data/local/tmp/w1 /data/system/users/0/wallpaper_orig && "
            "cp /data/local/tmp/w2 /data/system/users/0/wallpaper_lock_orig && "
            "cp /data/local/tmp/w.xml /data/system/users/0/wallpaper_info.xml && "
            "chown system:system /data/system/users/0/wallpaper /data/system/users/0/wallpaper_lock /data/system/users/0/wallpaper_orig /data/system/users/0/wallpaper_lock_orig /data/system/users/0/wallpaper_info.xml && "
            "chmod 600 /data/system/users/0/wallpaper /data/system/users/0/wallpaper_lock /data/system/users/0/wallpaper_info.xml && "
            "chmod 700 /data/system/users/0/wallpaper_orig /data/system/users/0/wallpaper_lock_orig && "
            "restorecon /data/system/users/0/wallpaper /data/system/users/0/wallpaper_lock /data/system/users/0/wallpaper_orig /data/system/users/0/wallpaper_lock_orig /data/system/users/0/wallpaper_info.xml && "
            "sed -i 's/type=\"default\"/type=\"image\"/g' /data/system/theme_magic/users/0/wallpaper/data/home.xml /data/system/theme_magic/users/0/wallpaper/data/lock.xml 2>/dev/null || true; "
            "killall com.miui.miwallpaper >/dev/null 2>&1 || true; "
            "rm -f /data/system/users/0/blurwallpaper /data/local/tmp/w1 /data/local/tmp/w2 /data/local/tmp/w.xml",
            su=True,
            check=True,
        )
        if tm_tgz.is_file():
            run_cmd([adb_bin, "push", str(tm_tgz), "/data/local/tmp/tm.tgz"], check=True)
            adb_shell(
                adb_bin,
                "TM=/data/system/theme_magic/users/0/wallpaper; "
                "DATA_OWN=$(stat -c %u:%g \"$TM/data\" 2>/dev/null || echo 10226:10226); "
                "mkdir -p \"$TM/image\" \"$TM/data\"; "
                "tar xzf /data/local/tmp/tm.tgz -C \"$TM\" --no-same-owner && "
                "chown system:system \"$TM/crop_subject\" \"$TM/image\"/* 2>/dev/null || true; "
                "chown $DATA_OWN \"$TM/data\"/* 2>/dev/null || true; "
                "chmod 777 \"$TM/crop_subject\" \"$TM/image\"/* \"$TM/data\"/* 2>/dev/null || true; "
                "restorecon -R \"$TM\" >/dev/null 2>&1 || true; "
                "rm -f /data/local/tmp/tm.tgz",
                su=True,
                check=False,
            )

    verify_and_heal_settings(adb_bin)
    ok(T("settings_ok"))


def verify_and_heal_settings(adb_bin: str) -> bool:
    """Verify critical power-button, gesture, and boot-guard settings, auto-healing any drift. Returns True if reboot is needed."""
    needs_reboot = False
    checks = [
        ("global", "power_button_long_press", "1"),
        ("system", "long_press_power_key", "none"),
        ("system", "double_click_power_key", "turn_on_torch"),
        ("system", "support_double_press_mode", "1"),
        ("global", "stay_on_while_plugged_in", "2"),
        ("system", "key_home_screen_search_bar", "2"),
        ("global", "audio_safe_volume_state", "2"),
        ("global", "bt_on_boot_safety_volume", "0"),
    ]
    for ns, key, expected in checks:
        cur = str(adb_shell(adb_bin, f"settings get {ns} {key}", su=True, check=False) or "").strip()
        if cur != expected:
            warn(f"Setting {ns}/{key} was '{cur}', restoring to '{expected}'...")
            adb_shell(adb_bin, f"settings put {ns} {key} {expected}", su=True, check=False)

    policy = str(
        adb_shell(
            adb_bin,
            "dumpsys window policy | grep -E 'mLongPressOnPowerBehavior|long_press_power_key'",
            su=True,
            check=False,
        )
        or ""
    )
    if policy and "mLongPressOnPowerBehavior=LONG_PRESS_POWER_GLOBAL_ACTIONS" not in policy:
        warn("Window policy power long-press is not GLOBAL_ACTIONS; re-applying power_button_long_press=1...")
        adb_shell(
            adb_bin,
            "settings put system long_press_power_key none && settings put global power_button_long_press 1",
            su=True,
            check=False,
        )

    ks_right = str(adb_shell(adb_bin, "settings get secure keyguard_shortcut_right", su=True, check=False) or "").strip()
    if "CAMERA_CAPTURE" in ks_right or "com.android.camera" in ks_right:
        warn("Lockscreen right shortcut reverted to camera; removing it...")
        adb_shell(
            adb_bin,
            "settings put secure keyguard_shortcut_right '{\"isOverlay\":false,\"isSystemDefault\":false}'",
            su=True,
            check=False,
        )

    adb_shell(
        adb_bin,
        "for f in /data/adb/boot-completed.d/zz-pocoroot-gestures.sh "
        "/data/adb/boot-completed.d/zz-pocoroot-ota-heal.sh "
        "/data/adb/service.d/zz-ota-autopatch.sh "
        "/data/adb/service.d/zz-volume-safety.sh "
        "/data/adb/service.d/zz-usb-stay-awake.sh "
        "/data/adb/service.d/zz-kknd-clean.sh; do "
        "[ -f \"$f\" ] && chmod 755 \"$f\"; done",
        su=True,
        check=False,
    )

    mods_raw = str(adb_shell(adb_bin, "/data/adb/ksud module list || ksud module list", su=True, check=False) or "")
    if '"id": "zygisksu"' in mods_raw and ('"enabled": "false"' in mods_raw or "corrupted" in mods_raw.lower() or "failed" in mods_raw.lower()):
        warn("Zygisk Next (zygisksu) was disabled or reported an error after boot; re-enabling...")
        adb_shell(
            adb_bin,
            "[ -f /data/adb/pocoroot/zn_sepolicy.rule ] && [ -d /data/adb/modules/zygisksu ] && [ ! -s /data/adb/modules/zygisksu/sepolicy.rule ] && "
            "cp -f /data/adb/pocoroot/zn_sepolicy.rule /data/adb/modules/zygisksu/sepolicy.rule && chmod 644 /data/adb/modules/zygisksu/sepolicy.rule; "
            "[ -f /data/adb/modules/zygisksu/module.prop.orig ] && cp -f /data/adb/modules/zygisksu/module.prop.orig /data/adb/modules/zygisksu/module.prop; "
            "rm -f /data/adb/zygisksu/.injecting /data/adb/zygisksu/.abort_msg /data/adb/modules/zygisksu/disable && "
            "/data/adb/ksud module enable zygisksu >/dev/null 2>&1 || true",
            su=True,
            check=False,
        )
        needs_reboot = True
    return needs_reboot


def cmd_detectors(profile: dict[str, Any], codename: str, adb_bin: str, *, dry_run: bool = False) -> None:
    verify_adb(adb_bin, profile, expected_codename=codename or None, strict_os=False)
    if not adb_has_root(adb_bin):
        die("Root (su) is required to apply detector hardening.")

    pdir = Path(profile["_dir"])
    if dry_run:
        log("[DRY-RUN] Would apply IB flags, PIF profile, HMA scope, KSU features, and SUSFS rules.")
        return

    adb_shell(
        adb_bin,
        "mkdir -p /data/adb/Box-Brain/PIF /data/adb/Box-Brain/TrickyBox /data/adb/pocoroot/ib /data/adb/tricky_store && "
        "for f in skip NoLineageProp spoof-custom-rom-boot enablegms enablevending keep_pif autopilot; do touch /data/adb/Box-Brain/$f; done && "
        "rm -f /data/adb/Box-Brain/auto-key /data/adb/Box-Brain/hidehook /data/adb/Box-Brain/disablegms /data/adb/Box-Brain/disablevending /data/adb/Box-Brain/zygisk /sdcard/zygisk",
        su=True,
        check=False,
    )

    target_file = _resolve_profile_file(profile, "pif", "target.txt")
    if target_file.is_file():
        run_cmd([adb_bin, "push", str(target_file), "/data/local/tmp/ib-target.txt"], check=True)
        adb_shell(
            adb_bin,
            "cp /data/local/tmp/ib-target.txt /data/adb/tricky_store/target.txt && "
            "cp /data/local/tmp/ib-target.txt /data/adb/pocoroot/ib/target.txt && "
            "chmod 644 /data/adb/tricky_store/target.txt /data/adb/pocoroot/ib/target.txt && "
            "rm -f /data/local/tmp/ib-target.txt",
            su=True,
            check=False,
        )

    pif_file = _resolve_profile_file(profile, "pif", "custom.pif.prop")
    if pif_file.is_file():
        run_cmd([adb_bin, "push", str(pif_file), "/data/local/tmp/custom.pif.prop"], check=True)
        adb_shell(
            adb_bin,
            "cp /data/local/tmp/custom.pif.prop /data/adb/pocoroot/ib/pif.prop && chmod 644 /data/adb/pocoroot/ib/pif.prop; "
            "[ -d /data/adb/modules/integrity-box ] && cp /data/local/tmp/custom.pif.prop /data/adb/modules/integrity-box/integrity.box.prop; "
            "[ -d /data/adb/modules/playintegrityfix ] && cp /data/local/tmp/custom.pif.prop /data/adb/modules/playintegrityfix/custom.pif.prop; "
            "rm -f /data/local/tmp/custom.pif.prop",
            su=True,
            check=False,
        )
        ok(T("pif_applied"))

    ib_adapt = REPO_ROOT / "config" / "settings" / "zz-ib-adapt.sh"
    if ib_adapt.is_file():
        run_cmd([adb_bin, "push", str(ib_adapt), "/data/local/tmp/zz-ib-adapt.sh"], check=True)
        adb_shell(
            adb_bin,
            "mkdir -p /data/adb/post-fs-data.d && cp /data/local/tmp/zz-ib-adapt.sh /data/adb/post-fs-data.d/zz-ib-adapt.sh && "
            "chmod 755 /data/adb/post-fs-data.d/zz-ib-adapt.sh && sh /data/adb/post-fs-data.d/zz-ib-adapt.sh && rm -f /data/local/tmp/zz-ib-adapt.sh",
            su=True,
            check=False,
        )

    tsoss_script = REPO_ROOT / "config" / "settings" / "zz-tsoss.sh"
    if tsoss_script.is_file():
        run_cmd([adb_bin, "push", str(tsoss_script), "/data/local/tmp/zz-tsoss.sh"], check=True)
        adb_shell(
            adb_bin,
            "mkdir -p /data/adb/boot-completed.d && cp /data/local/tmp/zz-tsoss.sh /data/adb/boot-completed.d/zz-tsoss.sh && "
            "chmod 755 /data/adb/boot-completed.d/zz-tsoss.sh && rm -f /data/local/tmp/zz-tsoss.sh && "
            "(pgrep -f TrickyStoreOSS >/dev/null 2>&1 || sh /data/adb/boot-completed.d/zz-tsoss.sh)",
            su=True,
            check=False,
        )

    adb_shell(
        adb_bin,
        "/data/adb/ksud feature set kernel_umount 1; "
        "/data/adb/ksud feature set selinux_hide 1; "
        "/data/adb/ksud feature set avc_spoof 1; "
        "/data/adb/ksud feature save",
        su=True,
        check=False,
    )
    miui_prof = _resolve_profile_file(profile, "ksu", "miui-home-profile.json")
    if miui_prof.is_file():
        run_cmd([adb_bin, "push", str(miui_prof), "/data/local/tmp/miui-home-profile.json"], check=True)
        adb_shell(
            adb_bin,
            "/data/adb/ksud profile set /data/local/tmp/miui-home-profile.json; rm -f /data/local/tmp/miui-home-profile.json",
            su=True,
            check=False,
        )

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
            check=True,
        )

    kknd_clean = REPO_ROOT / "config" / "settings" / "zz-kknd-clean.sh"
    if kknd_clean.is_file():
        run_cmd([adb_bin, "push", str(kknd_clean), "/data/local/tmp/zz-kknd-clean.sh"], check=True)
        adb_shell(
            adb_bin,
            "mkdir -p /data/adb/service.d && cp /data/local/tmp/zz-kknd-clean.sh /data/adb/service.d/zz-kknd-clean.sh && "
            "chmod 755 /data/adb/service.d/zz-kknd-clean.sh && sh /data/adb/service.d/zz-kknd-clean.sh && rm -f /data/local/tmp/zz-kknd-clean.sh",
            su=True,
            check=False,
        )

    sus_path = _resolve_profile_file(profile, "detectors", "kknd-sus_path.txt")
    if sus_path.is_file():
        run_cmd([adb_bin, "push", str(sus_path), "/data/local/tmp/sus_path.txt"], check=True)
        adb_shell(
            adb_bin,
            "mkdir -p /data/adb/susfs4ksu && cp /data/local/tmp/sus_path.txt /data/adb/susfs4ksu/sus_path.txt && chmod 644 /data/adb/susfs4ksu/sus_path.txt && rm -f /data/local/tmp/sus_path.txt",
            su=True,
            check=True,
        )

    kknd_scope = _resolve_profile_file(profile, "detectors", "kknd-scope.json")
    ib_dir = str(
        adb_shell(
            adb_bin,
            "for d in /data/adb/modules/integrity-box /data/adb/modules/playintegrityfix; do "
            "[ -f \"$d/toolkit/HMA-OOS.json\" ] && { echo \"$d\"; break; }; done",
            su=True,
            check=False,
        )
        or ""
    ).strip()
    if kknd_scope.is_file() and ib_dir.startswith("/"):
        with tempfile.TemporaryDirectory() as hma_tmp:
            hma_local = Path(hma_tmp) / "HMA-OOS.json"
            adb_shell(
                adb_bin,
                f"cp {shlex.quote(ib_dir + '/toolkit/HMA-OOS.json')} /data/local/tmp/HMA-OOS.json && chmod 644 /data/local/tmp/HMA-OOS.json",
                su=True,
                check=False,
            )
            cp_pull = run_cmd([adb_bin, "pull", "/data/local/tmp/HMA-OOS.json", str(hma_local)], check=False)
            if cp_pull.returncode == 0 and hma_local.is_file():
                try:
                    hma_cfg = json.loads(hma_local.read_text(encoding="utf-8"))
                    scope_obj = json.loads(kknd_scope.read_text(encoding="utf-8"))
                    hma_cfg.setdefault("scope", {})["com.juanma0511.rootdetector"] = scope_obj
                    hma_local.write_text(json.dumps(hma_cfg, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
                    run_cmd([adb_bin, "push", str(hma_local), "/data/local/tmp/HMA-OOS.json"], check=True)
                    adb_shell(
                        adb_bin,
                        f"cp /data/local/tmp/HMA-OOS.json {shlex.quote(ib_dir + '/toolkit/HMA-OOS.json')} && "
                        f"([ -f {shlex.quote(ib_dir + '/webroot/common_scripts/hma.sh')} ] && sh {shlex.quote(ib_dir + '/webroot/common_scripts/hma.sh')} >/dev/null 2>&1 || true) && "
                        "rm -f /data/local/tmp/HMA-OOS.json",
                        su=True,
                        check=False,
                    )
                except Exception:
                    pass

    hma_src = f"{ib_dir}/toolkit/HMA-OOS.json" if ib_dir.startswith("/") else "/data/adb/modules/integrity-box/toolkit/HMA-OOS.json"
    adb_shell(
        adb_bin,
        "for d in /data/misc/hide_my_applist_*; do "
        "[ -d \"$d\" ] || continue; "
        f"[ ! -f \"$d/config.json\" ] && [ -f {shlex.quote(hma_src)} ] && cp {shlex.quote(hma_src)} \"$d/config.json\"; "
        "[ -f \"$d/config.json\" ] && chown system:system \"$d/config.json\" && chmod 666 \"$d/config.json\"; "
        "printf '{\"filterCounts\":{}}' > \"$d/filter_count.json\" && chown system:system \"$d/filter_count.json\" && chmod 666 \"$d/filter_count.json\"; "
        "done; "
        "am force-stop com.google.android.gms >/dev/null 2>&1 || true; "
        "am force-stop com.google.android.gms.unstable >/dev/null 2>&1 || true; "
        "am force-stop com.android.vending >/dev/null 2>&1 || true",
        su=True,
        check=False,
    )
    ok(T("detectors_ok"))


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="pocoroot",
        description="POCOROOTNext — Universal Cross-Platform Root, Debloat & Detector Installer for POCO / HyperOS",
    )
    parser.add_argument("--profile", help="Universal HyperOS profile ID (e.g. HOS4). Auto-detected from phone if omitted.")
    parser.add_argument("--device", help="Device codename (e.g. onyx). Auto-detected from connected phone if omitted.")
    parser.add_argument("--kmi", help="Override GKI KMI (e.g. android15-6.6, android14-6.1, android13-5.15).")
    parser.add_argument("--list-profiles", action="store_true", help="List universal OS profiles and supported device boots.")
    parser.add_argument("--check", action="store_true", help="Verify connected device model, OS, and root status.")
    parser.add_argument("--flash", action="store_true", help="Verify device codename in Fastboot and flash its patched boot/init_boot.")
    parser.add_argument("--pull-boot", action="store_true", help="Dump stock init_boot/boot directly from connected phone and patch it.")
    parser.add_argument("--patch-boot", metavar="STOCK_SRC", help="Patch a stock init_boot.img, ROM dir, or Fastboot .tgz with KSU-Next LKM.")
    parser.add_argument("--debloat", action="store_true", help="Remove bloatware while preserving standard system apps.")
    parser.add_argument("--debloat-restore", action="store_true", help="Restore debloated system apps.")
    parser.add_argument("--userspace", action="store_true", help="Install ksud and ksu_susfs binaries.")
    parser.add_argument("--modules", action="store_true", help="Install full KSU-Next/SUSFS/Zygisk/IB module stack.")
    parser.add_argument("--apps", action="store_true", help="Install base minimum companion & Xposed APKs.")
    parser.add_argument("--settings", action="store_true", help="Apply standard HyperOS/Android settings.")
    parser.add_argument("--detectors", action="store_true", help="Apply Play Integrity, SUSFS, HMA, and KSU detector hardening.")
    parser.add_argument("--lang", help="Override interface language (20 languages supported, default: host OS language -> en).")
    parser.add_argument("--auto", action="store_true", help="Run full automated clean-install pipeline.")
    parser.add_argument("--dry-run", action="store_true", help="Show actions without modifying the device.")

    args = parser.parse_args()
    global T
    T = Translator(args.lang)

    if args.list_profiles:
        cmd_list_profiles()
        return 0

    adb_bin = find_tool("adb", REPO_ROOT)
    fastboot_bin = find_tool("fastboot", REPO_ROOT)

    try:
        profile, codename = resolve_profile_and_device(
            REPO_ROOT / "profiles",
            adb_bin,
            fastboot_bin,
            requested_profile=args.profile,
            requested_device=args.device,
        )
    except DeviceMismatchError as exc:
        die(str(exc), 2)
    except (RuntimeError, FileNotFoundError) as exc:
        if not adb_available(adb_bin) and not fastboot_available(fastboot_bin):
            die(T("no_device_connect"), 1)
        die(str(exc), 1)

    ui.banner(
        "POCOROOTNext",
        T("using_profile", profile=profile["id"], os_name=profile["os"]["name"], codename=codename or "auto"),
    )

    if args.pull_boot:
        if not adb_available(adb_bin):
            die("Connect your phone via ADB (with root or custom recovery) to pull stock boot.")
        if not codename:
            die("Could not detect device codename over ADB.")
        dev_meta = find_device_boot(profile, codename)
        partition = detect_flash_partition(adb_bin, fastboot_bin, dev_meta)
        img_name = dev_meta.get("patched_image", f"{partition}.img") if dev_meta else f"{partition}.img"
        boot_dir = Path(profile["_dir"]) / "boots" / codename
        stock_out = boot_dir / f"stock_{partition}.img"
        patched_out = boot_dir / img_name
        ksud = REPO_ROOT / "userspace" / "ksud-uapi6-arm64"
        kmi = _resolve_device_kmi(profile, adb_bin, args.kmi)
        log(f"Pulling stock {partition} from '{codename}' (kmi={kmi})...")
        pull_boot_from_device(adb_bin, stock_out, partition=partition)
        ok(f"Pulled stock image: {stock_out}")
        patch_init_boot(stock_out, patched_out, REPO_ROOT, partition=partition, kmi=kmi)
        (boot_dir / ".kmi").write_text(f"{kmi}\n", encoding="utf-8")
        ok(f"Patched boot image ready: {patched_out}")
        return 0

    if args.patch_boot:
        if not codename:
            die("Connect your phone or pass --device <codename> (e.g. --device onyx) to save the patched boot in the right folder.")
        dev_meta = find_device_boot(profile, codename)
        partition = detect_flash_partition(adb_bin, fastboot_bin, dev_meta)
        img_name = dev_meta.get("patched_image", f"{partition}.img") if dev_meta else f"{partition}.img"
        boot_dir = Path(profile["_dir"]) / "boots" / codename
        out_img = boot_dir / img_name
        kmi = _resolve_device_kmi(profile, adb_bin, args.kmi)
        patch_init_boot(Path(args.patch_boot), out_img, REPO_ROOT, partition=partition, kmi=kmi)
        (boot_dir / ".kmi").write_text(f"{kmi}\n", encoding="utf-8")
        ok(f"Patched boot image saved to: {out_img}")
        return 0

    if args.check:
        cmd_check(profile, codename, adb_bin, fastboot_bin)
        return 0

    if args.flash:
        cmd_flash(profile, codename, adb_bin, fastboot_bin, kmi=args.kmi, dry_run=args.dry_run)
        return 0

    if args.debloat or args.debloat_restore:
        cmd_debloat(profile, codename, adb_bin, restore=args.debloat_restore, dry_run=args.dry_run)
    if args.userspace:
        cmd_install_userspace(profile, codename, adb_bin)
    if args.modules:
        cmd_modules(profile, codename, adb_bin, dry_run=args.dry_run)
    if args.apps:
        cmd_xposed_and_apps(profile, codename, adb_bin, dry_run=args.dry_run)
    if args.settings:
        cmd_settings(profile, codename, adb_bin, dry_run=args.dry_run)
    if args.detectors:
        cmd_detectors(profile, codename, adb_bin, dry_run=args.dry_run)

    if not any([
        args.check, args.flash, args.pull_boot, args.patch_boot, args.debloat, args.debloat_restore,
        args.userspace, args.modules, args.apps, args.settings, args.detectors, args.auto,
    ]):
        log(T("auto_default"))
        args.auto = True

    if args.auto:
        if not args.dry_run and is_stack_installed(adb_bin):
            cmd_check(profile, codename, adb_bin, fastboot_bin)
            ok(T("already_installed"))
            return 0

        if not adb_available(adb_bin):
            if fastboot_available(fastboot_bin) and not args.dry_run:
                die(T("auto_require_adb"), 1)
            if not args.dry_run:
                die(T("no_device_connect"), 1)

        if adb_available(adb_bin) and not adb_has_root(adb_bin):
            dev_meta = find_device_boot(profile, codename)
            boot_dir = Path(dev_meta["_dir"]) if dev_meta else (Path(profile["_dir"]) / "boots" / codename)
            flashed_marker = boot_dir / ".flashed"
            if flashed_marker.is_file() and not args.dry_run:
                ksu_pkg = adb_shell(adb_bin, "pm list packages com.rifsxd.ksunext", check=False)
                cur_rom_ver = adb_shell(adb_bin, "getprop ro.mi.os.version.incremental", check=False).strip()
                rom_ver_file = boot_dir / ".rom_version"
                rom_mismatch = cur_rom_ver and (
                    not rom_ver_file.is_file() or rom_ver_file.read_text(encoding="utf-8").strip() != cur_rom_ver
                )
                if "package:com.rifsxd.ksunext" not in ksu_pkg or rom_mismatch:
                    flashed_marker.unlink(missing_ok=True)
            if not flashed_marker.is_file():
                resolved_kmi = _resolve_device_kmi(profile, adb_bin, args.kmi)
                patched_out = ensure_patched_boot(
                    profile,
                    codename,
                    adb_bin,
                    fastboot_bin=fastboot_bin,
                    kmi=resolved_kmi,
                    dry_run=args.dry_run,
                )
                if patched_out.is_file() and not args.dry_run:
                    log(T("auto_reboot_fb"))
                    run_cmd([adb_bin, "reboot", "bootloader"], check=True)
                    import time
                    for _ in range(120):
                        if fastboot_available(fastboot_bin):
                            break
                        time.sleep(0.5)
                    cmd_flash(profile, codename, adb_bin, fastboot_bin, kmi=resolved_kmi, dry_run=args.dry_run)
                    log(T("wait_adb"))
                    wait_for_adb(adb_bin, timeout_sec=180)

        def _run_step(name: str, fn: Any) -> None:
            if args.dry_run:
                fn()
                return
            for attempt in range(2):
                try:
                    fn()
                    return
                except (RuntimeError, subprocess.CalledProcessError) as exc:
                    if attempt == 1:
                        raise
                    warn(f"Step '{name}' failed ({exc}); waiting for ADB and retrying once...")
                    wait_for_adb(adb_bin, timeout_sec=120)

        ksu_min_code = int(profile.get("root", {}).get("version_code", 33455))
        ui.step_header(1, 7, "Root & KernelSU-Next Manager")
        _run_step(
            "Root & KernelSU-Next Manager",
            lambda: ensure_ksu_manager_and_shell_su(adb_bin, min_version_code=ksu_min_code, dry_run=args.dry_run),
        )
        ui.step_header(2, 7, "Userspace ksud & SUSFS")
        _run_step("Userspace ksud & SUSFS", lambda: cmd_install_userspace(profile, codename, adb_bin))
        ui.step_header(3, 7, "Debloat (Standard Apps Preserved)")
        _run_step("Debloat", lambda: cmd_debloat(profile, codename, adb_bin, dry_run=args.dry_run))
        ui.step_header(4, 7, "KernelSU / Zygisk / Integrity Modules")
        _run_step("Modules", lambda: cmd_modules(profile, codename, adb_bin, dry_run=args.dry_run))
        ui.step_header(5, 7, "Xposed & Companion Apps")
        _run_step("Xposed & Apps", lambda: cmd_xposed_and_apps(profile, codename, adb_bin, dry_run=args.dry_run))
        ui.step_header(6, 7, "HyperOS Settings, Island Wallpaper & OTA")
        _run_step("HyperOS Settings", lambda: cmd_settings(profile, codename, adb_bin, dry_run=args.dry_run))
        ui.step_header(7, 7, "Detector Hardening (PIF, SUSFS, HMA)")
        _run_step("Detector Hardening", lambda: cmd_detectors(profile, codename, adb_bin, dry_run=args.dry_run))
        if not args.dry_run:
            log("Running final debloat pass before reboot...")
            _run_step("Final Debloat", lambda: cmd_debloat(profile, codename, adb_bin, dry_run=args.dry_run))
            log("Rebooting to apply wallpaper, AOD, blur, and detector hardening...")
            run_cmd([adb_bin, "reboot"], check=True)
            wait_for_adb(adb_bin, timeout_sec=180)
            if verify_and_heal_settings(adb_bin):
                log("Rebooting once more to activate healed Zygisk Next...")
                run_cmd([adb_bin, "reboot"], check=True)
                wait_for_adb(adb_bin, timeout_sec=180)
                verify_and_heal_settings(adb_bin)
            cmd_check(profile, codename, adb_bin, fastboot_bin)
        print()
        ok(T("auto_done"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

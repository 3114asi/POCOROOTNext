"""Strict device model, bootloader, and universal HyperOS profile verification."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from adb_fastboot import adb_available, adb_shell, fastboot_available, run_cmd


class DeviceMismatchError(RuntimeError):
    """Raised when the connected phone does not match the selected profile or device boot."""


def load_profile(profile_dir: Path) -> dict[str, Any]:
    """Load a universal OS profile (e.g. profiles/HOS4/profile.json) and its device boots."""
    meta_path = profile_dir / "profile.json"
    if not meta_path.is_file():
        raise FileNotFoundError(f"Missing profile metadata: {meta_path}")
    data = json.loads(meta_path.read_text(encoding="utf-8"))
    data["_dir"] = str(profile_dir)

    boots: dict[str, dict[str, Any]] = {}
    boots_dir = profile_dir / "boots"
    if boots_dir.is_dir():
        for entry in sorted(boots_dir.iterdir()):
            if entry.is_dir() and not entry.name.startswith("_") and (entry / "device.json").is_file():
                dev_meta = json.loads((entry / "device.json").read_text(encoding="utf-8"))
                dev_meta["_dir"] = str(entry)
                boots[dev_meta["codename"].lower()] = dev_meta
    data["_boots"] = boots
    return data


def list_profiles(profiles_root: Path) -> list[dict[str, Any]]:
    """Return all valid universal OS profiles (excluding _template)."""
    result: list[dict[str, Any]] = []
    if not profiles_root.is_dir():
        return result
    for entry in sorted(profiles_root.iterdir()):
        if entry.is_dir() and not entry.name.startswith("_") and (entry / "profile.json").is_file():
            result.append(load_profile(entry))
    return result


def parse_hos_tag(os_version: str, os_name_prop: str = "") -> str:
    """Extract HyperOS major tag (e.g. 'HOS4', 'HOS3') from device build props."""
    for candidate in (os_version, os_name_prop):
        m = re.match(r"^OS(\d+)\b", candidate.strip(), re.IGNORECASE)
        if m:
            return f"HOS{m.group(1)}"
    return ""


def detect_kernel_kmi(kernel_release: str, fallback: str = "android15-6.6") -> str:
    """Extract GKI KMI (e.g. 'android15-6.6', 'android14-6.1') from 'uname -r'."""
    m = re.match(r"^(\d+\.\d+)\.\d+-android(\d+)\b", kernel_release.strip())
    if m:
        return f"android{m.group(2)}-{m.group(1)}"
    return fallback


def is_gki_kernel(kernel_release: str) -> bool:
    """Return True if kernel_release is a GKI 2.0 kernel (5.10+ with -androidN) or unknown/empty."""
    rel = kernel_release.strip()
    if not rel:
        return True
    m = re.match(r"^(\d+)\.(\d+)\.\d+-android(\d+)\b", rel)
    if not m:
        return False
    major, minor = int(m.group(1)), int(m.group(2))
    return (major, minor) >= (5, 10)


def kmi_to_hint(kmi: str) -> str:
    """Convert GKI KMI (e.g. 'android14-6.1') into vermagic prefix hint (e.g. '6.1.')."""
    m = re.search(r"(\d+\.\d+)$", kmi.strip())
    if m:
        return f"{m.group(1)}."
    m2 = re.match(r"^(\d+\.\d+)\.", kmi.strip())
    if m2:
        return f"{m2.group(1)}."
    return "6.6."


def detect_flash_partition(
    adb_bin: str,
    fastboot_bin: str,
    dev_meta: dict[str, Any] | None = None,
) -> str:
    """Detect whether the target device flashes 'init_boot' (Android 13+ GKI) or 'boot'."""
    if dev_meta and dev_meta.get("flash_partition"):
        return str(dev_meta["flash_partition"])

    if fastboot_available(fastboot_bin):
        res = run_cmd([fastboot_bin, "getvar", "partition-type:init_boot"], check=False, timeout=10)
        ptype = _parse_fastboot_var(res.stderr + "\n" + res.stdout, "partition-type:init_boot")
        if ptype and ptype.lower() not in ("unknown", "error", ""):
            return "init_boot"
        res_boot = run_cmd([fastboot_bin, "getvar", "partition-type:boot"], check=False, timeout=10)
        btype = _parse_fastboot_var(res_boot.stderr + "\n" + res_boot.stdout, "partition-type:boot")
        if btype and btype.lower() not in ("unknown", "error", ""):
            return "boot"

    if adb_available(adb_bin):
        if adb_shell(adb_bin, "ls /dev/block/by-name/init_boot* 2>/dev/null || true", check=False).strip():
            return "init_boot"
        if adb_shell(adb_bin, "ls /dev/block/by-name/boot* 2>/dev/null || true", check=False).strip():
            return "boot"
        first_api = adb_shell(adb_bin, "getprop ro.product.first_api_level", check=False).strip()
        if first_api.isdigit() and int(first_api) < 33:
            return "boot"

    return "init_boot"


def _parse_fastboot_var(output: str, var_name: str) -> str:
    pattern = re.compile(rf"^{re.escape(var_name)}:\s*(.+)$", re.MULTILINE | re.IGNORECASE)
    match = pattern.search(output.replace("\r", ""))
    return match.group(1).strip() if match else ""


def get_fastboot_info(fastboot_bin: str) -> dict[str, str]:
    """Read product codename, unlocked state, and active slot from fastboot."""
    prod_res = run_cmd([fastboot_bin, "getvar", "product"], check=False, timeout=10)
    unlock_res = run_cmd([fastboot_bin, "getvar", "unlocked"], check=False, timeout=10)
    slot_res = run_cmd([fastboot_bin, "getvar", "current-slot"], check=False, timeout=10)

    product = _parse_fastboot_var(prod_res.stderr + "\n" + prod_res.stdout, "product")
    unlocked = _parse_fastboot_var(unlock_res.stderr + "\n" + unlock_res.stdout, "unlocked")
    slot = _parse_fastboot_var(slot_res.stderr + "\n" + slot_res.stdout, "current-slot").strip().lstrip("_").lower()
    return {"product": product.lower(), "unlocked": unlocked, "slot": slot}


def get_adb_info(adb_bin: str) -> dict[str, str]:
    """Read device codename, model, HyperOS version, and Android version over ADB."""
    props = {
        "device": adb_shell(adb_bin, "getprop ro.product.device", check=False),
        "vendor_device": adb_shell(adb_bin, "getprop ro.product.vendor.device", check=False),
        "model": adb_shell(adb_bin, "getprop ro.product.model", check=False),
        "android": adb_shell(adb_bin, "getprop ro.build.version.release", check=False),
        "incremental": adb_shell(adb_bin, "getprop ro.build.version.incremental", check=False),
        "os_version": adb_shell(adb_bin, "getprop ro.mi.os.version.incremental", check=False),
        "os_name": adb_shell(adb_bin, "getprop ro.mi.os.version.name", check=False),
        "kernel": adb_shell(adb_bin, "uname -r", check=False),
    }
    if not props["os_version"]:
        props["os_version"] = props["incremental"]
    props["codename"] = (props["device"] or props["vendor_device"]).lower()
    props["hos_tag"] = parse_hos_tag(props["os_version"], props["os_name"])
    return props


def find_device_boot(profile: dict[str, Any], codename: str) -> dict[str, Any] | None:
    """Find per-device boot metadata inside profile['boots'] matching codename or alias."""
    c = codename.lower()
    for dev_meta in profile.get("_boots", {}).values():
        allowed = {dev_meta["codename"].lower(), *[a.lower() for a in dev_meta.get("aliases", [])]}
        if c in allowed:
            return dev_meta
    return None


def verify_fastboot(
    fastboot_bin: str,
    profile: dict[str, Any],
    *,
    expected_codename: str | None = None,
    require_unlocked: bool = True,
) -> dict[str, str]:
    """Verify the connected fastboot device matches the target codename and is unlocked."""
    info = get_fastboot_info(fastboot_bin)
    actual = info["product"]
    if not actual:
        raise DeviceMismatchError("SAFETY ABORT: Could not read 'fastboot getvar product'.")

    if expected_codename:
        dev_meta = find_device_boot(profile, expected_codename)
        allowed = {expected_codename.lower()}
        if dev_meta:
            allowed.update(a.lower() for a in dev_meta.get("aliases", []))
        if actual not in allowed:
            raise DeviceMismatchError(
                f"SAFETY ABORT: Connected fastboot device is '{actual}', "
                f"but expected '{expected_codename}'. Refusing to flash wrong device!"
            )

    if require_unlocked and info["unlocked"].lower() != "yes":
        raise DeviceMismatchError(
            f"SAFETY ABORT: Bootloader appears locked (unlocked={info['unlocked'] or 'unknown'}). "
            "Unlock the bootloader before flashing."
        )
    return info


def verify_adb(
    adb_bin: str,
    profile: dict[str, Any],
    *,
    expected_codename: str | None = None,
    strict_os: bool = True,
) -> dict[str, str]:
    """Verify the connected ADB device matches the OS profile (and optional codename)."""
    info = get_adb_info(adb_bin)
    if not info["codename"]:
        raise DeviceMismatchError("SAFETY ABORT: Could not read ro.product.device over ADB.")

    if expected_codename:
        dev_meta = find_device_boot(profile, expected_codename)
        allowed = {expected_codename.lower()}
        if dev_meta:
            allowed.update(a.lower() for a in dev_meta.get("aliases", []))
        if info["codename"] not in allowed:
            raise DeviceMismatchError(
                f"SAFETY ABORT: Connected ADB device is '{info['codename']}' ({info['model']}), "
                f"but expected '{expected_codename}'."
            )

    if strict_os:
        rom_prefix = profile["os"].get("rom_prefix", "")
        android_cfg = profile["os"].get("android", "")
        allowed_android = (
            [str(x) for x in android_cfg]
            if isinstance(android_cfg, (list, tuple, set))
            else ([str(android_cfg)] if android_cfg else [])
        )
        if rom_prefix and info["os_version"] and not info["os_version"].startswith(rom_prefix):
            raise DeviceMismatchError(
                f"SAFETY ABORT: Device OS '{info['os_version']}' does not match profile '{profile['id']}' "
                f"(expected prefix '{rom_prefix}')."
            )
        if allowed_android and info["android"] and info["android"] not in allowed_android:
            expected_str = "/".join(allowed_android)
            raise DeviceMismatchError(
                f"SAFETY ABORT: Device Android '{info['android']}' does not match profile Android '{expected_str}'."
            )
    return info


def resolve_profile_and_device(
    profiles_root: Path,
    adb_bin: str,
    fastboot_bin: str,
    *,
    requested_profile: str | None = None,
    requested_device: str | None = None,
) -> tuple[dict[str, Any], str]:
    """Resolve universal OS profile (e.g. HOS4) and connected device codename (e.g. onyx)."""
    profiles = list_profiles(profiles_root)
    if not profiles:
        raise FileNotFoundError(f"No OS profiles found in {profiles_root}")

    detected_codename = ""
    detected_hos_tag = ""

    if fastboot_available(fastboot_bin):
        fb = get_fastboot_info(fastboot_bin)
        detected_codename = fb["product"]
    elif adb_available(adb_bin):
        adb_info = get_adb_info(adb_bin)
        detected_codename = adb_info["codename"]
        detected_hos_tag = adb_info["hos_tag"]

    codename = (requested_device or detected_codename).lower()
    if requested_device and detected_codename and requested_device.lower() != detected_codename:
        raise DeviceMismatchError(
            f"SAFETY ABORT: Requested device '{requested_device}' does not match connected phone '{detected_codename}'."
        )

    # 1. Explicit profile (e.g. --profile HOS4)
    if requested_profile:
        exact = profiles_root / requested_profile
        if (exact / "profile.json").is_file():
            return load_profile(exact), codename
        raise FileNotFoundError(f"OS profile '{requested_profile}' not found in {profiles_root}")

    # 2. Auto-detect universal OS profile from connected phone's HyperOS version (e.g. HOS4)
    if detected_hos_tag:
        matches = [p for p in profiles if p["os"].get("hos_tag", "").upper() == detected_hos_tag.upper()]
        if len(matches) == 1:
            return matches[0], codename
        supported = ", ".join(p["id"] for p in profiles)
        raise DeviceMismatchError(
            f"Detected HyperOS '{detected_hos_tag}' on '{codename or 'device'}', "
            f"but only {supported} profiles are available (pass --profile <ID> to override)."
        )

    # 3. Fallback in Fastboot (where HyperOS version isn't exposed): match profiles that have boots/<codename>
    if codename:
        boot_matches = [p for p in profiles if find_device_boot(p, codename) is not None]
        if len(boot_matches) == 1:
            return boot_matches[0], codename
        if len(boot_matches) > 1:
            ids = ", ".join(m["id"] for m in boot_matches)
            raise DeviceMismatchError(
                f"Multiple OS profiles support '{codename}' ({ids}). In Fastboot, pass --profile <HOS_ID> (e.g. --profile HOS4)."
            )

    if len(profiles) == 1 and codename:
        return profiles[0], codename

    raise RuntimeError(
        "Could not auto-detect OS profile. Connect phone via ADB/Fastboot or pass --profile HOS4 (or HOS3 / HOS2)."
    )

"""Strict device model, bootloader, and HyperOS version verification."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from adb_fastboot import adb_available, adb_shell, fastboot_available, run_cmd


class DeviceMismatchError(RuntimeError):
    """Raised when the connected phone does not match the selected profile."""


def load_profile(profile_dir: Path) -> dict[str, Any]:
    """Load and validate profile.json from a profile directory."""
    meta_path = profile_dir / "profile.json"
    if not meta_path.is_file():
        raise FileNotFoundError(f"Missing profile metadata: {meta_path}")
    data = json.loads(meta_path.read_text(encoding="utf-8"))
    data["_dir"] = str(profile_dir)
    return data


def list_profiles(profiles_root: Path) -> list[dict[str, Any]]:
    """Return all valid device profiles (excluding _template)."""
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
    slot = _parse_fastboot_var(slot_res.stderr + "\n" + slot_res.stdout, "current-slot")
    return {"product": product, "unlocked": unlocked, "slot": slot}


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


def verify_fastboot(fastboot_bin: str, profile: dict[str, Any], *, require_unlocked: bool = True) -> dict[str, str]:
    """Verify the connected fastboot device matches the profile codename."""
    info = get_fastboot_info(fastboot_bin)
    expected = profile["device"]["codename"].lower()
    aliases = [a.lower() for a in profile["device"].get("aliases", [])]
    allowed = {expected, *aliases}

    actual = info["product"].lower()
    if not actual or actual not in allowed:
        raise DeviceMismatchError(
            f"SAFETY ABORT: Connected fastboot device is '{info['product'] or 'unknown'}', "
            f"but profile '{profile['id']}' requires '{expected}' ({profile['device']['model']}). "
            "Refusing to flash wrong device!"
        )

    if require_unlocked and info["unlocked"].lower() != "yes":
        raise DeviceMismatchError(
            f"SAFETY ABORT: Bootloader appears locked (unlocked={info['unlocked'] or 'unknown'}). "
            "Unlock the bootloader before flashing."
        )
    return info


def verify_adb(adb_bin: str, profile: dict[str, Any], *, strict_os: bool = True) -> dict[str, str]:
    """Verify the connected ADB device matches the profile codename and OS branch."""
    info = get_adb_info(adb_bin)
    expected = profile["device"]["codename"].lower()
    aliases = [a.lower() for a in profile["device"].get("aliases", [])]
    allowed = {expected, *aliases}

    actual_dev = info["codename"]
    if actual_dev not in allowed:
        raise DeviceMismatchError(
            f"SAFETY ABORT: Connected ADB device is '{actual_dev or 'unknown'}' ({info['model']}), "
            f"but profile '{profile['id']}' requires '{expected}' ({profile['device']['model']})."
        )

    if strict_os:
        rom_prefix = profile["os"].get("rom_prefix", "")
        android_ver = str(profile["os"].get("android", ""))
        if rom_prefix and not info["os_version"].startswith(rom_prefix):
            raise DeviceMismatchError(
                f"SAFETY ABORT: Device OS '{info['os_version']}' does not match profile prefix '{rom_prefix}' "
                f"for '{profile['id']}'. Use the matching profile to avoid bootloops."
            )
        if android_ver and info["android"] and info["android"] != android_ver:
            raise DeviceMismatchError(
                f"SAFETY ABORT: Device Android '{info['android']}' does not match profile Android '{android_ver}'."
            )
    return info


def _match_codename(profile: dict[str, Any], codename: str) -> bool:
    c = codename.lower()
    allowed = {profile["device"]["codename"].lower(), *[a.lower() for a in profile["device"].get("aliases", [])]}
    return c in allowed


def resolve_device_profile(
    profiles_root: Path,
    adb_bin: str,
    fastboot_bin: str,
    *,
    requested: str | None = None,
) -> dict[str, Any]:
    """Resolve profile by exact ID, or by internal codename + live HyperOS version from connected device."""
    profiles = list_profiles(profiles_root)
    if not profiles:
        raise FileNotFoundError(f"No profiles found in {profiles_root}")

    if requested:
        exact = profiles_root / requested
        if (exact / "profile.json").is_file():
            return load_profile(exact)

    # Filter by requested codename (e.g. --profile onyx) or auto-detect from connected phone
    if fastboot_available(fastboot_bin):
        fb = get_fastboot_info(fastboot_bin)
        prod = fb["product"].lower()
        if requested and requested.lower() != prod:
            raise DeviceMismatchError(
                f"SAFETY ABORT: Requested '{requested}' does not match connected fastboot device '{prod}'."
            )
        matches = [p for p in profiles if _match_codename(p, prod)]
        if len(matches) == 1:
            return matches[0]
        if len(matches) > 1:
            ids = ", ".join(m["id"] for m in matches)
            raise DeviceMismatchError(
                f"Multiple HOS profiles exist for '{prod}' ({ids}). In Fastboot, specify --profile <ID>."
            )
        raise DeviceMismatchError(f"No profile found for fastboot device '{prod}'.")

    if adb_available(adb_bin):
        adb_info = get_adb_info(adb_bin)
        dev = adb_info["codename"]
        hos_tag = adb_info["hos_tag"]
        if requested and not any(_match_codename(p, requested) for p in profiles if _match_codename(p, dev)):
            if requested.lower() != dev:
                raise DeviceMismatchError(
                    f"SAFETY ABORT: Requested '{requested}' does not match connected ADB device '{dev}'."
                )

        # Match codename + dynamically pulled HyperOS version (e.g. onyx + HOS4 -> onyx_HOS4)
        matches = [
            p for p in profiles
            if _match_codename(p, dev)
            and (
                not hos_tag
                or p["os"].get("hos_tag", "").upper() == hos_tag.upper()
                or p["os"].get("rom_prefix", "") and adb_info["os_version"].startswith(p["os"]["rom_prefix"])
            )
        ]
        if len(matches) == 1:
            return matches[0]
        if len(matches) > 1:
            ids = ", ".join(m["id"] for m in matches)
            raise DeviceMismatchError(f"Multiple profiles match '{dev}' ({hos_tag}): {ids}. Specify --profile <ID>.")
        raise DeviceMismatchError(
            f"No profile matched connected device '{dev}' (HyperOS='{adb_info['os_version']}', tag='{hos_tag or 'unknown'}')."
        )

    raise RuntimeError(
        "No device detected in ADB or Fastboot mode. Connect phone via USB (ADB or Fastboot), "
        "or specify an exact profile ID (e.g. --profile onyx_HOS4)."
    )

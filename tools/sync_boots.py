#!/usr/bin/env python3
"""Sync stock init_boot.img assets to GitHub Release 'boots' via HTTP Range from Xiaomi OTA feeds."""

from __future__ import annotations

import bz2
import hashlib
import json
import lzma
import os
import struct
import subprocess
import tempfile
import urllib.request
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
TRACKER_URL = "https://raw.githubusercontent.com/XiaomiFirmwareUpdater/miui-updates-tracker/master/data/latest.yml"


def load_registered_devices() -> list[dict[str, Any]]:
    devices: list[dict[str, Any]] = []
    profiles_dir = REPO_ROOT / "profiles"
    for prof in sorted(profiles_dir.iterdir()):
        if not prof.is_dir() or prof.name.startswith("_") or not (prof / "profile.json").is_file():
            continue
        prof_meta = json.loads((prof / "profile.json").read_text(encoding="utf-8"))
        rom_prefix = prof_meta["os"].get("rom_prefix", "")
        boots_dir = prof / "boots"
        if not boots_dir.is_dir():
            continue
        for dev in sorted(boots_dir.iterdir()):
            if dev.is_dir() and not dev.name.startswith("_") and (dev / "device.json").is_file():
                d = json.loads((dev / "device.json").read_text(encoding="utf-8"))
                d["_rom_prefix"] = rom_prefix
                devices.append(d)
    return devices


def get_existing_release_assets(repo: str, tag: str = "boots") -> set[str]:
    res = subprocess.run(
        ["gh", "release", "view", tag, "--repo", repo, "--json", "assets"],
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        return set()
    data = json.loads(res.stdout)
    return {a["name"] for a in data.get("assets", [])}


def extract_init_boot_via_http_range(ota_url: str, partition: str, out_img: Path) -> bool:
    """Stream ONLY the init_boot partition (~8 MB) from a multi-GB Xiaomi OTA .zip using HTTP Range."""
    from remotezip import RemoteZip
    import update_metadata_pb2 as um  # generated in workflow or bundled

    with RemoteZip(ota_url) as rz:
        if "payload.bin" not in rz.namelist():
            return False
        with rz.open("payload.bin") as pf:
            magic = pf.read(4)
            if magic != b"CrAU":
                return False
            version = struct.unpack(">Q", pf.read(8))[0]
            manifest_size = struct.unpack(">Q", pf.read(8))[0]
            sig_size = struct.unpack(">I", pf.read(4))[0] if version > 1 else 0
            manifest_bytes = pf.read(manifest_size)
            pf.read(sig_size)

            manifest = um.DeltaArchiveManifest()
            manifest.ParseFromString(manifest_bytes)
            block_size = manifest.block_size or 4096

            target_part = None
            for part in manifest.partitions:
                if part.partition_name == partition:
                    target_part = part
                    break
            if target_part is None:
                return False

            data_offset = 24 + manifest_size + sig_size
            out_size = target_part.new_partition_info.size
            buf = bytearray(out_size)

            for op in target_part.operations:
                pf.seek(data_offset + op.data_offset)
                raw = pf.read(op.data_length)
                if op.type == um.InstallOperation.REPLACE:
                    chunk = raw
                elif op.type == um.InstallOperation.REPLACE_BZ:
                    chunk = bz2.decompress(raw)
                elif op.type == um.InstallOperation.REPLACE_XZ:
                    chunk = lzma.decompress(raw)
                elif op.type == um.InstallOperation.ZERO:
                    chunk = b"\x00" * (op.dst_extents[0].num_blocks * block_size)
                else:
                    return False

                pos = 0
                for ext in op.dst_extents:
                    byte_off = ext.start_block * block_size
                    byte_len = ext.num_blocks * block_size
                    buf[byte_off : byte_off + byte_len] = chunk[pos : pos + byte_len]
                    pos += byte_len

            out_img.write_bytes(bytes(buf))
            return True


def main() -> int:
    repo = os.environ.get("GITHUB_REPOSITORY", "3114asi/POCOROOTNext")
    devices = load_registered_devices()

    print(f"[*] Fetching {TRACKER_URL}...")
    req = urllib.request.Request(TRACKER_URL, headers={"User-Agent": "POCOROOTNext-Sync/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        updates = yaml.safe_load(resp.read().decode("utf-8"))

    existing = get_existing_release_assets(repo, "boots")
    print(f"[*] Existing assets in 'boots' release: {len(existing)}")

    for item in updates:
        if item.get("method") != "Recovery":
            continue
        item_code = str(item.get("codename", "")).lower()
        item_name = str(item.get("name", "")).lower()
        ver = str(item.get("version", ""))
        link = str(item.get("link", ""))

        # Match either a registered device alias OR any POCO device on HyperOS 4/3
        matched_dev = None
        for dev in devices:
            aliases = {dev["codename"].lower(), *[a.lower() for a in dev.get("aliases", [])]}
            if item_code in aliases:
                matched_dev = dev
                break

        if matched_dev:
            codename = matched_dev["codename"].lower()
            rom_prefix = matched_dev.get("_rom_prefix", "")
            partition = matched_dev.get("flash_partition", "init_boot")
            if rom_prefix and not ver.startswith(rom_prefix):
                continue
            cand_parts = [partition]
        elif "poco" in item_name and ver.startswith(("OS4.", "OS3.", "OS2.")):
            # Normalize regional suffix (e.g. onyx_eea_global -> onyx)
            codename = item_code.split("_")[0]
            cand_parts = ["init_boot", "boot"]
        else:
            continue

        extracted = False
        for part_name in cand_parts:
            asset_name = f"{codename}-{ver}-{part_name}.img"
            if asset_name in existing:
                extracted = True
                break

            print(f"[*] New OTA found: {ver} ({item_code} / {item.get('name')}) -> extracting {asset_name} via HTTP Range...")
            with tempfile.TemporaryDirectory() as tmp:
                out_img = Path(tmp) / asset_name
                try:
                    if extract_init_boot_via_http_range(link, part_name, out_img):
                        subprocess.run(
                            ["gh", "release", "upload", "boots", str(out_img), "--repo", repo, "--clobber"],
                            check=True,
                        )
                        existing.add(asset_name)
                        print(f"[+] Uploaded {asset_name} to release 'boots'!")
                        extracted = True
                        break
                except Exception as exc:
                    print(f"[!] Failed {asset_name}: {exc}")
        if not extracted:
            print(f"[!] Could not extract {cand_parts} from {link}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

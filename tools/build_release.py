#!/usr/bin/env python3
"""Build self-contained POCOROOTNext release archives (universal OS or device-specific)."""

from __future__ import annotations

import argparse
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

INCLUDE_ROOT_FILES = [
    "README.md",
    "DONATE.md",
    "donate.json",
    "CHANGELOG.md",
    "LICENSE",
    "install.sh",
    "install.bat",
]

INCLUDE_DIRS = ["core", "config"]


def build_profile_zip(
    profile_id: str,
    out_dir: Path,
    *,
    device_codename: str | None = None,
    boot_img: Path | None = None,
) -> Path:
    profile_dir = REPO_ROOT / "profiles" / profile_id
    if not (profile_dir / "profile.json").is_file():
        raise FileNotFoundError(f"Unknown OS profile: {profile_id}")

    out_dir.mkdir(parents=True, exist_ok=True)
    suffix = f"{profile_id}-{device_codename}" if device_codename else profile_id
    zip_path = out_dir / f"POCOROOTNext-{suffix}.zip"

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for fname in INCLUDE_ROOT_FILES:
            fpath = REPO_ROOT / fname
            if fpath.is_file():
                zf.write(fpath, fname)

        for dname in INCLUDE_DIRS:
            for item in (REPO_ROOT / dname).rglob("*"):
                if item.is_file() and "__pycache__" not in item.parts:
                    zf.write(item, item.relative_to(REPO_ROOT).as_posix())

        for item in profile_dir.rglob("*"):
            if not item.is_file():
                continue
            rel = item.relative_to(profile_dir)
            if device_codename and rel.parts[0] == "boots" and rel.parts[1] not in (device_codename, "_template"):
                continue
            zf.write(item, item.relative_to(REPO_ROOT).as_posix())

        if boot_img and boot_img.is_file():
            if not device_codename:
                raise ValueError("--device <codename> is required when bundling --boot-img")
            zf.write(boot_img, f"profiles/{profile_id}/boots/{device_codename}/init_boot.img")

    return zip_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Build POCOROOTNext release ZIP.")
    parser.add_argument("--profile", required=True, help="Universal OS profile ID (e.g. HOS4)")
    parser.add_argument("--device", help="Optional device codename (e.g. onyx) to bundle only its boot")
    parser.add_argument("--boot-img", help="Optional path to pre-patched boot/init_boot image")
    parser.add_argument("--out-dir", default=str(REPO_ROOT / "releases"), help="Output directory")
    args = parser.parse_args()

    out = build_profile_zip(
        args.profile,
        Path(args.out_dir),
        device_codename=args.device,
        boot_img=Path(args.boot_img) if args.boot_img else None,
    )
    print(f"[+] Built release archive: {out} ({out.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

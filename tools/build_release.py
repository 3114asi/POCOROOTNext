#!/usr/bin/env python3
"""Build self-contained POCOROOTNext release archives per device profile."""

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


def build_profile_zip(profile_id: str, out_dir: Path, boot_img: Path | None = None) -> Path:
    profile_dir = REPO_ROOT / "profiles" / profile_id
    if not (profile_dir / "profile.json").is_file():
        raise FileNotFoundError(f"Unknown profile: {profile_id}")

    out_dir.mkdir(parents=True, exist_ok=True)
    zip_path = out_dir / f"POCOROOTNext-{profile_id}.zip"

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
            if item.is_file():
                zf.write(item, item.relative_to(REPO_ROOT).as_posix())

        if boot_img and boot_img.is_file():
            import json
            meta = json.loads((profile_dir / "profile.json").read_text(encoding="utf-8"))
            target_name = meta["boot"]["patched_image"]
            zf.write(boot_img, f"profiles/{profile_id}/boot/{target_name}")

    return zip_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Build POCOROOTNext profile release ZIP.")
    parser.add_argument("--profile", required=True, help="Profile ID (e.g. POCOF7_HOS4)")
    parser.add_argument("--boot-img", help="Optional path to pre-patched boot/init_boot image")
    parser.add_argument("--out-dir", default=str(REPO_ROOT / "releases"), help="Output directory")
    args = parser.parse_args()

    out = build_profile_zip(
        args.profile,
        Path(args.out_dir),
        Path(args.boot_img) if args.boot_img else None,
    )
    print(f"[+] Built release archive: {out} ({out.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

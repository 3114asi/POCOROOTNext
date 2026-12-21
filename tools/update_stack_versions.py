#!/usr/bin/env python3
"""Auto-update config/modules.lock and profiles/HOS4/profile.json from upstream GitHub Releases."""

from __future__ import annotations

import argparse
import json
import os
import re
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def _ver_tuple(ver: str) -> tuple[int, ...]:
    return tuple(int(x) for x in re.findall(r"\d+", ver))


def fetch_latest_tag(gh_repo: str, token: str | None = None) -> str | None:
    url = f"https://api.github.com/repos/{gh_repo}/releases/latest"
    headers = {"User-Agent": "POCOROOTNext-Updater/1.0"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data.get("tag_name") or None
    except Exception:
        return None


def update_modules_lock(token: str | None, *, dry_run: bool = False) -> list[str]:
    lock_path = REPO_ROOT / "config" / "modules.lock"
    lines = lock_path.read_text(encoding="utf-8").splitlines()
    new_lines: list[str] = []
    changes: list[str] = []

    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            new_lines.append(line)
            continue

        parts = stripped.split("|")
        if len(parts) < 5 or not parts[2].startswith("github:") or "@" in parts[2]:
            new_lines.append(line)
            continue

        mod_id, cur_ver, src, phase, req = parts[:5]
        gh_repo = src.removeprefix("github:")
        latest = fetch_latest_tag(gh_repo, token)
        if latest and latest != cur_ver and _ver_tuple(latest) >= _ver_tuple(cur_ver):
            changes.append(f"{mod_id}: {cur_ver} -> {latest}")
            new_lines.append(f"{mod_id}|{latest}|{src}|{phase}|{req}")
        else:
            new_lines.append(line)

    if changes and not dry_run:
        lock_path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
    return changes


def update_hos4_profile(token: str | None, *, dry_run: bool = False) -> list[str]:
    prof_path = REPO_ROOT / "profiles" / "HOS4" / "profile.json"
    data = json.loads(prof_path.read_text(encoding="utf-8"))
    changes: list[str] = []

    ksu_tag = fetch_latest_tag("KernelSU-Next/KernelSU-Next", token)
    if ksu_tag and data["root"].get("version") != ksu_tag:
        changes.append(f"KernelSU-Next: {data['root'].get('version', 'unset')} -> {ksu_tag}")
        data["root"]["version"] = ksu_tag

    susfs_tag = fetch_latest_tag("sidex15/susfs4ksu-module", token)
    if susfs_tag:
        m = re.search(r"(\d+\.\d+\.\d+)", susfs_tag)
        susfs_ver = m.group(1) if m else susfs_tag
        cur_susfs = str(data["root"].get("susfs", "0"))
        if susfs_ver != cur_susfs and _ver_tuple(susfs_ver) > _ver_tuple(cur_susfs):
            changes.append(f"SUSFS: {cur_susfs} -> {susfs_ver}")
            data["root"]["susfs"] = susfs_ver

    if changes and not dry_run:
        prof_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return changes


def sync_docs_versions(dry_run: bool = False) -> list[str]:
    """Keep README.md and docs/README.*.md badges/tables in sync with profile.json & modules.lock."""
    prof = json.loads((REPO_ROOT / "profiles" / "HOS4" / "profile.json").read_text(encoding="utf-8"))
    ksu_ver = prof["root"].get("version", "v3.4.2")
    susfs_ver = prof["root"].get("susfs", "2.3.0")

    doc_files = [REPO_ROOT / "README.md", *sorted((REPO_ROOT / "docs").glob("README.*.md"))]
    updated: list[str] = []
    for doc in doc_files:
        text = doc.read_text(encoding="utf-8")
        new_text = re.sub(
            r"KernelSU--Next(?:%20v?[0-9A-Za-z._-]+)?-SUSFS%20[0-9.]+-green",
            f"KernelSU--Next%20{ksu_ver}-SUSFS%20{susfs_ver}-green",
            text,
        )
        new_text = re.sub(
            r"KSU-Next(?:\s+v?[0-9A-Za-z._-]+)?\s+uapi\s+\d+\s+\+\s+SUSFS\s+[0-9.]+",
            f"KSU-Next {ksu_ver} uapi {prof['root']['uapi']} + SUSFS {susfs_ver}",
            new_text,
        )
        if new_text != text:
            updated.append(doc.name)
            if not dry_run:
                doc.write_text(new_text, encoding="utf-8")
    return updated


def main() -> int:
    parser = argparse.ArgumentParser(description="Update POCOROOTNext stack versions from GitHub Releases.")
    parser.add_argument("--dry-run", action="store_true", help="Check updates without writing files.")
    args = parser.parse_args()

    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    changes = update_modules_lock(token, dry_run=args.dry_run) + update_hos4_profile(token, dry_run=args.dry_run)
    doc_updates = sync_docs_versions(dry_run=args.dry_run)
    if doc_updates:
        changes.append(f"docs synced ({len(doc_updates)} files)")

    if not changes:
        print("[*] All modules, KernelSU-Next, and SUSFS are already up to date.")
        return 0

    for c in changes:
        print(f"[+] Updated: {c}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env bash
# POCOROOTNext — Linux / macOS launcher
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if command -v python3 >/dev/null 2>&1; then
  exec python3 "$ROOT/core/pocoroot.py" "$@"
elif command -v python >/dev/null 2>&1; then
  exec python "$ROOT/core/pocoroot.py" "$@"
else
  echo "[-] Python 3 is required. Install python3 and retry." >&2
  exit 1
fi

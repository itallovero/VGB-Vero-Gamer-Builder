#!/usr/bin/env bash
# VGB — Vero Gamer Builder · installer bootstrap (macOS / Linux)
# Uso:  curl -fsSL https://raw.githubusercontent.com/itallovero/VGB-Vero-Gamer-Builder/main/installers/install.sh | bash
#       curl -fsSL .../install.sh | bash -s -- --scope project      (instala só no projeto atual)
#       ./installers/install.sh [--scope global|project] [--project-dir P] [--tag vX.Y.Z] [--offline DIR] [--core-only]
set -euo pipefail
VGB_REPO="${VGB_REPO:-itallovero/VGB-Vero-Gamer-Builder}"
VGB_REF="${VGB_REF:-main}"
CMD="${VGB_COMMAND:-install}"
export VGB_REPO VGB_REF

PY=""
for c in python3 python; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' 2>/dev/null; then
    PY="$c"; break
  fi
done
if [ -z "$PY" ]; then
  echo "[VGB] Python 3.10+ é necessário. Instale em https://www.python.org/downloads/ e rode de novo." >&2
  exit 1
fi

HERE=""
if [ -n "${BASH_SOURCE[0]:-}" ] && [ -f "${BASH_SOURCE[0]}" ]; then
  HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
fi
if [ -n "$HERE" ] && [ -f "$HERE/vgb_installer.py" ]; then
  exec "$PY" "$HERE/vgb_installer.py" "$CMD" "$@"
fi

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
URL="https://raw.githubusercontent.com/$VGB_REPO/$VGB_REF/installers/vgb_installer.py"
if command -v curl >/dev/null 2>&1; then
  curl -fsSL --retry 3 "$URL" -o "$TMP/vgb_installer.py"
elif command -v wget >/dev/null 2>&1; then
  wget -qO "$TMP/vgb_installer.py" "$URL"
else
  echo "[VGB] curl ou wget é necessário." >&2; exit 1
fi
"$PY" "$TMP/vgb_installer.py" "$CMD" "$@"

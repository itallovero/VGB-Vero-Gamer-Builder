#!/usr/bin/env bash
# VGB — Vero Gamer Builder · update (macOS / Linux). Mesmas opções de install.sh
set -euo pipefail
export VGB_COMMAND=update
HERE=""
if [ -n "${BASH_SOURCE[0]:-}" ] && [ -f "${BASH_SOURCE[0]}" ]; then HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; fi
if [ -n "$HERE" ] && [ -f "$HERE/install.sh" ]; then exec bash "$HERE/install.sh" "$@"; fi
curl -fsSL --retry 3 "https://raw.githubusercontent.com/${VGB_REPO:-itallovero/VGB-Vero-Gamer-Builder}/${VGB_REF:-main}/installers/install.sh" | bash -s -- "$@"

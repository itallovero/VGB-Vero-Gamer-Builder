#!/usr/bin/env python3
"""Compatibility wrapper for the original VGB 0.3 `asset-library.py` commands.

The 0.3 tool (scan/import/search/verify/stage-share over assets/library/) was
superseded by the VGB Asset Engine. Old commands keep working and are mapped:

  scan                      -> asset-engine.py stats
  import --source X [--apply] [--category C --source-name S --pack P]
                            -> asset-engine.py add X ... (dry-run unless --apply)
  search [termos] [--kind mesh|texture] [--limit N]
                            -> asset-engine.py search
  verify [--scope shared]   -> asset-engine.py validate  /  licenses --list public
  stage-share               -> tools/package_release.py (repository) — public packages
                               contain only assets with proven redistribution rights.
"""
import argparse
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("asset_engine", HERE / "asset-engine.py")
engine = importlib.util.module_from_spec(spec)
spec.loader.exec_module(engine)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("scan")
    p = sub.add_parser("import"); p.add_argument("--source", required=True); p.add_argument("--apply", action="store_true")
    p.add_argument("--category", default="outros"); p.add_argument("--source-name"); p.add_argument("--pack")
    p = sub.add_parser("search"); p.add_argument("terms", nargs="*"); p.add_argument("--kind"); p.add_argument("--limit", type=int, default=20)
    p = sub.add_parser("verify"); p.add_argument("--scope", choices=["library", "shared"], default="library")
    sub.add_parser("stage-share")
    a = ap.parse_args()
    if a.cmd == "scan":
        return engine.main(["stats"])
    if a.cmd == "import":
        name = a.source_name or Path(a.source).stem
        argv = ["add", a.source, "--category", a.category, "--source-name", name, "--pack", a.pack or name]
        return engine.main(argv + ([] if a.apply else ["--dry-run"]))
    if a.cmd == "search":
        kind = {"mesh": "model", "model": "model", "texture": "texture"}.get(a.kind or "", None)
        return engine.main(["search", " ".join(a.terms), "--limit", str(a.limit)] + (["--kind", kind] if kind else []))
    if a.cmd == "verify":
        return engine.main(["validate"] if a.scope == "library" else ["licenses", "--list", "public"])
    print("stage-share foi substituído por tools/package_release.py no repositório da VGB "
          "(gera vgb-core.zip, vgb-assets-part-NNN.zip só com assets redistribuíveis, manifest.json e SHA256SUMS.txt).")
    return 0


if __name__ == "__main__":
    sys.exit(main() or 0)

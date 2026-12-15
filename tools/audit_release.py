#!/usr/bin/env python3
"""VGB — audit a Release folder before publishing (Python 3.10+, stdlib only).

Checks the output of tools/package_release.py:
  - every package listed in SHA256SUMS.txt exists and matches its SHA-256; nothing unlisted is published;
  - asset parts are < 2 GiB, only contain vgb/assets/biblioteca-3d/..., pass the zip CRC test, contain no
    executable/script files and no file from a pack whose license does not allow redistribution
    (skills/vgb/licenses/license-evidence.json, redistributable = false);
  - manifest.json counts match the parts; the public catalog only lists packed files;
  - text metadata (manifest, sums, exclusion report) carries no local absolute paths or e-mail addresses.

  python tools/audit_release.py dist
Exit code 0 = PASS, 1 = FAIL (problems printed as JSON).
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import sys
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

REPO = Path(__file__).resolve().parents[1]
EVIDENCE = REPO / "skills" / "vgb" / "licenses" / "license-evidence.json"
GITHUB_LIMIT = 2 * 1024 ** 3
PREFIX = "vgb/assets/biblioteca-3d/"
EXEC_EXT = {".exe", ".dll", ".bat", ".cmd", ".ps1", ".psm1", ".sh", ".msi", ".scr", ".vbs", ".vbe", ".js", ".jse",
            ".wsf", ".jar", ".com", ".so", ".dylib", ".lnk", ".py", ".pyc", ".app", ".apk", ".hta", ".cpl", ".reg"}
LOCAL_PATH = re.compile(r"(?i)(\b[a-z]:\\\\|/home/[^/\s\"]+/|/Users/[^/\s\"]+/|/tmp/|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,})")


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def restricted_scopes() -> list[str]:
    rules = json.loads(EVIDENCE.read_text(encoding="utf-8"))["rules"]
    return [r["scope"] for r in rules if not r.get("redistributable")]


def audit(dist: Path) -> dict:
    problems: list[str] = []
    sums_file = dist / "SHA256SUMS.txt"
    if not sums_file.is_file():
        return dict(status="FAIL", problems=["SHA256SUMS.txt ausente"])
    sums = {}
    for line in sums_file.read_text(encoding="utf-8").splitlines():
        if line.strip():
            digest, name = line.split(None, 1)
            sums[name.strip().lstrip("*")] = digest.lower()
    published = {p.name for p in dist.iterdir() if p.is_file()} - {"SHA256SUMS.txt"}
    for name in sorted(published - set(sums)):
        problems.append(f"{name}: não listado no SHA256SUMS.txt")
    for name, digest in sorted(sums.items()):
        p = dist / name
        if not p.is_file():
            problems.append(f"{name}: listado no SHA256SUMS.txt mas ausente")
        elif sha256(p) != digest:
            problems.append(f"{name}: SHA-256 diferente do SHA256SUMS.txt")

    restricted = restricted_scopes()
    manifest = json.loads((dist / "manifest.json").read_text(encoding="utf-8"))
    packed: set[str] = set()
    for part in manifest.get("parts", []):
        p = dist / part["name"]
        if not p.is_file():
            continue
        if p.stat().st_size >= GITHUB_LIMIT:
            problems.append(f"{p.name}: maior que 2 GiB")
        with zipfile.ZipFile(p) as z:
            bad = z.testzip()
            if bad:
                problems.append(f"{p.name}: CRC inválido em {bad}")
            names = [i.filename for i in z.infolist() if not i.is_dir()]
        if len(names) != part["files"]:
            problems.append(f"{p.name}: {len(names)} arquivos, manifest diz {part['files']}")
        for n in names:
            pp = PurePosixPath(n)
            if not n.startswith(PREFIX) or ".." in pp.parts:
                problems.append(f"{p.name}: caminho fora da biblioteca: {n}")
                continue
            rel = n[len(PREFIX):]
            if pp.suffix.lower() in EXEC_EXT:
                problems.append(f"{p.name}: executável/script: {rel}")
            if any(rel.startswith(s) for s in restricted):
                problems.append(f"{p.name}: licença sem redistribuição: {rel}")
            packed.add(rel)
    if len(packed) != manifest.get("library_files"):
        problems.append(f"manifest.library_files={manifest.get('library_files')} mas as partes têm {len(packed)}")

    catalog_rows = None
    cat = dist / "vgb-catalog-public.zip"
    if cat.is_file():
        with zipfile.ZipFile(cat) as z, tempfile.TemporaryDirectory() as tmp:
            z.extract("vgb/catalog/asset-index.sqlite", tmp)
            con = sqlite3.connect(Path(tmp) / "vgb" / "catalog" / "asset-index.sqlite")
            rows = {r[0]: r[1] for r in con.execute("SELECT rel_path, redistributable FROM assets")}
            con.close()
        catalog_rows = len(rows)
        if set(rows) != packed:
            problems.append(f"catálogo público difere das partes: {len(set(rows) - packed)} a mais, {len(packed - set(rows))} a menos")
        if any(v != 1 for v in rows.values()):
            problems.append("catálogo público tem linhas não redistribuíveis")
    elif manifest.get("edition") == "public":
        problems.append("vgb-catalog-public.zip ausente")

    for name in ("manifest.json", "SHA256SUMS.txt", "vgb-excluded-by-license.json"):
        p = dist / name
        if p.is_file():
            hits = sorted(set(LOCAL_PATH.findall(p.read_text(encoding="utf-8"))))
            if hits:
                problems.append(f"{name}: caminhos locais ou e-mails: {hits[:5]}")

    return dict(status="FAIL" if problems else "PASS", packages=len(sums), library_files=len(packed),
                library_bytes=manifest.get("library_bytes"), excluded_files=manifest.get("excluded_files"),
                catalog_assets=catalog_rows, download_bytes=sum((dist / n).stat().st_size for n in sums if (dist / n).is_file()),
                problems=problems)


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    args = argv if argv is not None else sys.argv[1:]
    if len(args) != 1:
        print(__doc__)
        return 2
    report = audit(Path(args[0]).expanduser().resolve(strict=True))
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""VGB — empacotador de Release (Python 3.10+, stdlib only).

Gera, a partir de uma instalação da skill com a biblioteca indexada (padrão: ~/.claude/skills/vgb):

  vgb-core.zip                 a skill sem a biblioteca (verificada pelo MANIFEST.sha256.json)
  vgb-assets-part-NNN.zip      biblioteca 3D em partes de até --part-size (padrão 1 GiB), SÓ arquivos redistribuíveis
  vgb-excluded-by-license.json lista do que ficou de fora e por quê (licença restrita ou desconhecida)
  manifest.json                versão, partes, tamanhos, SHA-256 e quantidade de arquivos
  SHA256SUMS.txt               formato sha256sum (o instalador verifica cada download contra ele)

Depois é só criar a Release no GitHub e anexar TODOS os arquivos da pasta de saída
(pela página "Draft a new release" ou com: gh release create v1.0.0 dist/* --title "VGB v1.0.0").

  python tools/package_release.py --skill "%USERPROFILE%\\.claude\\skills\\vgb" --out dist --version 1.0.0
  python tools/package_release.py --skill skills/vgb --core-only --out dist   # só o núcleo (CI)
  python tools/package_release.py --all --out backup     # backup local COMPLETO (inclui restritos) — nunca publique

O limite do GitHub é 2 GiB por arquivo de Release; 1 GiB deixa margem e acelera retomadas.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sqlite3
import sys
import time
import zipfile
from pathlib import Path

GITHUB_LIMIT = 2 * 1024 ** 3
STORED = {".png", ".jpg", ".jpeg", ".webp", ".ktx2", ".basis", ".zip", ".gz", ".mp3", ".ogg", ".m4a", ".mp4", ".webm"}


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def default_skill() -> Path:
    env = os.environ.get("CLAUDE_CONFIG_DIR")
    return (Path(env) if env else Path.home() / ".claude") / "skills" / "vgb"


def read_version(skill: Path) -> str:
    try:
        for line in (skill / "references" / "changelog.md").read_text(encoding="utf-8").splitlines():
            if line.startswith("## "):
                return line[3:].split()[0]
    except OSError:
        pass
    return "0.0.0"


def build_core(skill: Path, out: Path) -> dict:
    sys.path.insert(0, str(skill / "scripts"))
    import vgb  # noqa: E402  (módulo da própria skill)
    vgb.verify(skill)
    files = vgb.file_set(skill)
    dest = out / "vgb-core.zip"
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for rel, src in sorted(files.items()):
            z.write(src, f"vgb/{rel}")
        z.write(skill / vgb.MANIFEST, f"vgb/{vgb.MANIFEST}")
    return dict(name=dest.name, size=dest.stat().st_size, sha256=sha256_file(dest), files=len(files) + 1)


def select_library(skill: Path, include_all: bool):
    lib = skill / "assets" / "biblioteca-3d"
    db = skill / "catalog" / "asset-index.sqlite"
    if not db.exists():
        raise SystemExit(f"Catálogo ausente: {db}. Rode antes: python \"{skill / 'scripts' / 'asset-engine.py'}\" index")
    con = sqlite3.connect(db)
    rows = con.execute("SELECT rel_path, redistributable, license, license_class FROM assets").fetchall()
    con.close()
    catalog = {r[0]: r for r in rows}
    include, excluded = [], []
    for here, _dirs, names in os.walk(lib):
        for n in names:
            p = Path(here) / n
            rel = p.relative_to(lib).as_posix()
            row = catalog.get(rel)
            if row is None:
                excluded.append(dict(path=rel, reason="fora do catálogo (rode asset-engine.py update)"))
            elif include_all or row[1] == 1:
                include.append((rel, p, p.stat().st_size))
            else:
                excluded.append(dict(path=rel, license=row[2], license_class=row[3],
                                     reason="licença sem autorização comprovada de redistribuição"))
    include.sort()
    return include, excluded


def build_parts(files, out: Path, part_size: int, prefix: str) -> list[dict]:
    parts, batch, acc = [], [], 0
    groups = []
    for item in files:
        if item[2] > GITHUB_LIMIT - (16 << 20):
            raise SystemExit(f"Arquivo maior que o limite do GitHub (2 GiB): {item[0]}")
        if batch and acc + item[2] > part_size:
            groups.append(batch)
            batch, acc = [], 0
        batch.append(item)
        acc += item[2]
    if batch:
        groups.append(batch)
    for i, group in enumerate(groups, 1):
        dest = out / f"{prefix}-part-{i:03d}.zip"
        with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True) as z:
            for rel, src, _size in group:
                ctype = zipfile.ZIP_STORED if src.suffix.lower() in STORED else zipfile.ZIP_DEFLATED
                z.write(src, f"vgb/assets/biblioteca-3d/{rel}", compress_type=ctype)
        size = dest.stat().st_size
        if size >= GITHUB_LIMIT:
            raise SystemExit(f"{dest.name} passou de 2 GiB; use --part-size menor.")
        parts.append(dict(name=dest.name, size=size, sha256=sha256_file(dest), files=len(group),
                          bytes_uncompressed=sum(s for _r, _p, s in group),
                          first=group[0][0], last=group[-1][0]))
        print(f"[VGB] {dest.name}: {len(group)} arquivos, {size / 2**20:.1f} MiB", flush=True)
    return parts


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--skill", type=Path, default=default_skill())
    ap.add_argument("--out", type=Path, default=Path("dist"))
    ap.add_argument("--version", default=None)
    ap.add_argument("--part-size", type=int, default=1024 ** 3, help="bytes por parte (padrão 1 GiB, máx. < 2 GiB)")
    ap.add_argument("--all", action="store_true", help="inclui assets NÃO redistribuíveis (backup local; nunca publique)")
    ap.add_argument("--no-core", action="store_true")
    ap.add_argument("--core-only", action="store_true", help="só vgb-core.zip + SHA256SUMS (usado pelo CI de Release)")
    args = ap.parse_args(argv)
    if args.part_size >= GITHUB_LIMIT:
        raise SystemExit("--part-size precisa ser menor que 2 GiB.")
    skill = args.skill.expanduser().resolve(strict=True)
    out = args.out.expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    if any(out.glob("*.zip")):
        raise SystemExit(f"A pasta de saída já tem zips: {out}. Use uma pasta vazia.")
    version = args.version or read_version(skill)
    if args.core_only:
        core = build_core(skill, out)
        (out / "SHA256SUMS.txt").write_text(f"{core['sha256']}  {core['name']}\n", encoding="utf-8")
        print(json.dumps(dict(out=str(out), version=version, core=core), ensure_ascii=False, indent=2))
        return 0
    files, excluded = select_library(skill, args.all)
    prefix = f"vgb-local-full-backup-{version}" if args.all else "vgb-assets"
    core = None if args.no_core else build_core(skill, out)
    parts = build_parts(files, out, args.part_size, prefix)
    (out / "vgb-excluded-by-license.json").write_text(json.dumps(dict(count=len(excluded), files=excluded), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    manifest = dict(name="vgb", display_name="VGB — Vero Gamer Builder", version=version,
                    created=time.strftime("%Y-%m-%dT%H:%M:%S"), edition="local-full-backup" if args.all else "public",
                    library_root="assets/biblioteca-3d", core=core, parts=parts,
                    library_files=len(files), library_bytes=sum(s for _r, _p, s in files), excluded_files=len(excluded))
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    entries = ([core] if core else []) + parts
    sums = [f"{e['sha256']}  {e['name']}" for e in entries]
    sums += [f"{sha256_file(out / n)}  {n}" for n in ("manifest.json", "vgb-excluded-by-license.json")]
    (out / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n", encoding="utf-8")
    print(json.dumps(dict(out=str(out), version=version, parts=len(parts), library_files=len(files),
                          excluded=len(excluded)), ensure_ascii=False, indent=2))
    if args.all:
        print("[VGB] ATENÇÃO: backup completo inclui assets sem licença de redistribuição. NÃO publique estes arquivos.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

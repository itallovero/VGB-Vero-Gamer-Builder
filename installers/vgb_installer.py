#!/usr/bin/env python3
"""VGB — Vero Gamer Builder · instalador multiplataforma (Python 3.10+, stdlib only).

Comandos:
  install    instala a skill (global ~/.claude/skills/vgb ou por projeto .claude/skills/vgb) e baixa a biblioteca 3D
  update     atualiza o núcleo e baixa só os pacotes de assets que mudaram (preserva biblioteca e catálogo)
  uninstall  move a instalação para ~/.claude/vgb-backups (recuperável); --purge apaga de vez
  restore    restaura o backup mais recente
  status     mostra o que está instalado

Opções principais: --scope global|project, --project-dir PASTA, --tag vX.Y.Z, --ref main, --offline PASTA,
--source PASTA (cópia local de skills/vgb ou do repositório), --core-only, --no-reindex, --purge, --repo dono/repo.

Segurança: nunca pede privilégios de administrador, não altera configurações do Claude Code nem do sistema,
verifica o manifesto SHA-256 do núcleo (scripts/vgb.py verify) antes da troca atômica e guarda backup da versão anterior.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

NAME = "vgb"
DEFAULT_REPO = os.environ.get("VGB_REPO", "itallovero/VGB-Vero-Gamer-Builder")
UA = "vgb-installer/1.0"
# Payloads que sobrevivem a update/restore (têm verificação própria via asset-engine.py validate).
PRESERVE = ["assets/biblioteca-3d", "catalog/asset-index.sqlite", "catalog/asset-index.json",
            "catalog/thumbnails", "catalog/logs", ".vgb-install.json"]


def _utf8_io() -> None:
    """Windows consoles/pipes default to cp1252: force UTF-8 for our output and child processes."""
    os.environ.setdefault("PYTHONUTF8", "1")
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def log(msg: str) -> None:
    print(f"[VGB] {msg}", flush=True)


def claude_home() -> Path:
    env = os.environ.get("CLAUDE_CONFIG_DIR")
    return Path(env).expanduser() if env else Path.home() / ".claude"


def destination(args) -> Path:
    if args.scope == "project":
        proj = Path(args.project_dir or os.getcwd()).expanduser().resolve(strict=True)
        return proj / ".claude" / "skills" / NAME
    return claude_home() / "skills" / NAME


def backups_dir() -> Path:
    return claude_home() / "vgb-backups"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ------------------------------------------------------------------ core acquisition
def is_skill_dir(p: Path) -> bool:
    return (p / "SKILL.md").is_file() and (p / "scripts" / "vgb.py").is_file() and (p / "MANIFEST.sha256.json").is_file()


def find_skill(root: Path) -> Path | None:
    for cand in [root, root / "skills" / NAME, root / NAME]:
        if is_skill_dir(cand):
            return cand
    for sk in sorted(root.glob("*/skills/vgb")) + sorted(root.glob("*/vgb")):
        if is_skill_dir(sk):
            return sk
    return None


def safe_extract(zip_path: Path, out: Path) -> None:
    out = out.resolve()
    with zipfile.ZipFile(zip_path) as z:
        for info in z.infolist():
            n = info.filename.replace("\\", "/")
            parts = PurePosixPath(n).parts
            if n.startswith("/") or (len(n) > 1 and n[1] == ":") or ".." in parts or ((info.external_attr >> 16) & 0o170000) == 0o120000:
                raise SystemExit(f"Arquivo inseguro no pacote, instalação abortada: {info.filename}")
            target = (out / n).resolve()
            if target != out and out not in target.parents:
                raise SystemExit(f"Caminho fora da pasta de destino: {info.filename}")
            if info.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with z.open(info) as src, target.open("wb") as dst:
                shutil.copyfileobj(src, dst, 1 << 20)


def fetch(url: str, dest: Path) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r, dest.open("wb") as f:
        shutil.copyfileobj(r, f, 1 << 20)


def release_core(repo: str, tag: str | None):
    """Return (url, sha256) of vgb-core.zip in the Release, or None."""
    api = f"https://api.github.com/repos/{repo}/releases/" + (f"tags/{tag}" if tag else "latest")
    try:
        with urllib.request.urlopen(urllib.request.Request(api, headers={"User-Agent": UA, "Accept": "application/vnd.github+json"}), timeout=60) as r:
            rel = json.load(r)
    except urllib.error.HTTPError as e:
        if e.code in (404, 403):
            return None
        raise
    assets = {a["name"]: a for a in rel.get("assets", [])}
    if "vgb-core.zip" not in assets:
        return None
    sha = None
    if "SHA256SUMS.txt" in assets:
        with urllib.request.urlopen(urllib.request.Request(assets["SHA256SUMS.txt"]["browser_download_url"], headers={"User-Agent": UA}), timeout=60) as r:
            for line in r.read().decode().splitlines():
                p = line.split()
                if len(p) >= 2 and p[-1].lstrip("*") == "vgb-core.zip":
                    sha = p[0].lower()
    digest = assets["vgb-core.zip"].get("digest") or ""
    sha = sha or (digest.split(":", 1)[1] if digest.startswith("sha256:") else None)
    return assets["vgb-core.zip"]["browser_download_url"], sha, rel.get("tag_name")


def acquire_core(args, work: Path) -> tuple[Path, str]:
    if args.source:
        sk = find_skill(Path(args.source).expanduser().resolve(strict=True))
        if not sk:
            raise SystemExit(f"--source não contém a skill vgb: {args.source}")
        return sk, f"local:{sk}"
    if args.offline:
        off = Path(args.offline).expanduser().resolve(strict=True)
        sk = find_skill(off)
        if sk:
            return sk, f"offline:{off.name}"
        core = off / "vgb-core.zip"
        if core.is_file():
            sums = off / "SHA256SUMS.txt"
            if sums.is_file():
                expected = next((l.split()[0] for l in sums.read_text().splitlines() if l.strip().endswith("vgb-core.zip")), None)
                if expected and sha256_file(core) != expected.lower():
                    raise SystemExit("SHA-256 de vgb-core.zip não confere com SHA256SUMS.txt.")
            safe_extract(core, work / "core")
            sk = find_skill(work / "core")
            if sk:
                return sk, f"offline:{off.name}/vgb-core.zip"
        raise SystemExit(f"Pasta offline sem vgb-core.zip nem skills/vgb: {off}")
    here = Path(__file__).resolve().parent.parent
    if not args.remote and find_skill(here) and (here / "installers").is_dir():
        return find_skill(here), f"checkout:{here.name}"
    rc = None if args.ref_explicit else release_core(args.repo, args.tag)
    if rc:
        url, sha, tag = rc
        z = work / "vgb-core.zip"
        log(f"Baixando vgb-core.zip da Release {tag}...")
        fetch(url, z)
        if sha and sha256_file(z) != sha:
            raise SystemExit("SHA-256 de vgb-core.zip não confere com a Release.")
        safe_extract(z, work / "core")
        sk = find_skill(work / "core")
        if sk:
            return sk, f"release:{tag}"
    ref = args.tag or args.ref
    url = f"https://github.com/{args.repo}/archive/{ref}.zip"
    log(f"Baixando a skill de github.com/{args.repo} ({ref})...")
    z = work / "repo.zip"
    fetch(url, z)
    safe_extract(z, work / "repo")
    sk = find_skill(work / "repo")
    if not sk:
        raise SystemExit("O arquivo baixado não contém skills/vgb.")
    return sk, f"github:{args.repo}@{ref}"


def verify_core(skill: Path) -> None:
    r = subprocess.run([sys.executable, str(skill / "scripts" / "vgb.py"), "verify"], capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    if r.returncode != 0 or '"PASS"' not in r.stdout:
        raise SystemExit(f"Verificação de integridade do núcleo falhou:\n{(r.stdout + r.stderr).strip()[-1200:]}")


# ------------------------------------------------------------------ swap helpers
def copy_core(src: Path, stage: Path) -> None:
    def ignore(d, names):
        rel = Path(d).resolve().relative_to(src.resolve()).as_posix()
        skip = {"__pycache__", ".git"}
        out = [n for n in names if n in skip or n.endswith(".pyc")]
        for p in PRESERVE:
            parent, _, leaf = p.rpartition("/")
            if (parent or ".") == rel and leaf in names:
                out.append(leaf)
        return out
    shutil.copytree(src, stage, ignore=ignore)


def move_payloads(old: Path, new: Path) -> list[str]:
    moved = []
    for rel in PRESERVE:
        s, d = old / rel, new / rel
        if s.exists() and not d.exists():
            d.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(s), str(d))
            moved.append(rel)
    return moved


def backup_path() -> Path:
    b = backups_dir()
    b.mkdir(parents=True, exist_ok=True)
    return b / f"vgb-{time.strftime('%Y%m%d-%H%M%S')}-{time.time_ns()}"


def swap_in(stage: Path, dest: Path) -> Path | None:
    old_backup = None
    if dest.exists() or dest.is_symlink():
        if dest.is_symlink():
            raise SystemExit(f"Destino é um link simbólico; recusado: {dest}")
        move_payloads(dest, stage)
        old_backup = backup_path()
        shutil.move(str(dest), str(old_backup))
    dest.parent.mkdir(parents=True, exist_ok=True)
    os.replace(stage, dest) if stage.parent == dest.parent else shutil.move(str(stage), str(dest))
    return old_backup


def run_library_sync(dest: Path, args) -> dict | None:
    cmd = [sys.executable, str(dest / "scripts" / "library-sync.py"), "sync", "--repo", args.repo]
    if args.tag:
        cmd += ["--tag", args.tag]
    if args.offline:
        cmd += ["--offline", str(Path(args.offline).expanduser().resolve())]
    if args.no_reindex:
        cmd.append("--no-reindex")
    log("Sincronizando a biblioteca 3D (library-sync.py)...")
    r = subprocess.run(cmd, stdout=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    if r.returncode != 0:
        log("A sincronização da biblioteca falhou; a skill foi instalada e você pode repetir depois com:")
        log(f'  python "{dest / "scripts" / "library-sync.py"}" sync')
        return None
    try:
        return json.loads(r.stdout)
    except ValueError:
        return None


# ------------------------------------------------------------------ commands
def cmd_install(args, update=False) -> int:
    dest = destination(args)
    if update and not dest.exists():
        log(f"Nenhuma instalação em {dest}; fazendo instalação nova.")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".vgb-work-", dir=dest.parent) as tmp:
        work = Path(tmp)
        src, origin = acquire_core(args, work)
        log(f"Origem: {origin}")
        verify_core(src)
        stage = work / NAME
        copy_core(src, stage)
        verify_core(stage)
        old = swap_in(stage, dest)
    verify_core(dest)
    state_file = dest / ".vgb-install.json"
    try:
        state = json.loads(state_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        state = {}
    state.update(core=dict(origin=origin, installed_at=time.strftime("%Y-%m-%dT%H:%M:%S"), scope=args.scope, repo=args.repo))
    state_file.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    log(f"Skill instalada em: {dest}")
    if old:
        log(f"Versão anterior guardada em: {old}")
    lib = None if args.core_only else run_library_sync(dest, args)
    if lib:
        log(f"Biblioteca: {lib.get('status')} · {lib.get('library_files', 0)} arquivos em assets/biblioteca-3d")
    print()
    print("  ✔ VGB — Vero Gamer Builder pronta.")
    print("    Abra o Claude Code em qualquer projeto e digite:  /vgb crie um jogo de corrida 3D em Three.js")
    print("    (ou só descreva o jogo — a skill ativa pelo contexto). Se não aparecer, abra uma nova sessão.")
    if args.core_only or not lib or lib.get("library_files", 0) == 0:
        print(f'    Biblioteca 3D: rode depois  python "{dest / "scripts" / "library-sync.py"}" sync')
    return 0


def cmd_uninstall(args) -> int:
    dest = destination(args)
    if not dest.exists():
        log(f"Nada instalado em {dest}.")
        return 0
    if args.purge:
        shutil.rmtree(dest)
        log(f"Removido definitivamente: {dest}")
    else:
        b = backup_path()
        shutil.move(str(dest), str(b))
        log(f"Desinstalado. Backup recuperável em: {b}")
        log("Para restaurar: install com VGB_COMMAND=restore (ou -Command restore). Para apagar de vez: uninstall --purge")
    return 0


def cmd_restore(args) -> int:
    dest = destination(args)
    b = backups_dir()
    cands = sorted([p for p in b.glob("vgb-*") if is_skill_dir(p)], key=lambda p: int(p.name.rsplit("-", 1)[-1]) if p.name.rsplit("-", 1)[-1].isdigit() else 0, reverse=True) if b.is_dir() else []
    if not cands:
        raise SystemExit(f"Nenhum backup em {b}.")
    latest = cands[0]
    verify_core(latest)
    with tempfile.TemporaryDirectory(prefix=".vgb-work-", dir=dest.parent if dest.parent.exists() else None) as tmp:
        stage = Path(tmp) / NAME
        shutil.move(str(latest), str(stage))
        old = swap_in(stage, dest)
    log(f"Restaurado de {latest.name} para {dest}" + (f"; versão substituída guardada em {old}" if old else ""))
    return 0


def cmd_status(args) -> int:
    dest = destination(args)
    info = dict(destination=str(dest), installed=dest.exists())
    if dest.exists():
        r = subprocess.run([sys.executable, str(dest / "scripts" / "vgb.py"), "verify"], capture_output=True, text=True, encoding="utf-8", errors="replace")
        info["core_integrity"] = "PASS" if '"PASS"' in r.stdout else "FAIL"
        r = subprocess.run([sys.executable, str(dest / "scripts" / "library-sync.py"), "status"], capture_output=True, text=True, encoding="utf-8", errors="replace")
        try:
            info["library"] = json.loads(r.stdout)
        except ValueError:
            info["library"] = None
        try:
            info["install"] = json.loads((dest / ".vgb-install.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
    b = backups_dir()
    info["backups"] = sorted(p.name for p in b.glob("vgb-*")) if b.is_dir() else []
    print(json.dumps(info, indent=2, ensure_ascii=False))
    return 0


def main(argv=None) -> int:
    if sys.version_info < (3, 10):
        raise SystemExit("VGB requer Python 3.10 ou superior.")
    _utf8_io()
    ap = argparse.ArgumentParser(prog="vgb-installer", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", nargs="?", default="install", choices=["install", "update", "uninstall", "restore", "status"])
    ap.add_argument("--scope", choices=["global", "project"], default=os.environ.get("VGB_SCOPE", "global"))
    ap.add_argument("--project-dir", default=os.environ.get("VGB_PROJECT_DIR"))
    ap.add_argument("--repo", default=DEFAULT_REPO)
    ap.add_argument("--tag", default=os.environ.get("VGB_TAG") or None, help="Release/tag (ex.: v1.0.0)")
    ap.add_argument("--ref", default=None, help="branch do código quando não há vgb-core.zip na Release (padrão: main)")
    ap.add_argument("--offline", default=os.environ.get("VGB_OFFLINE") or None)
    ap.add_argument("--source", default=None)
    ap.add_argument("--remote", action="store_true", help="ignora o checkout local e baixa do GitHub")
    ap.add_argument("--core-only", action="store_true", default=os.environ.get("VGB_CORE_ONLY") == "1")
    ap.add_argument("--no-reindex", action="store_true")
    ap.add_argument("--purge", action="store_true")
    args = ap.parse_args(argv)
    args.ref_explicit = args.ref is not None
    args.ref = args.ref or os.environ.get("VGB_REF") or "main"
    try:
        if args.command in ("install", "update"):
            return cmd_install(args, update=args.command == "update")
        return {"uninstall": cmd_uninstall, "restore": cmd_restore, "status": cmd_status}[args.command](args)
    except urllib.error.URLError as e:
        raise SystemExit(f"Falha de rede: {e}. Verifique a conexão ou use --offline.")


if __name__ == "__main__":
    sys.exit(main())

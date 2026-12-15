#!/usr/bin/env python3
"""VGB Library Sync — baixa a biblioteca 3D nativa do GitHub Releases (stdlib only).

Uso (a partir de qualquer pasta):
  python library-sync.py status
  python library-sync.py sync [--repo dono/repo] [--tag vX.Y.Z] [--offline PASTA] [--no-reindex] [--force]

O que faz:
  1. Lê a Release mais recente que contém pacotes de assets (ou --tag) pela API pública do GitHub, ou uma pasta offline.
  2. Escolhe os pacotes de assets (*.zip, exceto vgb-core*.zip e backups locais).
  3. Baixa com retomada (HTTP Range) para um cache, verifica SHA-256 contra SHA256SUMS.txt,
     manifest.json ou o digest que o GitHub publica para cada arquivo da Release.
  4. Extrai com proteção contra zip-slip/links para <skill>/assets/biblioteca-3d/. Aceita zips com raiz
     vgb/assets/biblioteca-3d/, assets/biblioteca-3d/, biblioteca-3d/, organizados por fonte como na coleção
     original (KayKit/block-bits/... → terrenos/kaykit/block-bits/..., via catalog/rules/packs.json) ou a própria raiz.
  5. Pula pacotes já instalados com o mesmo hash (atualização incremental) e reindexa o catálogo.

Nunca executa nada que venha dos pacotes; executáveis e scripts são ignorados e listados no relatório.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(os.environ.get("VGB_SKILL_ROOT") or Path(__file__).resolve().parents[1]).resolve()
LIBRARY = ROOT / "assets" / "biblioteca-3d"
STATE = ROOT / ".vgb-install.json"
DEFAULT_REPO = os.environ.get("VGB_REPO", "itallovero/VGB-Vero-Gamer-Builder")
MARKERS = ("assets/biblioteca-3d/", "biblioteca-3d/")
BLOCKED_EXT = {".exe", ".msi", ".bat", ".cmd", ".com", ".scr", ".ps1", ".psm1", ".vbs", ".vbe", ".wsf",
               ".dll", ".sys", ".sh", ".bash", ".command", ".app", ".jar", ".lnk", ".reg", ".pif", ".hta"}
UA = "vgb-library-sync/1.0"
CHUNK = 1024 * 1024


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
    print(f"[VGB] {msg}", file=sys.stderr, flush=True)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(CHUNK), b""):
            h.update(chunk)
    return h.hexdigest()


def cache_dir() -> Path:
    base = os.environ.get("VGB_CACHE_DIR")
    if base:
        return Path(base)
    if os.name == "nt" and os.environ.get("LOCALAPPDATA"):
        return Path(os.environ["LOCALAPPDATA"]) / "vgb" / "cache"
    return Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "vgb"


def load_state() -> dict:
    try:
        return json.loads(STATE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save_state(state: dict) -> None:
    tmp = STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, STATE)


# ------------------------------------------------------------------ network
def http_get(url: str, accept: str | None = None, timeout: int = 60):
    req = urllib.request.Request(url, headers={"User-Agent": UA, **({"Accept": accept} if accept else {})})
    return urllib.request.urlopen(req, timeout=timeout)


def get_release(repo: str, tag: str | None) -> dict | None:
    api = f"https://api.github.com/repos/{repo}/releases/" + (f"tags/{tag}" if tag else "latest")
    try:
        with http_get(api, "application/vnd.github+json") as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        if e.code == 403:
            raise SystemExit("GitHub recusou a consulta (limite de requisições da API). Tente de novo em alguns minutos.")
        raise


def download(url: str, dest: Path, expected_size: int | None = None, retries: int = 4) -> None:
    """Download with resume via HTTP Range into dest (atomic rename at the end)."""
    part = dest.with_name(dest.name + ".part")
    dest.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(1, retries + 1):
        have = part.stat().st_size if part.exists() else 0
        if expected_size and have == expected_size:
            break
        headers = {"User-Agent": UA}
        if have:
            headers["Range"] = f"bytes={have}-"
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=120) as r:
                mode = "ab" if have and r.status == 206 else "wb"
                total = expected_size or (int(r.headers.get("Content-Length", 0)) + (have if mode == "ab" else 0))
                done = have if mode == "ab" else 0
                last = 0.0
                with part.open(mode) as f:
                    for chunk in iter(lambda: r.read(CHUNK), b""):
                        f.write(chunk)
                        done += len(chunk)
                        if total and time.time() - last > 2:
                            log(f"  {dest.name}: {done / total:6.1%} ({done >> 20} / {total >> 20} MiB)")
                            last = time.time()
            break
        except urllib.error.HTTPError as e:
            if e.code == 416 and have:  # already complete
                break
            if attempt == retries:
                raise
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError):
            if attempt == retries:
                raise
        log(f"  falha no download, nova tentativa {attempt + 1}/{retries} (retomando)...")
        time.sleep(2 * attempt)
    os.replace(part, dest)


# ------------------------------------------------------------------ release resolution
def is_asset_pack(name: str) -> bool:
    n = name.lower()
    return n.endswith(".zip") and not n.startswith("vgb-core") and "backup" not in n and "catalog" not in n


def parse_sums(text: str) -> dict:
    sums = {}
    for line in text.splitlines():
        parts = line.strip().split()
        if len(parts) >= 2 and len(parts[0]) == 64:
            sums[parts[-1].lstrip("*")] = parts[0].lower()
    return sums


def list_releases(repo: str) -> list[dict]:
    url = f"https://api.github.com/repos/{repo}/releases?per_page=30"
    try:
        with http_get(url, "application/vnd.github+json") as r:
            return [x for x in json.load(r) if not x.get("draft") and not x.get("prerelease")]
    except urllib.error.HTTPError as e:
        if e.code == 403:
            raise SystemExit("GitHub recusou a consulta (limite de requisições da API). Tente de novo em alguns minutos.")
        if e.code == 404:
            return []
        raise


def resolve_online(repo: str, tag: str | None) -> tuple[str, list[dict]]:
    """--tag: that Release. Otherwise the newest published Release that contains asset packs
    (a later core-only Release such as v1.0.1 must not hide the library)."""
    if tag:
        rel = get_release(repo, tag)
    else:
        rel = next((r for r in list_releases(repo) if any(is_asset_pack(a["name"]) for a in r.get("assets", []))), None)
    if rel is None:
        raise LookupError(f"Nenhuma Release {'com a tag ' + tag if tag else 'com pacotes de assets publicada'} em github.com/{repo}.")
    assets = {a["name"]: a for a in rel.get("assets", [])}
    sums = {}
    if "SHA256SUMS.txt" in assets:
        with http_get(assets["SHA256SUMS.txt"]["browser_download_url"]) as r:
            sums = parse_sums(r.read().decode("utf-8", "replace"))
    packs = []
    for name, a in sorted(assets.items()):
        if not is_asset_pack(name):
            continue
        digest = a.get("digest") or ""
        sha = sums.get(name) or (digest.split(":", 1)[1] if digest.startswith("sha256:") else None)
        packs.append(dict(name=name, url=a["browser_download_url"], size=a.get("size"), sha256=sha,
                          sha_source="SHA256SUMS.txt" if name in sums else ("github-digest" if sha else None)))
    return rel.get("tag_name", tag or "latest"), packs


def resolve_offline(folder: Path) -> tuple[str, list[dict]]:
    folder = folder.expanduser().resolve(strict=True)
    sums = parse_sums((folder / "SHA256SUMS.txt").read_text(encoding="utf-8")) if (folder / "SHA256SUMS.txt").exists() else {}
    packs = [dict(name=p.name, path=p, size=p.stat().st_size, sha256=sums.get(p.name),
                  sha_source="SHA256SUMS.txt" if p.name in sums else None)
             for p in sorted(folder.glob("*.zip")) if is_asset_pack(p.name)]
    return f"offline:{folder.name}", packs


# ------------------------------------------------------------------ safe extraction
def safe_rel(name: str) -> PurePosixPath | None:
    n = name.replace("\\", "/")
    p = PurePosixPath(n)
    if not n or n.startswith("/") or (len(n) > 1 and n[1] == ":") or any(x in ("..",) for x in p.parts):
        return None
    return p


def original_prefixes() -> list[tuple[str, str]]:
    """(original collection prefix, library prefix) pairs from catalog/rules/packs.json, longest first.
    Lets the library be published as zips organised by source (e.g. KayKit/block-bits/...)."""
    try:
        packs = json.loads((ROOT / "catalog" / "rules" / "packs.json").read_text(encoding="utf-8"))["packs"]
    except (OSError, ValueError, KeyError):
        return []
    pairs = [(v["original_prefix"].rstrip("/") + "/", k if k.endswith("/") else k + "/")
             for k, v in packs.items() if v.get("original_prefix")]
    return sorted(pairs, key=lambda x: -len(x[0]))


def extract_pack(zip_path: Path, library: Path) -> dict:
    report = dict(extracted=0, skipped_identical=0, blocked=[], unsafe=[], outside_library=0)
    library.mkdir(parents=True, exist_ok=True)
    lib_resolved = library.resolve()
    with zipfile.ZipFile(zip_path) as z:
        infos = [i for i in z.infolist() if not i.is_dir()]
        names = [i.filename.replace("\\", "/") for i in infos]
        marker = next((m for m in MARKERS if any(m in n for n in names)), None)
        prefixes = [] if marker else original_prefixes()
        for info, name in zip(infos, names):
            mode = info.external_attr >> 16
            if stat.S_ISLNK(mode):
                report["unsafe"].append(name)
                continue
            if marker:
                i = name.find(marker)
                if i < 0:
                    report["outside_library"] += 1
                    continue
                name = name[i + len(marker):]
            elif prefixes:
                mapped = next((lib + name[len(orig):] for orig, lib in prefixes if name.startswith(orig)), None)
                if mapped:
                    report["remapped"] = report.get("remapped", 0) + 1
                    name = mapped
            rel = safe_rel(name)
            if rel is None:
                report["unsafe"].append(info.filename)
                continue
            if rel.suffix.lower() in BLOCKED_EXT:
                report["blocked"].append(rel.as_posix())
                continue
            target = (library / Path(*rel.parts)).resolve()
            if lib_resolved not in target.parents:
                report["unsafe"].append(info.filename)
                continue
            if target.exists() and target.stat().st_size == info.file_size:
                h = hashlib.sha256()
                with z.open(info) as src:
                    for chunk in iter(lambda: src.read(CHUNK), b""):
                        h.update(chunk)
                if h.hexdigest() == sha256_file(target):
                    report["skipped_identical"] += 1
                    continue
            target.parent.mkdir(parents=True, exist_ok=True)
            tmp = target.with_name(target.name + ".vgbtmp")
            with z.open(info) as src, tmp.open("wb") as dst:
                shutil.copyfileobj(src, dst, CHUNK)
            os.replace(tmp, target)
            report["extracted"] += 1
    return report


# ------------------------------------------------------------------ commands
def reindex() -> dict:
    engine = ROOT / "scripts" / "asset-engine.py"
    log("Reindexando o catálogo (asset-engine.py index)...")
    r = subprocess.run([sys.executable, str(engine), "index"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise SystemExit(f"Falha ao indexar: {r.stderr.strip()[-800:]}")
    try:
        return json.loads(r.stdout)
    except ValueError:
        return {"output": r.stdout.strip()[-400:]}


def count_library() -> tuple[int, int]:
    files = size = 0
    if LIBRARY.is_dir():
        for here, _dirs, names in os.walk(LIBRARY):
            for n in names:
                files += 1
                try:
                    size += (Path(here) / n).stat().st_size
                except OSError:
                    pass
    return files, size


def cmd_status(_args) -> dict:
    files, size = count_library()
    state = load_state().get("library", {})
    return dict(skill_root=str(ROOT), library=str(LIBRARY), library_files=files, library_bytes=size,
                catalog=(ROOT / "catalog" / "asset-index.sqlite").exists(), installed_from=state.get("source"),
                packs_installed=sorted(state.get("packs", {})), synced_at=state.get("synced_at"))


def cmd_sync(args) -> dict:
    try:
        source, packs = resolve_offline(Path(args.offline)) if args.offline else resolve_online(args.repo, args.tag)
    except LookupError as e:
        log(str(e))
        log("A skill continua funcionando sem a biblioteca; rode este comando de novo quando os pacotes forem publicados.")
        return dict(status="NO_RELEASE", detail=str(e), **cmd_status(args))
    if not packs:
        log(f"A Release {source} não contém pacotes de assets (*.zip).")
        return dict(status="NO_ASSET_PACKS", source=source, **cmd_status(args))
    state = load_state()
    lib_state = state.setdefault("library", {})
    installed = lib_state.setdefault("packs", {})
    results, cache = [], cache_dir() / "downloads"
    for p in packs:
        name, expected = p["name"], p.get("sha256")
        if not args.force and expected and installed.get(name) == expected and LIBRARY.is_dir():
            log(f"{name}: já instalado (mesmo SHA-256), pulando.")
            results.append(dict(name=name, status="UNCHANGED"))
            continue
        if "path" in p:
            local = p["path"]
        else:
            local = cache / name
            if local.exists() and expected and sha256_file(local) == expected:
                log(f"{name}: usando cópia em cache.")
            else:
                log(f"{name}: baixando ({(p.get('size') or 0) >> 20} MiB)...")
                download(p["url"], local, p.get("size"))
        actual = sha256_file(local)
        if expected and actual != expected:
            local.unlink(missing_ok=True) if "path" not in p else None
            raise SystemExit(f"SHA-256 não confere para {name}: esperado {expected}, obtido {actual}. Nada foi extraído deste pacote.")
        if not expected:
            log(f"{name}: AVISO — a Release não publica checksum para este arquivo; hash calculado {actual[:16]}...")
        log(f"{name}: extraindo com verificação de caminhos...")
        rep = extract_pack(local, LIBRARY)
        installed[name] = actual
        lib_state.update(source=source, synced_at=time.strftime("%Y-%m-%dT%H:%M:%S"))
        save_state(state)
        if "path" not in p and not args.keep_cache:
            local.unlink(missing_ok=True)
        results.append(dict(name=name, status="INSTALLED", sha256=actual, sha_verified=bool(expected),
                            sha_source=p.get("sha_source"), **rep))
    index = None if args.no_reindex else reindex()
    return dict(status="SYNCED", source=source, packs=results, index=index, **cmd_status(args))


def main(argv=None) -> int:
    _utf8_io()
    ap = argparse.ArgumentParser(prog="library-sync", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status", help="mostra o estado da biblioteca local")
    s = sub.add_parser("sync", help="baixa/atualiza a biblioteca a partir do GitHub Releases ou de uma pasta offline")
    s.add_argument("--repo", default=DEFAULT_REPO)
    s.add_argument("--tag", help="tag da Release (padrão: latest)")
    s.add_argument("--offline", help="pasta com os zips da Release (e SHA256SUMS.txt, se houver)")
    s.add_argument("--no-reindex", action="store_true")
    s.add_argument("--force", action="store_true", help="reinstala pacotes mesmo com hash igual")
    s.add_argument("--keep-cache", action="store_true", help="mantém os zips baixados no cache")
    args = ap.parse_args(argv)
    result = cmd_status(args) if args.cmd == "status" else cmd_sync(args)
    sys.stdout.write(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

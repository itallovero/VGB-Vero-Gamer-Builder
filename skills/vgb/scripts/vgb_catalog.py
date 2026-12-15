"""VGB catalog: SQLite (FTS5) + JSON index of the native 3D library.

All paths are resolved from this file's location (the installed skill), never
from the original workspace. Standard library only.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vgb_formats as F  # noqa: E402

SCHEMA_VERSION = 3


# ------------------------------------------------------------------ paths
class Paths:
    def __init__(self, root: Path | None = None):
        env = os.environ.get("VGB_SKILL_ROOT")
        self.root = Path(root or env or Path(__file__).resolve().parent.parent).resolve()
        self.library = self.root / "assets" / "biblioteca-3d"
        self.catalog = self.root / "catalog"
        self.db = self.catalog / "asset-index.sqlite"
        self.json = self.catalog / "asset-index.json"
        self.rules = self.catalog / "rules"
        self.licenses = self.root / "licenses" / "license-evidence.json"
        self.licenses_local = self.root / "licenses" / "license-evidence.local.json"
        self.compat_tests = self.catalog / "compat-tests.json"
        self.thumbs = self.catalog / "thumbnails"
        self.logs = self.catalog / "logs"


def xp(p: Path | str) -> str:
    """Extended-length path on Windows (works without LongPathsEnabled)."""
    s = str(Path(p).resolve())
    if os.name == "nt" and not s.startswith("\\\\?\\"):
        return "\\\\?\\" + s
    return s


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(xp(p), "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def asset_id(rel: str) -> str:
    return "vgb-" + hashlib.sha256(rel.encode("utf-8")).hexdigest()[:12]


def load_json(p: Path, default):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


# ------------------------------------------------------------------ rules
class Rules:
    def __init__(self, paths: Paths):
        self.packs = load_json(paths.rules / "packs.json", {"packs": {}})["packs"]
        kw = load_json(paths.rules / "keywords.json", {"category_terms": {}, "synonyms": {}})
        self.terms = kw["category_terms"]
        self.synonyms = kw["synonyms"]
        self.names = load_json(paths.rules / "display-names.json", {"names": {}})["names"]
        self.compat = load_json(paths.rules / "engine-compat.json", {"engines": {}})
        lic = load_json(paths.licenses, {"rules": []})["rules"] + load_json(paths.licenses_local, {"rules": []})["rules"]
        self.lic_exact = {}
        self.lic_prefix = []
        for r in lic:
            if r["scope"].endswith("/"):
                self.lic_prefix.append(r)
            else:
                self.lic_exact.setdefault(r["scope"], []).append(r)
        self.lic_prefix.sort(key=lambda r: len(r["scope"]), reverse=True)
        tests = load_json(paths.compat_tests, {"tests": []})
        self.tests = tests.get("tests", [])

    def pack_for(self, rel: str):
        best = None
        for root in self.packs:
            if rel.startswith(root) and (best is None or len(root) > len(best)):
                best = root
        if best:
            return best, self.packs[best]
        parts = rel.split("/")
        if len(parts) >= 3:  # user-added packs: <cat>/<source>/<pack>/...
            root = "/".join(parts[:3]) + "/"
            return root, {"source": parts[1], "source_title": parts[1], "pack": parts[2], "category": parts[0],
                          "subcategory": None, "style": None, "style_source": None, "source_url": None}
        return "", {"source": None, "source_title": None, "pack": None, "category": "outros", "subcategory": None,
                    "style": None, "style_source": None, "source_url": None}

    def license_for(self, rel: str):
        """Most specific evidence wins: exact file rules, then longest prefix."""
        exact = self.lic_exact.get(rel)
        if exact:
            # prefer a confirmed (redistributable) rule if several exist
            return sorted(exact, key=lambda r: not r["redistributable"])[0]
        for r in self.lic_prefix:
            if rel.startswith(r["scope"]):
                return r
        return None


TOKEN = re.compile(r"[A-Za-z]+|\d+")
STOPWORDS = {"de", "da", "do", "das", "dos", "com", "sem", "para", "por", "um", "uma", "uns", "umas", "e", "ou", "o", "a",
             "os", "as", "no", "na", "em", "the", "an", "and", "or", "with", "for", "of", "to", "in", "on"}


def fold(text: str) -> str:
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))


def tokens(text: str) -> list[str]:
    text = re.sub(r"([a-z])([A-Z])", r"\1 \2", fold(text))
    text = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1 \2", text)
    return [t.lower() for t in TOKEN.findall(text) if len(t) > 1 or t.isdigit()]


def humanize(stem: str) -> str:
    words = re.sub(r"([a-z])([A-Z])", r"\1 \2", stem)
    words = re.sub(r"[_\-]+", " ", words).strip()
    return " ".join(w[:1].upper() + w[1:] for w in words.split())


def norm_stem(name: str) -> str:
    s = name.lower()
    for ext in (".gltf.glb", ".glb", ".gltf", ".fbx", ".obj", ".dae", ".stl", ".ply", ".mtl"):
        if s.endswith(ext):
            return s[: -len(ext)]
    return s.rsplit(".", 1)[0]


# ------------------------------------------------------------------ schema
DDL = """
CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS assets(
  id TEXT PRIMARY KEY, rel_path TEXT UNIQUE NOT NULL, name TEXT, description TEXT,
  category TEXT, subcategory TEXT, category_source TEXT, kind TEXT, format TEXT,
  pack_root TEXT, source TEXT, pack TEXT, source_url TEXT,
  size INTEGER, mtime_ns INTEGER, sha256 TEXT,
  style TEXT, style_source TEXT, bbox TEXT, triangles INTEGER, meshes INTEGER,
  materials TEXT, textures TEXT, rigged INTEGER, joints INTEGER, rig TEXT,
  animations TEXT, anim_count INTEGER, engines TEXT, dependencies TEXT,
  license TEXT, license_class TEXT, redistributable INTEGER, attribution TEXT, license_evidence TEXT,
  keywords TEXT, status TEXT, status_reason TEXT, operational INTEGER,
  variant_group TEXT, dup_of TEXT, embedded_meta TEXT, extra TEXT, thumbnail TEXT, indexed_at TEXT);
CREATE INDEX IF NOT EXISTS ix_cat ON assets(category);
CREATE INDEX IF NOT EXISTS ix_fmt ON assets(format);
CREATE INDEX IF NOT EXISTS ix_sha ON assets(sha256);
CREATE INDEX IF NOT EXISTS ix_var ON assets(variant_group);
CREATE VIRTUAL TABLE IF NOT EXISTS assets_fts USING fts5(id UNINDEXED, name, description, keywords, category, pack,
  tokenize='unicode61 remove_diacritics 2');
"""

COLS = ["id", "rel_path", "name", "description", "category", "subcategory", "category_source", "kind", "format",
        "pack_root", "source", "pack", "source_url", "size", "mtime_ns", "sha256", "style", "style_source", "bbox",
        "triangles", "meshes", "materials", "textures", "rigged", "joints", "rig", "animations", "anim_count",
        "engines", "dependencies", "license", "license_class", "redistributable", "attribution", "license_evidence",
        "keywords", "status", "status_reason", "operational", "variant_group", "dup_of", "embedded_meta", "extra",
        "thumbnail", "indexed_at"]
JSON_COLS = {"bbox", "materials", "textures", "rig", "animations", "engines", "dependencies", "license_evidence",
             "embedded_meta", "extra"}


def connect(paths: Paths) -> sqlite3.Connection:
    paths.catalog.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(paths.db)
    con.row_factory = sqlite3.Row
    con.executescript(DDL)
    return con


def row_to_dict(row) -> dict:
    d = dict(row)
    for k in JSON_COLS:
        if d.get(k):
            try:
                d[k] = json.loads(d[k])
            except ValueError:
                pass
    for k in ("rigged", "redistributable", "operational"):
        if d.get(k) is not None:
            d[k] = bool(d[k])
    return d


# ------------------------------------------------------------------ record
def classify_category(rel: str, kind: str, info: dict, pack: dict, rules: Rules):
    if kind == "texture":
        return "texturas", None, "tipo-de-arquivo"
    if kind == "material-library":
        return "materiais", None, "tipo-de-arquivo"
    if kind == "buffer":
        return pack.get("category"), pack.get("subcategory"), "dependencia-do-pacote"
    if kind == "animation":
        return "animacoes", None, "conteudo:somente-animacao"
    if kind in ("document", "link", "other", "active-content"):
        return "outros", "documentacao" if kind == "document" else None, "tipo-de-arquivo"
    base = pack.get("category") or "outros"
    sub = pack.get("subcategory")
    src = "heuristica:pacote"
    name_tokens = set(tokens(Path(rel).stem)) | set(tokens(rules.names.get(rel, "")))
    if "/animations/" in rel.lower() and info.get("animations") and info.get("rig", {}).get("skinned"):
        return "animacoes", None, "heuristica:caminho+conteudo(animações e rig)"
    if base in ("outros", "objetos-interativos", "personagens", "construcoes", "urbano", "terrenos", "arquitetura", "natureza"):
        for cat, terms in rules.terms.items():
            hit = next((t for t in terms if t in name_tokens), None)
            if hit and cat.split("/")[0] != base:
                c = cat.split("/")
                return c[0], c[1] if len(c) > 1 else None, f"heuristica:nome-arquivo:{hit}"
    return base, sub, src


def engines_for(ext: str, rules: Rules, rel: str) -> dict:
    out = {}
    for eng, spec in rules.compat.get("engines", {}).items():
        if spec.get("sprite_workflow"):
            continue
        if ext in spec.get("native", []):
            st = "nativo"
        elif ext in spec.get("package", {}):
            st = "via-pacote:" + spec["package"][ext]
        elif ext in spec.get("convert", []):
            st = "requer-conversao"
        else:
            continue
        rec = {"route": st, "status": "por-formato-nao-testado"}
        for t in rules.tests:
            if t.get("engine") == eng and (t.get("asset") == rel or (t.get("format") == ext and t.get("scope") == "format-sample" and t.get("asset") == rel)):
                rec["status"] = "testado-ok" if t.get("result") == "PASS" else "testado-falhou"
                rec["test"] = {k: t.get(k) for k in ("version", "date", "evidence", "result")}
        out[eng] = rec
    return out


def build_record(paths: Paths, rules: Rules, p: Path, st: os.stat_result, digest: str) -> dict:
    rel = p.relative_to(paths.library).as_posix()
    ext = p.suffix.lower()
    kind = F.kind_for(ext)
    info, status, reason = {}, "ok", None
    if kind == "link":
        status, reason = "link-externo", "atalho/página externa, não é asset"
    elif kind == "active-content":
        status, reason = "conteudo-ativo", "arquivo executável/script: nunca executar; fora da biblioteca operacional"
    else:
        try:
            info = F.inspect(p)
        except F.FormatError as exc:
            status, reason = "corrompido", str(exc)[:300]
        except OSError as exc:
            status, reason = "ilegivel", str(exc)[:300]
    if kind == "model" and info.get("kind_hint") == "animation":
        kind = "animation"
    if kind == "model" and ext not in F.INSPECTORS and status == "ok":
        status, reason = "formato-nao-inspecionado", f"{ext}: metadados não verificáveis pela VGB"
    pack_root, pack = rules.pack_for(rel)
    cat, sub, cat_src = classify_category(rel, kind, info, pack, rules)
    lic = rules.license_for(rel)
    stem = p.name[: -len(".gltf.glb")] if p.name.lower().endswith(".gltf.glb") else p.stem
    display = rules.names.get(rel) or humanize(stem)
    rig = info.get("rig") or {}
    anims = info.get("animations") or []
    tri = info.get("triangles")
    desc_bits = [{"model": "Modelo 3D", "animation": "Animação", "texture": "Textura", "material-library": "Biblioteca de materiais MTL",
                  "buffer": "Buffer binário glTF", "document": "Documento", "link": "Link externo"}.get(kind, "Arquivo"),
                 ext.lstrip(".").upper(), f"do pacote {pack.get('pack')} ({pack.get('source_title')})" if pack.get("pack") else ""]
    if tri is not None and kind in ("model", "animation"):
        desc_bits.append(f"{tri} triângulos")
    if rig.get("skinned"):
        desc_bits.append(f"rig com {rig.get('joints')} ossos")
    if anims:
        desc_bits.append(f"{len(anims)} animações")
    if info.get("width"):
        desc_bits.append(f"{info['width']}x{info['height']} px")
    kw = set(tokens(rel)) | set(tokens(display)) | {ext.lstrip("."), kind, cat or ""}
    if sub:
        kw.add(sub)
    if anims:
        kw |= {"animated", "animation", "animacao", "animado"}
    if rig.get("skinned"):
        kw |= {"rigged", "rig", "skinned"}
    for a in anims[:200]:
        kw |= set(tokens(a))
    for m in (info.get("materials") or [])[:50]:
        kw |= set(tokens(m))
    extra = {k: info[k] for k in ("fbx_version", "fbx_encoding", "unit_scale_factor", "up_axis", "unit_meter", "stl_encoding",
                                  "ply_format", "faces", "vertices", "width", "height", "embedded_binary", "extensions_required", "generator")
             if info.get(k) not in (None, [], "")}
    return {
        "id": asset_id(rel), "rel_path": rel, "name": display, "description": ", ".join(b for b in desc_bits if b) + ".",
        "category": cat, "subcategory": sub, "category_source": cat_src, "kind": kind, "format": ext.lstrip("."),
        "pack_root": pack_root, "source": pack.get("source"), "pack": pack.get("pack"), "source_url": pack.get("source_url"),
        "size": st.st_size, "mtime_ns": st.st_mtime_ns, "sha256": digest,
        "style": pack.get("style"), "style_source": pack.get("style_source"),
        "bbox": info.get("bbox"), "triangles": tri, "meshes": info.get("meshes"),
        "materials": info.get("materials"), "textures": info.get("textures"),
        "rigged": bool(rig.get("skinned")), "joints": rig.get("joints"), "rig": rig or None,
        "animations": anims, "anim_count": len(anims),
        "engines": engines_for(ext, rules, rel) if kind in ("model", "animation") else {},
        "dependencies": [dict(d) for d in info.get("dependencies", [])],
        "license": lic["license"] if lic else "desconhecida",
        "license_class": lic["class"] if lic else "desconhecida",
        "redistributable": bool(lic and lic["redistributable"]),
        "attribution": lic.get("attribution") if lic else None,
        "license_evidence": {"evidence": lic["evidence"], "scope": lic["scope"], "note": lic.get("note")} if lic else None,
        "keywords": " ".join(sorted(k for k in kw if k)),
        "status": status, "status_reason": reason, "operational": None,
        "variant_group": (pack_root + str(Path(rel).parent.name) + "/" + norm_stem(p.name)) if kind in ("model", "animation") else None,
        "dup_of": None, "embedded_meta": info.get("embedded_meta") or None, "extra": extra or None,
        "thumbnail": None, "indexed_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }


def _store(con, rec):
    vals = [json.dumps(rec[c], ensure_ascii=False) if c in JSON_COLS and rec[c] is not None else rec[c] for c in COLS]
    vals = [int(v) if isinstance(v, bool) else v for v in vals]
    con.execute(f"INSERT OR REPLACE INTO assets({','.join(COLS)}) VALUES({','.join('?' * len(COLS))})", vals)


# --------------------------------------------------------- global passes
def _resolve_dependencies(con, paths: Paths):
    """Resolve dependency references against the files actually present."""
    rows = con.execute("SELECT rel_path, pack_root, sha256 FROM assets").fetchall()
    exact = {r["rel_path"] for r in rows}
    sha_of = {r["rel_path"]: r["sha256"] for r in rows}

    def common(a: str, b: str) -> int:
        n = 0
        for x, y in zip(a.split("/"), b.split("/")):
            if x != y:
                break
            n += 1
        return n
    lower = {}
    by_base = {}
    for r in rows:
        lower.setdefault(r["rel_path"].lower(), r["rel_path"])
        by_base.setdefault((r["pack_root"], r["rel_path"].rsplit("/", 1)[-1].lower()), []).append(r["rel_path"])
    for r in con.execute("SELECT id, rel_path, pack_root, dependencies, status, kind FROM assets WHERE dependencies IS NOT NULL AND dependencies != '[]'").fetchall():
        deps = json.loads(r["dependencies"])
        base_dir = r["rel_path"].rsplit("/", 1)[0] if "/" in r["rel_path"] else ""
        missing_required, missing_optional = [], []
        for d in deps:
            ref = d["ref"]
            is_abs = bool(re.match(r"^[A-Za-z]:/|^/", ref))
            cand = None
            if not is_abs:
                parts = []
                for seg in (base_dir + "/" + ref if base_dir else ref).split("/"):
                    if seg in ("", "."):
                        continue
                    if seg == "..":
                        if parts:
                            parts.pop()
                        continue
                    parts.append(seg)
                cand = "/".join(parts)
            if cand and cand in exact:
                d["path"], d["resolution"] = cand, "exato"
            elif cand and cand.lower() in lower:
                d["path"], d["resolution"] = lower[cand.lower()], "caixa-diferente"
            else:
                hits = by_base.get((r["pack_root"], ref.rsplit("/", 1)[-1].lower()), [])
                if len(hits) == 1:
                    d["path"], d["resolution"] = hits[0], "nome-unico-no-pacote"
                elif len(hits) > 1:
                    # closest candidate by shared path prefix; identical copies are not a real ambiguity
                    hits.sort(key=lambda h: (-common(h, base_dir), len(h), h))
                    variants = len({sha_of[h] for h in hits})
                    d["path"] = hits[0]
                    d["resolution"] = ("nome-no-pacote:copias-identicas" if variants == 1
                                       else f"ambiguo:{variants}-variantes-escolhido-mais-proximo")
                else:
                    d["path"], d["resolution"] = None, "ausente"
                    (missing_required if d["role"] in ("buffer", "material-library") else missing_optional).append(ref)
        status, reason = r["status"], None
        if r["status"] == "ok" and missing_required:
            status, reason = "dependencia-ausente", "obrigatória ausente: " + ", ".join(missing_required[:5])
        elif r["status"] == "ok" and missing_optional:
            status, reason = "ok-com-avisos", "textura referenciada não encontrada: " + ", ".join(missing_optional[:5])
        if reason:
            con.execute("UPDATE assets SET dependencies=?, status=?, status_reason=? WHERE id=?",
                        (json.dumps(deps, ensure_ascii=False), status, reason, r["id"]))
        else:
            con.execute("UPDATE assets SET dependencies=? WHERE id=?", (json.dumps(deps, ensure_ascii=False), r["id"]))


def _dependency_closure(con, rel, seen=None):
    seen = seen if seen is not None else set()
    row = con.execute("SELECT dependencies FROM assets WHERE rel_path=?", (rel,)).fetchone()
    if not row or not row["dependencies"]:
        return seen
    for d in json.loads(row["dependencies"]):
        if d.get("path") and d["path"] not in seen:
            seen.add(d["path"])
            _dependency_closure(con, d["path"], seen)
    return seen


def _finalize(con):
    """Duplicates, redistributability of dependency chains, operational flag."""
    con.execute("UPDATE assets SET dup_of=NULL")
    for r in con.execute("SELECT sha256, MIN(rel_path) first FROM assets GROUP BY sha256 HAVING COUNT(*)>1").fetchall():
        con.execute("UPDATE assets SET dup_of=? WHERE sha256=? AND rel_path!=?", (r["first"], r["sha256"], r["first"]))
    lic = {r["rel_path"]: bool(r["redistributable"]) for r in con.execute("SELECT rel_path, redistributable FROM assets")}
    for r in con.execute("SELECT id, rel_path, status, kind, redistributable FROM assets").fetchall():
        oper = r["kind"] in ("model", "animation", "texture", "material-library", "buffer", "document") and r["status"] in ("ok", "ok-com-avisos")
        redis = bool(r["redistributable"])
        if redis and r["kind"] in ("model", "animation", "material-library"):
            chain = _dependency_closure(con, r["rel_path"])
            if any(not lic.get(c, False) for c in chain):
                redis = False
                con.execute("UPDATE assets SET status_reason=COALESCE(status_reason||'; ','')||? WHERE id=?",
                            ("dependência sem licença de redistribuição", r["id"]))
        con.execute("UPDATE assets SET operational=?, redistributable=? WHERE id=?", (int(oper), int(redis), r["id"]))
    con.execute("DELETE FROM assets_fts")
    con.execute("INSERT INTO assets_fts(id, name, description, keywords, category, pack) "
                "SELECT id, name, description, keywords, COALESCE(category,'')||' '||COALESCE(subcategory,''), COALESCE(pack,'')||' '||COALESCE(source,'') FROM assets")


def walk_library(paths: Paths):
    lib = paths.library
    for dp, dns, fns in os.walk(xp(lib)):
        dns.sort()
        for fn in sorted(fns):
            full = Path(dp, fn)
            s = str(full)
            if s.startswith("\\\\?\\"):
                s = s[4:]
            yield Path(s)


def index(paths: Paths, incremental: bool = False, log=print) -> dict:
    rules = Rules(paths)
    con = connect(paths)
    known = {}
    if incremental:
        known = {r["rel_path"]: (r["size"], r["mtime_ns"]) for r in con.execute("SELECT rel_path, size, mtime_ns FROM assets")}
    else:
        con.execute("DELETE FROM assets")
    seen, added, changed, unchanged = set(), 0, 0, 0
    t0 = time.time()
    for n, p in enumerate(walk_library(paths), 1):
        if p.is_symlink():
            log(f"[aviso] link simbólico ignorado: {p}")
            continue
        rel = p.relative_to(paths.library).as_posix()
        seen.add(rel)
        st = os.stat(xp(p))
        if incremental and rel in known and known[rel] == (st.st_size, st.st_mtime_ns):
            unchanged += 1
            continue
        rec = build_record(paths, rules, p, st, sha256_file(p))
        _store(con, rec)
        if rel in known:
            changed += 1
        else:
            added += 1
        if n % 2000 == 0:
            log(f"  ... {n} arquivos ({time.time() - t0:.0f}s)")
    removed = 0
    if incremental:
        for rel in set(known) - seen:
            con.execute("DELETE FROM assets WHERE rel_path=?", (rel,))
            removed += 1
        if added or changed or removed:
            # rules may affect neighbours (dependencies, duplicates): re-run global passes
            pass
    _resolve_dependencies(con, paths)
    _finalize(con)
    con.execute("INSERT OR REPLACE INTO meta VALUES('schema_version', ?)", (str(SCHEMA_VERSION),))
    con.execute("INSERT OR REPLACE INTO meta VALUES('indexed_at', ?)", (time.strftime("%Y-%m-%dT%H:%M:%S"),))
    con.commit()
    total = con.execute("SELECT COUNT(*) FROM assets").fetchone()[0]
    export_json(paths, con)
    con.close()
    return {"total": total, "added": added, "changed": changed, "unchanged": unchanged, "removed": removed,
            "seconds": round(time.time() - t0, 1)}


def export_json(paths: Paths, con=None):
    own = con is None
    con = con or connect(paths)
    rows = [row_to_dict(r) for r in con.execute("SELECT * FROM assets ORDER BY rel_path")]
    tmp = paths.json.with_suffix(".json.tmp")
    tmp.write_text(json.dumps({"schema": f"vgb-asset-index/{SCHEMA_VERSION}",
                               "generated": time.strftime("%Y-%m-%dT%H:%M:%S"),
                               "library_root": "assets/biblioteca-3d", "count": len(rows), "assets": rows},
                              ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    os.replace(tmp, paths.json)
    if own:
        con.close()


def reapply_licenses(paths: Paths) -> dict:
    """Re-read license evidence and engine compatibility/test rules without re-hashing files."""
    rules = Rules(paths)
    con = connect(paths)
    n = 0
    for r in con.execute("SELECT id, rel_path, kind, format FROM assets").fetchall():
        if r["kind"] in ("model", "animation"):
            con.execute("UPDATE assets SET engines=? WHERE id=?",
                        (json.dumps(engines_for("." + r["format"], rules, r["rel_path"]), ensure_ascii=False), r["id"]))
        lic = rules.license_for(r["rel_path"])
        con.execute("UPDATE assets SET license=?, license_class=?, redistributable=?, attribution=?, license_evidence=? WHERE id=?",
                    (lic["license"] if lic else "desconhecida", lic["class"] if lic else "desconhecida",
                     int(bool(lic and lic["redistributable"])), lic.get("attribution") if lic else None,
                     json.dumps({"evidence": lic["evidence"], "scope": lic["scope"], "note": lic.get("note")}, ensure_ascii=False) if lic else None,
                     r["id"]))
        n += 1
    _finalize(con)
    con.commit()
    export_json(paths, con)
    con.close()
    return {"updated": n}

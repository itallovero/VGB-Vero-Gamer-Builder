#!/usr/bin/env python3
"""VGB Asset Engine — native 3D library for game projects (stdlib only).

Commands: index, update, search, info, select, import, convert, validate, add,
thumbnails, stats, licenses, export-json, refresh-rules, tools.
Paths resolve from this script's skill directory (override: --root or VGB_SKILL_ROOT).
Run `python asset-engine.py <command> -h` for options. Output is JSON unless --text.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vgb_catalog as C  # noqa: E402
import vgb_formats as F  # noqa: E402

LICENSE_CLASSES = ["CC0", "CC-BY", "CC-BY-SA", "MIT", "restrita", "desconhecida", "metadados"]
ENGINE_ALIASES = {"ue": "unreal", "ue5": "unreal", "unreal-engine": "unreal", "three": "threejs", "three.js": "threejs",
                  "babylon": "babylonjs", "babylon.js": "babylonjs", "roblox-studio": "roblox", "godot4": "godot"}


def out(obj, text=False):
    if text and isinstance(obj, dict) and "results" in obj:
        for r in obj["results"]:
            print(f"{r['id']}  [{r.get('category')}] {r.get('name')}  ({r.get('format')}, "
                  f"{r.get('triangles')} tris, rig={r.get('rigged')}, anims={r.get('anim_count')}, lic={r.get('license')})\n    {r.get('rel_path')}")
        return
    sys.stdout.write(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


def need_catalog(paths):
    if not paths.db.exists():
        raise SystemExit(f"Catálogo ausente em {paths.db}. Rode: python asset-engine.py index")


def eng(name):
    if not name:
        return None
    n = name.lower()
    return ENGINE_ALIASES.get(n, n)


# ------------------------------------------------------------------ search
def singular_forms(t: str) -> set:
    """Very small PT/EN plural folding: animacoes->animacao, arvores->arvore, cars->car."""
    out = set()
    if t.endswith("oes") and len(t) > 4:
        out.add(t[:-3] + "ao")
    if t.endswith("aes") and len(t) > 4:
        out.add(t[:-3] + "ao")
    if t.endswith("es") and len(t) > 4:
        out.add(t[:-2])
    if t.endswith("s") and len(t) > 3:
        out.add(t[:-1])
    return out


ANIM_WORDS = {"animacao", "animacoes", "animado", "animada", "animados", "animadas", "animated", "animation", "animations", "anim", "anims"}
RIG_WORDS = {"rig", "rigs", "rigged", "riggado", "riggada", "ossos", "bones", "skinned"}


def split_attributes(q: str):
    """'cavaleiro com animações' -> ('cavaleiro', animated=True, rigged=False). Attribute words are not search text."""
    toks = C.tokens(q or "")
    animated = any(t in ANIM_WORDS for t in toks)
    rigged = any(t in RIG_WORDS for t in toks)
    text = " ".join(t for t in toks if t not in ANIM_WORDS and t not in RIG_WORDS)
    if not text.strip(" ") or all(t in C.STOPWORDS for t in text.split()):
        return q, False, False  # the query is only about animation/rig (e.g. "animações"): keep it as text
    return text, animated, rigged


def expand_query(q: str, rules: C.Rules, mode: str = "AND") -> str:
    terms = [t for t in C.tokens(q) if t and t not in C.STOPWORDS]
    if not terms:
        return ""
    groups = []
    for t in terms:
        alts = {t} | set(rules.synonyms.get(t, []))
        for base in singular_forms(t):
            alts |= {base} | set(rules.synonyms.get(base, []))
        alts = {re.sub(r"[^a-z0-9]", "", a.lower()) for a in alts if a}
        groups.append("(" + " OR ".join(f'"{a}"*' for a in sorted(alts) if a) + ")")
    return f" {mode} ".join(groups)


def query_assets(paths, args, limit=None, relax=False):
    con = C.connect(paths)
    rules = C.Rules(paths)
    where, params = [], []
    kinds = args.kind.split(",") if getattr(args, "kind", None) else ["model", "animation"]
    if "all" not in kinds:
        where.append(f"a.kind IN ({','.join('?' * len(kinds))})"); params += kinds
    if not getattr(args, "include_non_operational", False):
        where.append("a.operational=1")
    if getattr(args, "category", None):
        where.append("(a.category=? OR a.category||'/'||COALESCE(a.subcategory,'')=? OR a.subcategory=?)"); params += [args.category] * 3
    if getattr(args, "format", None):
        fm = [f.lower().lstrip(".") for f in args.format.split(",")]
        where.append(f"a.format IN ({','.join('?' * len(fm))})"); params += fm
    if getattr(args, "license", None):
        lc = args.license.split(",")
        where.append(f"(a.license_class IN ({','.join('?' * len(lc))}) OR a.license IN ({','.join('?' * len(lc))}))"); params += lc + lc
    if getattr(args, "redistributable", False):
        where.append("a.redistributable=1")
    if getattr(args, "rigged", False):
        where.append("a.rigged=1")
    if getattr(args, "animated", False):
        where.append("a.anim_count>0")
    if getattr(args, "max_tris", None) is not None:
        where.append("a.triangles IS NOT NULL AND a.triangles<=?"); params.append(args.max_tris)
    if getattr(args, "min_tris", None) is not None:
        where.append("a.triangles>=?"); params.append(args.min_tris)
    if getattr(args, "source", None):
        where.append("a.source=?"); params.append(args.source)
    if getattr(args, "pack", None):
        where.append("a.pack=?"); params.append(args.pack)
    if getattr(args, "style", None):
        where.append("a.style LIKE ?"); params.append(f"%{args.style}%")
    if not getattr(args, "include_duplicates", False):
        where.append("a.dup_of IS NULL")
    e = eng(getattr(args, "engine", None))
    if e:
        where.append("json_extract(a.engines, ?) IS NOT NULL"); params.append(f"$.{e}")
        if not getattr(args, "allow_conversion", False):
            where.append("json_extract(a.engines, ?) != 'requer-conversao'"); params.append(f"$.{e}.route")
    q, want_anim, want_rig = split_attributes(getattr(args, "query", None) or "")
    fts = expand_query(q, rules, "OR" if relax else "AND")
    want = limit or args.limit
    if fts:
        sql = ("SELECT a.*, bm25(assets_fts, 0, 8.0, 2.0, 3.0, 2.0, 1.0) AS score FROM assets_fts JOIN assets a ON a.id=assets_fts.id "
               "WHERE assets_fts MATCH ? " + ("AND " + " AND ".join(where) if where else "") + " ORDER BY score LIMIT ?")
        p2 = [fts] + params + [2000 if (want_anim or want_rig) else max(want * 8, 80)]  # wider pool so attributes can re-rank
    else:
        sql = "SELECT a.*, 0 AS score FROM assets a " + ("WHERE " + " AND ".join(where) if where else "") + " ORDER BY a.rel_path LIMIT ?"
        p2 = params + [limit or args.limit]
    rows = [C.row_to_dict(r) for r in con.execute(sql, p2)]
    con.close()
    if fts:
        qterms = [t for t in C.tokens(q) if t not in C.STOPWORDS]
        alts = set()
        for t in qterms:
            alts |= {t} | {C.fold(a).lower() for a in rules.synonyms.get(t, [])}
        for r in rows:
            name_toks = C.tokens(r.get("name") or "")
            s = -float(r.get("score") or 0)
            if name_toks and all(t in alts for t in name_toks):
                s += 6  # name is exactly what was asked (e.g. "Knight" for "cavaleiro")
            s -= 0.6 * max(len(name_toks) - len(qterms), 0)  # parts like "knight head C" rank lower
            if r.get("rigged"):
                s += 4.0 if want_rig or want_anim else 1.0
            if r.get("anim_count"):
                s += 8.0 if want_anim else 0.5
            elif want_anim and r.get("kind") == "model" and not r.get("rigged"):
                s -= 4.0  # static mesh cannot play animations
            if e:
                s -= 0.3 * format_rank(r["format"], e, rules)
            r["rank"] = round(s, 3)
        rows.sort(key=lambda r: -r["rank"])
        if not rows and not relax:
            return query_assets(paths, args, limit=limit, relax=True)
    return rows[:want]


def brief(r, full=False):
    keys = ["id", "name", "category", "subcategory", "format", "kind", "triangles", "rigged", "joints", "anim_count",
            "license", "license_class", "redistributable", "style", "pack", "source", "rel_path", "status"]
    d = {k: r.get(k) for k in keys}
    if full:
        return r
    if r.get("bbox"):
        d["bbox_size"] = r["bbox"].get("size")
    sig = (r.get("rig") or {}).get("skeleton_signature")
    if sig:
        d["skeleton_signature"] = sig
    return d


def compatible_animations(paths, sig, engine, rules, exclude_id=None, limit=6):
    """Animation files whose skeleton has exactly the same joint names (same skeleton_signature)."""
    if not sig:
        return []
    con = C.connect(paths)
    rows = [C.row_to_dict(r) for r in con.execute(
        "SELECT * FROM assets WHERE json_extract(rig, '$.skeleton_signature')=? AND anim_count>0 AND dup_of IS NULL AND operational=1 AND id!=?",
        (sig, exclude_id or ""))]
    con.close()
    rows.sort(key=lambda r: (format_rank(r["format"], engine, rules), -(r["anim_count"] or 0), r["rel_path"]))
    seen, out = set(), []
    for r in rows:  # one entry per animation set (variant group = same file in other formats)
        if r["variant_group"] in seen:
            continue
        seen.add(r["variant_group"])
        out.append({"id": r["id"], "name": r["name"], "format": r["format"], "clips": r["anim_count"],
                    "license": r["license"], "rel_path": r["rel_path"]})
    return out[:limit]


def cmd_search(paths, args):
    need_catalog(paths)
    rows = query_assets(paths, args)
    out({"query": args.query, "count": len(rows), "results": [brief(r) for r in rows]}, args.text)


def cmd_info(paths, args):
    need_catalog(paths)
    con = C.connect(paths)
    res = []
    for ident in args.ids:
        r = con.execute("SELECT * FROM assets WHERE id=? OR rel_path=?", (ident, ident)).fetchone()
        res.append(C.row_to_dict(r) if r else {"id": ident, "error": "não encontrado"})
    out(res)


# ------------------------------------------------------------------ select
def format_rank(fmt, engine, rules):
    if not engine:
        order = [".glb", ".gltf", ".fbx", ".obj", ".dae", ".stl"]
    else:
        order = rules.compat["engines"].get(engine, {}).get("prefer", [])
    ext = "." + fmt
    return order.index(ext) if ext in order else len(order) + 1


def select_for_role(paths, rules, role, engine, defaults, chosen_style=None):
    ns = argparse.Namespace(**{**defaults, **role})
    ns.rigged = ns.animated = False  # rig/animation are scored preferences in select (animations may live in separate files)
    ns.query = role.get("query") or role.get("need") or role.get("role")
    ns.engine = engine
    ns.limit = 60
    cands = query_assets(paths, ns, limit=60)
    if not cands and ns.query:
        cands = query_assets(paths, ns, limit=60, relax=True)
    if not cands and ns.query:
        # relax: drop text constraint words one by one is too fuzzy; fall back to category only
        if role.get("category"):
            ns2 = argparse.Namespace(**{**vars(ns), "query": ""})
            cands = query_assets(paths, ns2, limit=60)
    # split_attributes keeps animation words only when they ARE the request ("animações de caminhada")
    text, _, _ = split_attributes(ns.query or "")
    wants_object = role.get("category") != "animacoes" and not any(t in ANIM_WORDS for t in C.tokens(text))
    scored = []
    seen_groups = set()
    for i, c in enumerate(cands):
        if c["variant_group"] in seen_groups:
            continue
        reasons = []
        s = 100.0 - i * 1.5  # text relevance order
        fr = format_rank(c["format"], engine, rules)
        s -= fr * 4
        reasons.append(f"formato .{c['format']} posição {fr + 1} para {engine or 'genérico'}")
        if engine and c["engines"].get(engine, {}).get("route", "").startswith("via-pacote"):
            s -= 6; reasons.append("requer pacote: " + c["engines"][engine]["route"])
        if role.get("rigged") and c["rigged"]:
            s += 10; reasons.append(f"rig {c['joints']} ossos")
        if role.get("animated") and c["anim_count"]:
            s += 10; reasons.append(f"{c['anim_count']} animações")
        compat = []
        if c["rigged"] and not c["anim_count"]:
            compat = compatible_animations(paths, (c.get("rig") or {}).get("skeleton_signature"), engine, rules, c["id"])
            if compat:
                clips = sum(a["clips"] or 0 for a in compat)
                if role.get("animated"):
                    s += 9
                reasons.append(f"animações compatíveis na biblioteca: {len(compat)} arquivos / {clips} clipes com os mesmos nomes de ossos "
                               f"(assinatura {(c.get('rig') or {}).get('skeleton_signature')}; proporções podem diferir — testar retarget)")
        c["_compat"] = compat
        if wants_object and (c["kind"] == "animation" or c["category"] == "animacoes"):
            s -= 15; reasons.append("arquivo de animação (não é o modelo pedido)")
        if c["status"] == "ok-com-avisos":
            s -= 8; reasons.append("aviso: " + (c["status_reason"] or ""))
        if any(str(d.get("resolution", "")).startswith("ambiguo") for d in (c.get("dependencies") or [])):
            s -= 5; reasons.append("textura com variantes ambíguas")
        budget = role.get("max_tris")
        if budget and c["triangles"]:
            s += 5 * (1 - c["triangles"] / budget); reasons.append(f"{c['triangles']}/{budget} triângulos")
        if chosen_style and c.get("style") == chosen_style:
            s += 6; reasons.append(f"mesmo estilo ({chosen_style})")
        if c["redistributable"]:
            s += 2
        if c["license_class"] == "CC-BY":
            reasons.append("exige atribuição: " + (c.get("attribution") or ""))
        seen_groups.add(c["variant_group"])
        scored.append((s, c, reasons))
    scored.sort(key=lambda x: -x[0])
    return scored


def cmd_select(paths, args):
    need_catalog(paths)
    rules = C.Rules(paths)
    engine = eng(args.engine)
    if args.plan:
        plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
        roles = plan["roles"] if isinstance(plan, dict) else plan
    else:
        _, need_anim, need_rig = split_attributes(args.need or "")
        roles = [{"role": args.need, "query": args.need, "category": args.category, "rigged": args.rigged or need_rig,
                  "animated": args.animated or need_anim, "max_tris": args.max_tris, "format": args.format}]
    defaults = {"kind": None, "category": None, "format": None, "license": args.license, "redistributable": args.redistributable,
                "rigged": False, "animated": False, "max_tris": None, "min_tris": None, "source": None, "pack": None,
                "style": args.style, "include_duplicates": False, "include_non_operational": False,
                "allow_conversion": args.allow_conversion}
    result, style = [], args.style
    for role in roles:
        scored = select_for_role(paths, rules, role, engine, defaults, style)
        picks = [{"score": round(s, 1), "reasons": rs, **brief(c), **({"compatible_animations": c["_compat"]} if c.get("_compat") else {})}
                 for s, c, rs in scored[: args.top]]
        if picks and not style and args.consistent_style:
            style = scored[0][1].get("style")
        result.append({"role": role.get("role") or role.get("query"), "picks": picks,
                       "status": "ok" if picks else "sem-candidato (gerar/procurar asset; ver references/asset-pipeline.md)"})
    sel = {"engine": engine, "license_filter": args.license, "style": style, "roles": result}
    if args.save:
        Path(args.save).write_text(json.dumps(sel, ensure_ascii=False, indent=2), encoding="utf-8")
    out(sel)


# ------------------------------------------------------------------ import
def safe_join(base: Path, rel: str) -> Path:
    parts = [p for p in PurePosixPath(rel.replace("\\", "/")).parts if p not in ("", ".")]
    if any(p == ".." for p in parts) or (parts and (parts[0].endswith(":") or parts[0] == "/")):
        raise ValueError(f"caminho inseguro: {rel}")
    target = base.joinpath(*parts)
    return target


def cmd_import(paths, args):
    need_catalog(paths)
    project = Path(args.project).resolve()
    if not project.is_dir():
        raise SystemExit(f"projeto inexistente: {project}")
    try:
        dest_root = safe_join(project, args.dest)
    except ValueError as exc:
        raise SystemExit(str(exc))
    con = C.connect(paths)
    plan, receipt_assets = [], []
    for ident in args.ids:
        r = con.execute("SELECT * FROM assets WHERE id=? OR rel_path=?", (ident, ident)).fetchone()
        if not r:
            raise SystemExit(f"asset não encontrado: {ident}")
        a = C.row_to_dict(r)
        if not a["operational"] and not args.force:
            raise SystemExit(f"{ident} não é operacional ({a['status']}: {a['status_reason']}); use --force para importar mesmo assim")
        if args.require_redistributable and not a["redistributable"]:
            raise SystemExit(f"{ident} não tem licença de redistribuição comprovada ({a['license']})")
        pack_root = a["pack_root"] or ""

        def dest_for(rel):
            if pack_root and rel.startswith(pack_root):
                return safe_join(dest_root, f"{a['source'] or 'vgb'}/{a['pack'] or 'pack'}/{rel[len(pack_root):]}")
            return safe_join(dest_root, rel)

        files = [(a["rel_path"], dest_for(a["rel_path"]), "asset")]
        closure = C._dependency_closure(con, a["rel_path"])
        for dep in sorted(closure):
            files.append((dep, dest_for(dep), "dependencia"))
        # every file in the chain (model, MTL, ...) may reference deps by a non-exact path:
        # place an extra copy where the referencing file expects it (bytes are never edited)
        for referrer in [a["rel_path"]] + sorted(closure):
            row = con.execute("SELECT dependencies FROM assets WHERE rel_path=?", (referrer,)).fetchone()
            for d in json.loads(row["dependencies"]) if row and row["dependencies"] else []:
                if not d.get("path") or d.get("resolution") == "exato":
                    continue
                ref_dir = dest_for(referrer).parent
                if re.match(r"^[A-Za-z]:/|^/", d["ref"]):
                    files.append((d["path"], ref_dir / d["ref"].rsplit("/", 1)[-1], "dependencia-ao-lado-do-referenciador"))
                    continue
                expected = ref_dir / d["ref"]
                try:
                    expected.resolve().relative_to(dest_root.resolve())
                except ValueError:
                    continue
                if expected.resolve() != dest_for(d["path"]).resolve():
                    files.append((d["path"], expected, "dependencia-no-caminho-referenciado"))
        # pack license / notice files travel with the asset
        ev = (a.get("license_evidence") or {}).get("evidence") or {}
        # (só se o arquivo existir: a edição pública/instalações parciais podem não trazer o aviso original)
        if ev.get("path") and os.path.isfile(C.xp(paths.library / ev["path"])):
            files.append((ev["path"], dest_for(ev["path"]), "licenca"))
        receipt_assets.append({"id": a["id"], "name": a["name"], "library_path": a["rel_path"], "format": a["format"],
                               "license": a["license"], "license_class": a["license_class"], "redistributable": a["redistributable"],
                               "attribution": a["attribution"], "source": a["source_url"] or a["source"], "pack": a["pack"],
                               "license_evidence": a["license_evidence"], "engine_routes": a["engines"],
                               "files": []})
        for src_rel, dst, role in files:
            plan.append((receipt_assets[-1], src_rel, dst, role))
    copied = skipped = conflicts = 0
    actions = []
    sha_cache = {}
    for rec, src_rel, dst, role in plan:
        src = paths.library / src_rel
        if src_rel not in sha_cache:
            row = con.execute("SELECT sha256 FROM assets WHERE rel_path=?", (src_rel,)).fetchone()
            sha_cache[src_rel] = row["sha256"] if row else C.sha256_file(src)
        want = sha_cache[src_rel]
        state = "copiar"
        if os.path.exists(C.xp(dst)):
            state = "identico-pulado" if C.sha256_file(dst) == want else "conflito"
        if state == "conflito" and not args.overwrite:
            conflicts += 1
        elif state == "identico-pulado":
            skipped += 1
        elif not args.dry_run:
            os.makedirs(C.xp(dst.parent), exist_ok=True)
            tmp = str(dst) + ".vgbtmp"
            shutil.copy2(C.xp(src), C.xp(tmp))
            if C.sha256_file(Path(tmp)) != want:
                os.remove(C.xp(tmp))
                raise SystemExit(f"falha de integridade ao copiar {src_rel}")
            os.replace(C.xp(tmp), C.xp(dst))
            copied += 1
        else:
            copied += 1
        relp = dst.relative_to(project).as_posix()
        rec["files"].append({"path": relp, "library_path": src_rel, "role": role, "sha256": want,
                             "action": state if not args.dry_run else "planejado:" + state})
        actions.append((relp, state))
    con.close()
    summary = {"project": str(project), "dest": dest_root.relative_to(project).as_posix(), "dry_run": args.dry_run,
               "copied": copied, "skipped_identical": skipped, "conflicts": conflicts, "assets": receipt_assets}
    if conflicts and not args.overwrite:
        summary["conflict_paths"] = [p for p, s in actions if s == "conflito"]
    if not args.dry_run:
        write_manifest(project, dest_root, receipt_assets, args.engine)
    out(summary)
    if conflicts and not args.overwrite:
        sys.exit(2)


def write_manifest(project, dest_root, assets, engine):
    dest_root.mkdir(parents=True, exist_ok=True)
    mf = dest_root / "vgb-manifest.json"
    data = C.load_json(mf, {"schema": "vgb-project-manifest/1", "assets": []})
    by_id = {a["id"]: a for a in data["assets"]}
    for a in assets:
        a = {**a, "imported_at": time.strftime("%Y-%m-%dT%H:%M:%S"), "engine": engine}
        by_id[a["id"]] = a
    data["assets"] = sorted(by_id.values(), key=lambda a: a["library_path"])
    data["generated_by"] = "VGB — Vero Gamer Builder asset-engine"
    mf.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = ["# Créditos e licenças dos assets (VGB)", "",
             "Gerado pela VGB a cada importação. Mantenha este arquivo junto do projeto e inclua as atribuições exigidas nos créditos do jogo.", "",
             "| Asset | Licença | Atribuição | Fonte | Arquivo |", "|---|---|---|---|---|"]
    for a in data["assets"]:
        lines.append(f"| {a['name']} | {a['license']} | {a.get('attribution') or 'não exigida'} | {a.get('source') or ''} | "
                     f"{a['files'][0]['path'] if a['files'] else ''} |")
    restricted = [a for a in data["assets"] if not a.get("redistributable")]
    if restricted:
        lines += ["", "## Atenção", "",
                  "Os assets abaixo podem ser usados dentro do jogo, mas **não** podem ser redistribuídos como arquivos/pacote de assets "
                  "(não publique os arquivos brutos em repositório público):", ""]
        lines += [f"- {a['name']} — {a['license']}" for a in restricted]
    (dest_root / "VGB-CREDITS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


# ------------------------------------------------------------- tools/convert
def find_tool(name):
    envmap = {"blender": "VGB_BLENDER", "assimp": "VGB_ASSIMP", "fbx2gltf": "VGB_FBX2GLTF"}
    env = os.environ.get(envmap.get(name, ""), "")
    if env and Path(env).is_file():
        return env
    exe = {"blender": ["blender"], "assimp": ["assimp"], "fbx2gltf": ["FBX2glTF", "fbx2gltf"]}[name]
    for e in exe:
        p = shutil.which(e)
        if p:
            return p
    if name == "blender":
        cands = []
        if os.name == "nt":
            for base in (os.environ.get("ProgramFiles", r"C:\Program Files"), os.environ.get("LOCALAPPDATA", "")):
                if base:
                    cands += sorted(Path(base).glob("Blender Foundation/Blender*/blender.exe"), reverse=True)
        else:
            cands += [Path("/Applications/Blender.app/Contents/MacOS/Blender"), Path("/usr/bin/blender"), Path("/snap/bin/blender")]
        for c in cands:
            if c.is_file():
                return str(c)
    return None


def cmd_tools(paths, args):
    out({t: find_tool(t) for t in ("blender", "assimp", "fbx2gltf")})


def resolve_input(paths, ident):
    con = C.connect(paths)
    r = con.execute("SELECT rel_path FROM assets WHERE id=? OR rel_path=?", (ident, ident)).fetchone()
    con.close()
    if r:
        return paths.library / r["rel_path"]
    p = Path(ident)
    if p.is_file():
        return p.resolve()
    raise SystemExit(f"entrada não encontrada: {ident}")


def cmd_convert(paths, args):
    src = resolve_input(paths, args.input)
    outp = Path(args.output).resolve()
    outp.parent.mkdir(parents=True, exist_ok=True)
    tool = args.tool
    order = [tool] if tool else ["blender", "assimp", "fbx2gltf"]
    tried = []
    for t in order:
        exe = find_tool(t)
        if not exe:
            tried.append(f"{t}: não instalado")
            continue
        if t == "fbx2gltf" and (src.suffix.lower() != ".fbx" or outp.suffix.lower() not in (".glb", ".gltf")):
            tried.append("fbx2gltf: só converte FBX para glTF/GLB")
            continue
        if t == "blender":
            script = Path(__file__).resolve().parent / "vgb_blender.py"
            cmd = [exe, "-b", "--factory-startup", "--disable-autoexec", "--python-exit-code", "3", "-P", str(script), "--",
                   "convert", str(src), str(outp)]
        elif t == "assimp":
            cmd = [exe, "export", str(src), str(outp)]
        else:
            cmd = [exe, "-b" if outp.suffix.lower() == ".glb" else "", "-i", str(src), "-o", str(outp.with_suffix(""))]
            cmd = [c for c in cmd if c]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=args.timeout)
        if proc.returncode == 0 and outp.exists() and outp.stat().st_size > 0:
            info = {}
            try:
                info = F.inspect(outp)
                info.pop("embedded_meta", None)
            except F.FormatError as exc:
                info = {"inspect_error": str(exc)}
            out({"status": "ok", "tool": t, "tool_path": exe, "input": str(src), "output": str(outp),
                 "output_sha256": C.sha256_file(outp), "inspect": {k: info.get(k) for k in ("triangles", "materials", "rig", "animations", "bbox")},
                 "note": "Verifique materiais, escala, rig e animações na engine alvo; conversão pode perder dados."})
            return
        tried.append(f"{t}: falhou (código {proc.returncode}) {proc.stderr[-400:] or proc.stdout[-400:]}")
    out({"status": "indisponivel", "input": str(src), "tried": tried,
         "hint": "Instale Blender (gratuito), assimp ou FBX2glTF, ou defina VGB_BLENDER/VGB_ASSIMP/VGB_FBX2GLTF."})
    sys.exit(3)


def cmd_thumbnails(paths, args):
    need_catalog(paths)
    exe = find_tool("blender")
    if not exe:
        out({"status": "indisponivel", "hint": "Miniaturas exigem Blender (defina VGB_BLENDER ou instale)."})
        sys.exit(3)
    con = C.connect(paths)
    if args.ids:
        rows = [con.execute("SELECT id, rel_path FROM assets WHERE id=? OR rel_path=?", (i, i)).fetchone() for i in args.ids]
        rows = [r for r in rows if r]
    else:
        ns = argparse.Namespace(query=args.query or "", kind="model", category=args.category, format="glb,gltf,obj,fbx", limit=args.limit,
                                engine=None, license=None, redistributable=False, rigged=False, animated=False, max_tris=None, min_tris=None,
                                source=None, pack=None, style=None, include_duplicates=False, include_non_operational=False)
        rows = query_assets(paths, ns, limit=args.limit)
    paths.thumbs.mkdir(parents=True, exist_ok=True)
    done, failed = [], []
    script = Path(__file__).resolve().parent / "vgb_blender.py"
    for r in rows:
        rel = r["rel_path"]
        dst = paths.thumbs / f"{r['id']}.png"
        if dst.exists() and not args.force:
            done.append({"id": r["id"], "thumbnail": dst.relative_to(paths.root).as_posix(), "action": "existente"})
            continue
        cmd = [exe, "-b", "--factory-startup", "--disable-autoexec", "--python-exit-code", "3", "-P", str(script), "--",
               "thumbnail", str(paths.library / rel), str(dst), str(args.size)]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=args.timeout)
        if proc.returncode == 0 and dst.exists():
            rp = dst.relative_to(paths.root).as_posix()
            con.execute("UPDATE assets SET thumbnail=? WHERE id=?", (rp, r["id"]))
            done.append({"id": r["id"], "thumbnail": rp, "action": "gerada"})
        else:
            failed.append({"id": r["id"], "error": (proc.stderr or proc.stdout)[-300:]})
    con.commit()
    con.close()
    out({"status": "ok" if not failed else "parcial", "blender": exe, "done": done, "failed": failed})


# ---------------------------------------------------------------- validate
def cmd_validate(paths, args):
    need_catalog(paths)
    con = C.connect(paths)
    rows = [C.row_to_dict(r) for r in con.execute("SELECT * FROM assets")]
    on_disk = {p.relative_to(paths.library).as_posix() for p in C.walk_library(paths)}
    problems = {"missing_files": [], "size_mismatch": [], "hash_mismatch": [], "not_indexed": sorted(on_disk - {r["rel_path"] for r in rows})[:500],
                "corrupted": [], "missing_required_dependencies": [], "warnings": [], "incompatible_or_non_operational": [],
                "unknown_license": [], "restricted_license": []}
    checked = 0
    for r in rows:
        p = paths.library / r["rel_path"]
        if r["rel_path"] not in on_disk:
            problems["missing_files"].append(r["rel_path"]); continue
        st = os.stat(C.xp(p))
        if st.st_size != r["size"]:
            problems["size_mismatch"].append(r["rel_path"])
        elif args.full:
            checked += 1
            if C.sha256_file(p) != r["sha256"]:
                problems["hash_mismatch"].append(r["rel_path"])
        if r["status"] == "corrompido":
            problems["corrupted"].append({"path": r["rel_path"], "reason": r["status_reason"]})
        elif r["status"] == "dependencia-ausente":
            problems["missing_required_dependencies"].append({"path": r["rel_path"], "reason": r["status_reason"]})
        elif r["status"] == "ok-com-avisos":
            problems["warnings"].append({"path": r["rel_path"], "reason": r["status_reason"]})
        if not r["operational"]:
            problems["incompatible_or_non_operational"].append({"path": r["rel_path"], "status": r["status"], "reason": r["status_reason"]})
        if r["license_class"] == "desconhecida":
            problems["unknown_license"].append(r["rel_path"])
        elif r["license_class"] == "restrita":
            problems["restricted_license"].append(r["rel_path"])
    con.close()
    errors = sum(len(problems[k]) for k in ("missing_files", "size_mismatch", "hash_mismatch", "not_indexed", "corrupted", "missing_required_dependencies"))
    summary = {k: len(v) for k, v in problems.items()}
    report = {"status": "PASS" if errors == 0 else "FAIL", "assets": len(rows), "hash_checked": checked, "full": args.full,
              "summary": summary}
    if args.report:
        Path(args.report).write_text(json.dumps({**report, "details": problems}, ensure_ascii=False, indent=1), encoding="utf-8")
        report["report"] = str(Path(args.report).resolve())
    else:
        report["details_sample"] = {k: v[:10] for k, v in problems.items() if v}
    out(report)
    sys.exit(0 if errors == 0 else 1)


# --------------------------------------------------------------------- add
LICENSE_PATTERNS = [
    (re.compile(r"quaternius asset license", re.I), "LicenseRef-Quaternius-QAL-1.0", "restrita", False),
    (re.compile(r"publicdomain/zero/1\.0|\bcc0\b|creative commons zero", re.I), "CC0-1.0", "CC0", True),
    (re.compile(r"creativecommons\.org/licenses/by-sa/|\bcc[- ]by[- ]sa\b", re.I), "CC-BY-SA-4.0", "CC-BY-SA", True),
    (re.compile(r"creativecommons\.org/licenses/by/|\bcc[- ]by\b", re.I), "CC-BY-4.0", "CC-BY", True),
    (re.compile(r"\bMIT License\b|Permission is hereby granted, free of charge", re.I), "MIT", "MIT", True),
]


def detect_license_text(text):
    for pat, lic, cls, redis in LICENSE_PATTERNS:
        if pat.search(text):
            return lic, cls, redis
    return None


def cmd_add(paths, args):
    src = Path(args.source).resolve()
    slug = lambda s: re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    category = args.category.strip("/")
    dest = paths.library / category / slug(args.source_name) / slug(args.pack)
    if os.path.exists(C.xp(dest)) and any(Path(C.xp(dest)).iterdir()):
        raise SystemExit(f"destino já existe na biblioteca, não sobrescrevo: {dest}")
    log = {"added": [], "skipped": []}
    tmpdir = None
    if src.is_file() and src.suffix.lower() == ".zip":
        tmpdir = Path(tempfile.mkdtemp(prefix="vgb-add-"))
        with zipfile.ZipFile(src) as zf:
            for info in zf.infolist():
                name = info.filename.replace("\\", "/")
                parts = [p for p in PurePosixPath(name).parts if p not in ("", ".")]
                mode = (info.external_attr >> 16) & 0o170000
                if not parts or ".." in parts or name.startswith("/") or (parts[0].endswith(":")) or mode == 0o120000:
                    log["skipped"].append({"path": name, "reason": "caminho inseguro ou link no ZIP"}); continue
                if info.is_dir():
                    continue
                t = tmpdir.joinpath(*parts)
                t.parent.mkdir(parents=True, exist_ok=True)
                with zf.open(info) as s, open(t, "xb") as d:
                    shutil.copyfileobj(s, d)
        src = tmpdir
    if not src.is_dir():
        raise SystemExit(f"origem deve ser pasta ou .zip: {args.source}")
    for dp, dns, fns in os.walk(src):
        for fn in fns:
            p = Path(dp, fn)
            rel = p.relative_to(src).as_posix()
            if p.is_symlink():
                log["skipped"].append({"path": rel, "reason": "link simbólico"}); continue
            kind = F.kind_for(p.suffix)
            if kind == "active-content":
                log["skipped"].append({"path": rel, "reason": "conteúdo executável/script não é importado (nunca executado)"}); continue
            if kind == "link" and not args.keep_links:
                log["skipped"].append({"path": rel, "reason": "atalho/página externa"}); continue
            t = dest / rel
            if not args.dry_run:
                os.makedirs(C.xp(t.parent), exist_ok=True)
                shutil.copy2(C.xp(p), C.xp(t))
            log["added"].append(rel)
    # license evidence
    rules_path = paths.licenses_local  # user additions never alter the curated evidence file
    data = C.load_json(rules_path, {"schema": "vgb-license-evidence/1", "rules": []})
    scope = dest.relative_to(paths.library).as_posix() + "/"
    found = None
    for rel in log["added"]:
        if re.search(r"(licen[cs]e|readme|copying)", rel.rsplit("/", 1)[-1], re.I) and rel.lower().endswith((".txt", ".md", "")):
            try:
                text = (src / rel).read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            d = detect_license_text(text)
            if d:
                found = (d, rel)
                break
    now = time.strftime("%Y-%m-%d")
    if found:
        (lic, cls, redis), rel = found
        rule = {"scope": scope, "license": lic, "class": cls, "redistributable": redis, "attribution": args.attribution,
                "evidence": {"type": "arquivo-de-licenca-no-pacote", "path": scope + rel}, "note": "Detectado automaticamente pelo 'add'; revise o texto.",
                "reviewed": now}
    elif args.license:
        cls = next((c for c in LICENSE_CLASSES if args.license.upper().startswith(c.upper())), "desconhecida")
        rule = {"scope": scope, "license": args.license, "class": cls,
                "redistributable": bool(args.evidence) and cls in ("CC0", "CC-BY", "CC-BY-SA", "MIT"),
                "attribution": args.attribution, "evidence": {"type": "declarada-pelo-usuario", "detail": args.evidence},
                "note": "Licença informada no comando add" + ("" if args.evidence else " sem evidência: não redistribuível."), "reviewed": now}
    else:
        rule = None
    if rule and not args.dry_run:
        data["rules"].append(rule)
        rules_path.parent.mkdir(parents=True, exist_ok=True)
        rules_path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    res = {"dest": str(dest), "added": len(log["added"]), "skipped": log["skipped"], "license_rule": rule, "dry_run": args.dry_run}
    if tmpdir:
        shutil.rmtree(tmpdir, ignore_errors=True)
    if not args.dry_run:
        res["index"] = C.index(paths, incremental=True, log=lambda *_: None)
    out(res)


# ------------------------------------------------------------ stats/licenses
def cmd_stats(paths, args):
    need_catalog(paths)
    con = C.connect(paths)
    q = lambda s, p=(): [dict(r) for r in con.execute(s, p)]
    res = {
        "files": con.execute("SELECT COUNT(*) FROM assets").fetchone()[0],
        "bytes": con.execute("SELECT SUM(size) FROM assets").fetchone()[0],
        "by_kind": q("SELECT kind, COUNT(*) n, SUM(size) bytes FROM assets GROUP BY kind ORDER BY n DESC"),
        "by_format": q("SELECT format, COUNT(*) n FROM assets GROUP BY format ORDER BY n DESC"),
        "models_by_category": q("SELECT category, subcategory, COUNT(*) n FROM assets WHERE kind IN ('model','animation') GROUP BY 1,2 ORDER BY n DESC"),
        "by_license": q("SELECT license, license_class, redistributable, COUNT(*) n, SUM(size) bytes FROM assets GROUP BY 1,2,3 ORDER BY n DESC"),
        "by_status": q("SELECT status, operational, COUNT(*) n FROM assets GROUP BY 1,2"),
        "rigged_models": con.execute("SELECT COUNT(*) FROM assets WHERE rigged=1").fetchone()[0],
        "files_with_animations": con.execute("SELECT COUNT(*) FROM assets WHERE anim_count>0").fetchone()[0],
        "animation_clips_total": con.execute("SELECT SUM(anim_count) FROM assets").fetchone()[0],
        "duplicate_copies": con.execute("SELECT COUNT(*) FROM assets WHERE dup_of IS NOT NULL").fetchone()[0],
        "duplicate_groups": con.execute("SELECT COUNT(*) FROM (SELECT sha256 FROM assets GROUP BY sha256 HAVING COUNT(*)>1)").fetchone()[0],
        "variant_groups": con.execute("SELECT COUNT(DISTINCT variant_group) FROM assets WHERE variant_group IS NOT NULL").fetchone()[0],
        "category_sources": q("SELECT category_source, COUNT(*) n FROM assets GROUP BY 1 ORDER BY n DESC LIMIT 20"),
        "tested_engine_records": len(C.Rules(paths).tests),
        "indexed_at": (con.execute("SELECT value FROM meta WHERE key='indexed_at'").fetchone() or [None])[0],
    }
    con.close()
    out(res)


def cmd_licenses(paths, args):
    need_catalog(paths)
    con = C.connect(paths)
    rows = [C.row_to_dict(r) for r in con.execute("SELECT id, name, rel_path, kind, size, license, license_class, redistributable, attribution, license_evidence, source, pack, source_url FROM assets")]
    con.close()
    groups = {}
    for r in rows:
        g = groups.setdefault((r["license"], r["license_class"], r["redistributable"]), {"files": 0, "bytes": 0, "packs": set(), "evidence_types": set()})
        g["files"] += 1
        g["bytes"] += r["size"] or 0
        g["packs"].add(f"{r['source']}/{r['pack']}")
        ev = (r.get("license_evidence") or {}).get("evidence") or {}
        g["evidence_types"].add(ev.get("type", "nenhuma"))
    summary = [{"license": k[0], "class": k[1], "redistributable": k[2], "files": v["files"], "bytes": v["bytes"],
                "packs": sorted(v["packs"]), "evidence_types": sorted(v["evidence_types"])} for k, v in sorted(groups.items(), key=lambda x: -x[1]["files"])]
    credits = sorted({r["attribution"] for r in rows if r.get("attribution")})
    res = {"summary": summary, "attributions_required": credits,
           "public_files": sum(1 for r in rows if r["redistributable"]),
           "excluded_from_public": sum(1 for r in rows if not r["redistributable"])}
    if args.markdown:
        lines = ["# Relatório de licenças — biblioteca VGB", "", f"Gerado em {time.strftime('%Y-%m-%d %H:%M')}.", "",
                 "Um asset gratuito não é necessariamente redistribuível. A edição pública inclui somente arquivos com autorização comprovada.", "",
                 "| Licença | Classe | Redistribuível | Arquivos | Tamanho (MiB) | Evidência | Pacotes |", "|---|---|---|---:|---:|---|---|"]
        for s in summary:
            lines.append(f"| {s['license']} | {s['class']} | {'sim' if s['redistributable'] else 'não'} | {s['files']} | {s['bytes'] / 2**20:.1f} | "
                         f"{', '.join(s['evidence_types'])} | {', '.join(s['packs'])} |")
        lines += ["", "## Atribuições exigidas (CC BY)", ""] + [f"- {c}" for c in credits]
        Path(args.markdown).write_text("\n".join(lines) + "\n", encoding="utf-8")
        res["markdown"] = str(Path(args.markdown).resolve())
    if args.list:
        res["files"] = [{k: r[k] for k in ("rel_path", "license", "redistributable", "attribution")} for r in rows
                        if (args.list == "public") == bool(r["redistributable"])]
    out(res)


# --------------------------------------------------------------------- main
def build_parser():
    ap = argparse.ArgumentParser(prog="asset-engine", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", help="raiz da skill (padrão: pasta deste script/..)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("index", help="reindexar tudo (hash + inspeção)")
    sub.add_parser("update", help="indexação incremental por tamanho/mtime")
    sub.add_parser("export-json", help="regravar catalog/asset-index.json")
    sub.add_parser("refresh-rules", help="reaplicar licenças e testes de compatibilidade sem rehash")
    sub.add_parser("tools", help="detectar Blender/assimp/FBX2glTF")

    def filters(p):
        p.add_argument("--category"); p.add_argument("--format", help="ex.: glb,gltf"); p.add_argument("--license", help="classe ou SPDX, ex.: CC0,CC-BY")
        p.add_argument("--engine"); p.add_argument("--allow-conversion", action="store_true", help="incluir formatos que exigem conversão")
        p.add_argument("--rigged", action="store_true"); p.add_argument("--animated", action="store_true")
        p.add_argument("--max-tris", type=int); p.add_argument("--min-tris", type=int)
        p.add_argument("--redistributable", action="store_true"); p.add_argument("--source"); p.add_argument("--pack"); p.add_argument("--style")
        p.add_argument("--kind", help="model,animation,texture,material-library,buffer,document ou all (padrão model,animation)")
        p.add_argument("--include-duplicates", action="store_true"); p.add_argument("--include-non-operational", action="store_true")

    p = sub.add_parser("search", help="busca FTS5 com filtros"); p.add_argument("query", nargs="?", default=""); filters(p)
    p.add_argument("--limit", type=int, default=20); p.add_argument("--text", action="store_true")
    p = sub.add_parser("info", help="registro completo de assets"); p.add_argument("ids", nargs="+")
    p = sub.add_parser("select", help="melhor asset por necessidade do jogo")
    p.add_argument("--need", help="descrição da necessidade, ex.: 'cavaleiro com animações'"); p.add_argument("--plan", help="JSON com roles")
    p.add_argument("--engine"); p.add_argument("--category"); p.add_argument("--format"); p.add_argument("--license")
    p.add_argument("--rigged", action="store_true"); p.add_argument("--animated", action="store_true"); p.add_argument("--max-tris", type=int)
    p.add_argument("--redistributable", action="store_true"); p.add_argument("--style"); p.add_argument("--allow-conversion", action="store_true")
    p.add_argument("--consistent-style", action="store_true", default=True); p.add_argument("--top", type=int, default=3); p.add_argument("--save")
    p = sub.add_parser("import", help="copiar assets + dependências para um projeto")
    p.add_argument("ids", nargs="+"); p.add_argument("--project", required=True); p.add_argument("--dest", default="vgb-assets")
    p.add_argument("--engine"); p.add_argument("--dry-run", action="store_true"); p.add_argument("--overwrite", action="store_true")
    p.add_argument("--force", action="store_true", help="importar mesmo não operacional"); p.add_argument("--require-redistributable", action="store_true")
    p = sub.add_parser("convert", help="converter via Blender/assimp/FBX2glTF instalados")
    p.add_argument("input", help="id, caminho da biblioteca ou arquivo"); p.add_argument("output"); p.add_argument("--tool", choices=["blender", "assimp", "fbx2gltf"])
    p.add_argument("--timeout", type=int, default=600)
    p = sub.add_parser("validate", help="integridade, corrompidos, dependências, licenças"); p.add_argument("--full", action="store_true", help="recalcular SHA-256")
    p.add_argument("--report")
    p = sub.add_parser("add", help="adicionar pacote (pasta ou .zip) à biblioteca")
    p.add_argument("source"); p.add_argument("--category", required=True); p.add_argument("--source-name", required=True); p.add_argument("--pack", required=True)
    p.add_argument("--license"); p.add_argument("--evidence"); p.add_argument("--attribution"); p.add_argument("--keep-links", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p = sub.add_parser("thumbnails", help="miniaturas PNG via Blender"); p.add_argument("ids", nargs="*"); p.add_argument("--query")
    p.add_argument("--category"); p.add_argument("--limit", type=int, default=10); p.add_argument("--size", type=int, default=256)
    p.add_argument("--force", action="store_true"); p.add_argument("--timeout", type=int, default=300)
    sub.add_parser("stats", help="estatísticas da biblioteca")
    p = sub.add_parser("licenses", help="relatório de licenças"); p.add_argument("--markdown"); p.add_argument("--list", choices=["public", "excluded"])
    return ap


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = build_parser().parse_args(argv)
    paths = C.Paths(Path(args.root) if args.root else None)
    if args.cmd == "index":
        out(C.index(paths, incremental=False, log=lambda m: print(m, file=sys.stderr)))
    elif args.cmd == "update":
        out(C.index(paths, incremental=True, log=lambda m: print(m, file=sys.stderr)))
    elif args.cmd == "export-json":
        C.export_json(paths); out({"json": str(paths.json)})
    elif args.cmd == "refresh-rules":
        out(C.reapply_licenses(paths))
    else:
        {"search": cmd_search, "info": cmd_info, "select": cmd_select, "import": cmd_import, "convert": cmd_convert,
         "validate": cmd_validate, "add": cmd_add, "thumbnails": cmd_thumbnails, "stats": cmd_stats,
         "licenses": cmd_licenses, "tools": cmd_tools}[args.cmd](paths, args)


if __name__ == "__main__":
    main()

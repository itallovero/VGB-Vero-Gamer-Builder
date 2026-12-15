"""VGB format inspectors (Python standard library only).

Each inspector returns a dict with only *verifiable* facts read from the file.
Anything that cannot be read stays absent / None ("desconhecido"). Nothing here
executes, imports or evaluates asset content.

Supported: glTF 2.0 (.gltf/.glb), OBJ + MTL, STL (ascii/binary), PLY (header),
FBX (binary node tree + ASCII heuristics), COLLADA (.dae), PNG/JPEG/HDR headers.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import struct
import zlib
from pathlib import Path
from urllib.parse import unquote

MODEL_EXTS = {".gltf", ".glb", ".obj", ".fbx", ".dae", ".stl", ".ply", ".blend", ".3ds", ".usdz", ".usd", ".usda", ".usdc"}
TEXTURE_EXTS = {".png", ".jpg", ".jpeg", ".tga", ".bmp", ".webp", ".ktx2", ".dds", ".hdr", ".exr", ".tif", ".tiff", ".gif"}
DOC_EXTS = {".txt", ".md", ".pdf", ".csv", ".json"}
LINK_EXTS = {".url", ".html", ".htm", ".webloc", ".lnk"}
ACTIVE_EXTS = {".exe", ".dll", ".bat", ".cmd", ".ps1", ".sh", ".py", ".js", ".vbs", ".msi", ".jar", ".scr", ".com", ".apk"}


class FormatError(Exception):
    """Raised when a file is structurally invalid (treated as corrupted)."""


# ----------------------------------------------------------------- helpers
def _ref(uri: str) -> str | None:
    """Normalise a relative URI found inside a model; None for embedded/remote."""
    if not uri or uri.startswith("data:"):
        return None
    if re.match(r"^[a-z][a-z0-9+.-]*://", uri, re.I):
        return None
    return unquote(uri).replace("\\", "/")


def _mat_mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def _node_matrix(node):
    if "matrix" in node:
        m = node["matrix"]  # column-major
        return [[m[c * 4 + r] for c in range(4)] for r in range(4)]
    t = node.get("translation", [0, 0, 0])
    q = node.get("rotation", [0, 0, 0, 1])
    s = node.get("scale", [1, 1, 1])
    x, y, z, w = q
    r = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
         [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
         [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    return [[r[0][0] * s[0], r[0][1] * s[1], r[0][2] * s[2], t[0]],
            [r[1][0] * s[0], r[1][1] * s[1], r[1][2] * s[2], t[1]],
            [r[2][0] * s[0], r[2][1] * s[1], r[2][2] * s[2], t[2]],
            [0, 0, 0, 1]]


def _bbox_dict(lo, hi, source):
    if lo is None or any(not math.isfinite(v) for v in lo + hi):
        return None
    size = [round(hi[i] - lo[i], 6) for i in range(3)]
    return {"min": [round(v, 6) for v in lo], "max": [round(v, 6) for v in hi], "size": size, "source": source}


# -------------------------------------------------------------------- glTF
def _load_gltf_json(path: Path, data: bytes):
    if path.suffix.lower() == ".glb":
        if len(data) < 20 or data[:4] != b"glTF":
            raise FormatError("GLB sem cabeçalho glTF")
        version, total = struct.unpack_from("<II", data, 4)
        if version != 2:
            raise FormatError(f"GLB versão {version} não suportada")
        if total > len(data):
            raise FormatError("GLB truncado")
        clen, ctype = struct.unpack_from("<II", data, 12)
        if ctype != 0x4E4F534A:
            raise FormatError("primeiro chunk GLB não é JSON")
        doc = json.loads(data[20:20 + clen].decode("utf-8"))
        has_bin = 20 + clen + 8 <= len(data)
        return doc, has_bin
    return json.loads(data.decode("utf-8-sig")), False


def inspect_gltf(path: Path) -> dict:
    data = path.read_bytes()
    try:
        doc, has_bin = _load_gltf_json(path, data)
    except (ValueError, UnicodeDecodeError, struct.error) as exc:
        raise FormatError(f"JSON glTF inválido: {exc}") from exc
    asset = doc.get("asset") or {}
    if str(asset.get("version", "")).split(".")[0] != "2":
        raise FormatError("asset.version glTF ausente ou diferente de 2.x")
    accessors = doc.get("accessors", [])
    meshes = doc.get("meshes", [])
    tris = 0
    tri_known = True
    for mesh in meshes:
        for prim in mesh.get("primitives", []):
            mode = prim.get("mode", 4)
            idx = prim.get("indices")
            pos = (prim.get("attributes") or {}).get("POSITION")
            count = None
            if idx is not None and idx < len(accessors):
                count = accessors[idx].get("count")
            elif pos is not None and pos < len(accessors):
                count = accessors[pos].get("count")
            if count is None:
                tri_known = False
                continue
            if mode == 4:
                tris += count // 3
            elif mode in (5, 6):
                tris += max(count - 2, 0)
    # bbox: transform POSITION accessor min/max corners through the node hierarchy
    lo = hi = None
    nodes = doc.get("nodes", [])
    scenes = doc.get("scenes", [])
    roots = scenes[doc.get("scene", 0)].get("nodes", []) if scenes else list(range(len(nodes)))
    ident = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    stack = [(r, ident) for r in roots if isinstance(r, int) and r < len(nodes)]
    seen = 0
    while stack and seen < 100000:
        seen += 1
        ni, parent = stack.pop()
        node = nodes[ni]
        world = _mat_mul(parent, _node_matrix(node))
        if "mesh" in node and node["mesh"] < len(meshes):
            # glTF 2.0 §3.7.3: a skinned mesh ignores its node's transform (joints place it); use bind-space positions
            place = ident if "skin" in node else world
            for prim in meshes[node["mesh"]].get("primitives", []):
                pos = (prim.get("attributes") or {}).get("POSITION")
                if pos is None or pos >= len(accessors):
                    continue
                a = accessors[pos]
                if "min" not in a or "max" not in a:
                    continue
                mn, mx = a["min"], a["max"]
                for cx in (mn[0], mx[0]):
                    for cy in (mn[1], mx[1]):
                        for cz in (mn[2], mx[2]):
                            p = [sum(place[r][c] * v for c, v in enumerate((cx, cy, cz, 1))) for r in range(3)]
                            lo = p if lo is None else [min(lo[i], p[i]) for i in range(3)]
                            hi = p if hi is None else [max(hi[i], p[i]) for i in range(3)]
        for child in node.get("children", []):
            if isinstance(child, int) and child < len(nodes):
                stack.append((child, world))
    deps, textures = [], []
    for b in doc.get("buffers", []):
        r = _ref(b.get("uri", ""))
        if r:
            deps.append({"ref": r, "role": "buffer"})
    for im in doc.get("images", []):
        r = _ref(im.get("uri", ""))
        if r:
            deps.append({"ref": r, "role": "texture"})
            textures.append(r)
        else:
            textures.append("(embutida)")
    skins = doc.get("skins", [])
    nodes = doc.get("nodes") or []
    joints = sorted({j for s in skins for j in s.get("joints", [])})
    anims = [a.get("name") or f"anim_{i}" for i, a in enumerate(doc.get("animations", []))]
    extras = asset.get("extras") if isinstance(asset.get("extras"), dict) else {}
    meta = {
        "generator": asset.get("generator"),
        "copyright": asset.get("copyright"),
        "author": extras.get("author") or extras.get("creator") or extras.get("artist"),
        "license": extras.get("license") or extras.get("licence"),
        "source": extras.get("source") or extras.get("sourceUrl") or extras.get("url"),
        "title": extras.get("title"),
    }
    return {
        "kind_hint": "model" if meshes else ("animation" if anims else "other"),
        "triangles": tris if (meshes and tri_known) else (0 if not meshes else None),
        "meshes": len(meshes),
        "materials": [m.get("name") or f"material_{i}" for i, m in enumerate(doc.get("materials", []))],
        "textures": textures,
        "rig": rig_info(len(skins), [nodes[j].get("name") for j in joints if j < len(nodes)], len(joints)) if skins else {"skinned": False},
        "animations": anims,
        "bbox": _bbox_dict(lo, hi, "gltf:accessor-min-max+node-transform"),
        "dependencies": deps,
        "embedded_binary": has_bin,
        "extensions_required": doc.get("extensionsRequired", []),
        "embedded_meta": {k: v for k, v in meta.items() if v},
    }


# --------------------------------------------------------------- OBJ / MTL
def inspect_obj(path: Path) -> dict:
    tris = faces = verts = 0
    lo = hi = None
    mtllibs, usemtl = [], set()
    groups = 0
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith("v "):
                parts = line.split()
                try:
                    p = [float(parts[1]), float(parts[2]), float(parts[3])]
                except (IndexError, ValueError):
                    continue
                verts += 1
                lo = p if lo is None else [min(lo[i], p[i]) for i in range(3)]
                hi = p if hi is None else [max(hi[i], p[i]) for i in range(3)]
            elif line.startswith("f "):
                n = len(line.split()) - 1
                if n >= 3:
                    faces += 1
                    tris += n - 2
            elif line.startswith("mtllib"):
                rest = line[6:].strip()
                if rest:
                    mtllibs.append(rest.replace("\\", "/"))
            elif line.startswith("usemtl"):
                usemtl.add(line[6:].strip())
            elif line.startswith(("g ", "o ")):
                groups += 1
    if verts == 0:
        raise FormatError("OBJ sem vértices")
    return {
        "kind_hint": "model" if faces else "other",
        "triangles": tris,
        "meshes": max(groups, 1),
        "materials": sorted(usemtl),
        "textures": [],
        "rig": {"skinned": False},
        "animations": [],
        "bbox": _bbox_dict(lo, hi, "obj:vertices"),
        "dependencies": [{"ref": m, "role": "material-library"} for m in mtllibs],
    }


MTL_MAP = re.compile(r"^\s*(map_Kd|map_Ka|map_Ks|map_Ns|map_d|map_Bump|map_bump|bump|disp|decal|norm|map_Pr|map_Pm|map_Ke|refl)\s+(.+)$", re.I)


def inspect_mtl(path: Path) -> dict:
    mats, tex = [], []
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            s = line.strip()
            if s.startswith("newmtl"):
                mats.append(s[6:].strip())
            m = MTL_MAP.match(s)
            if m:
                tokens = m.group(2).split()
                # skip options like -bm 1.0 / -s 1 1 1 ; texture is the last token(s)
                name = tokens[-1] if tokens else ""
                if name:
                    tex.append(name.replace("\\", "/"))
    return {"kind_hint": "material-library", "materials": mats, "textures": sorted(set(tex)),
            "dependencies": [{"ref": t, "role": "texture"} for t in sorted(set(tex))]}


# --------------------------------------------------------------------- STL
def inspect_stl(path: Path) -> dict:
    size = path.stat().st_size
    with open(path, "rb") as f:
        head = f.read(84)
        if len(head) >= 84:
            n = struct.unpack_from("<I", head, 80)[0]
            if 84 + n * 50 == size:
                lo = hi = None
                step = max(1, n // 20000)  # sample for speed on huge files, exact for small
                for i in range(n):
                    rec = f.read(50)
                    if len(rec) < 50:
                        raise FormatError("STL binário truncado")
                    if i % step:
                        continue
                    v = struct.unpack_from("<12f", rec)
                    for k in range(3):
                        p = list(v[3 + 3 * k: 6 + 3 * k])
                        lo = p if lo is None else [min(lo[j], p[j]) for j in range(3)]
                        hi = p if hi is None else [max(hi[j], p[j]) for j in range(3)]
                src = "stl:vertices" if step == 1 else f"stl:vertices-sampled-1/{step}"
                return {"kind_hint": "model", "triangles": n, "meshes": 1, "materials": [], "textures": [],
                        "rig": {"skinned": False}, "animations": [], "bbox": _bbox_dict(lo, hi, src), "dependencies": [],
                        "stl_encoding": "binary"}
    text = path.read_text(encoding="utf-8", errors="replace")
    if not text.lstrip().lower().startswith("solid"):
        raise FormatError("STL não é binário válido nem ASCII")
    lo = hi = None
    n = 0
    for m in re.finditer(r"vertex\s+(\S+)\s+(\S+)\s+(\S+)", text):
        p = [float(m.group(i)) for i in (1, 2, 3)]
        lo = p if lo is None else [min(lo[j], p[j]) for j in range(3)]
        hi = p if hi is None else [max(hi[j], p[j]) for j in range(3)]
    n = len(re.findall(r"\bfacet\b", text))
    if n == 0:
        raise FormatError("STL ASCII sem facetas")
    return {"kind_hint": "model", "triangles": n, "meshes": 1, "materials": [], "textures": [], "rig": {"skinned": False},
            "animations": [], "bbox": _bbox_dict(lo, hi, "stl:vertices"), "dependencies": [], "stl_encoding": "ascii"}


# --------------------------------------------------------------------- PLY
def inspect_ply(path: Path) -> dict:
    with open(path, "rb") as f:
        if f.readline().strip() != b"ply":
            raise FormatError("PLY sem assinatura")
        fmt, elements = None, {}
        textures = []
        for _ in range(10000):
            line = f.readline()
            if not line:
                raise FormatError("PLY sem end_header")
            s = line.decode("ascii", "replace").strip()
            if s.startswith("format"):
                fmt = s.split()[1]
            elif s.startswith("element"):
                _, name, count = s.split()[:3]
                elements[name] = int(count)
            elif s.lower().startswith("comment texturefile"):
                textures.append(s.split(None, 2)[2])
            elif s == "end_header":
                break
    faces = elements.get("face")
    return {"kind_hint": "model" if faces else "other", "triangles": None, "faces": faces, "vertices": elements.get("vertex"),
            "meshes": 1, "materials": [], "textures": textures, "rig": {"skinned": False}, "animations": [], "bbox": None,
            "dependencies": [{"ref": t, "role": "texture"} for t in textures], "ply_format": fmt}


# --------------------------------------------------------------------- FBX
class _FbxReader:
    def __init__(self, data: bytes):
        self.d = data
        self.version = struct.unpack_from("<I", data, 23)[0]
        self.wide = self.version >= 7500

    def _prop(self, pos):
        t = chr(self.d[pos]); pos += 1
        fixed = {"Y": ("<h", 2), "C": ("<?", 1), "I": ("<i", 4), "F": ("<f", 4), "D": ("<d", 8), "L": ("<q", 8)}
        if t in fixed:
            fmt, n = fixed[t]
            return struct.unpack_from(fmt, self.d, pos)[0], pos + n
        if t in "fdlib":
            length, enc, clen = struct.unpack_from("<III", self.d, pos); pos += 12
            raw = self.d[pos:pos + clen]
            return ("array", t, length, enc, raw), pos + clen
        if t in "SR":
            ln = struct.unpack_from("<I", self.d, pos)[0]; pos += 4
            return self.d[pos:pos + ln], pos + ln
        raise FormatError(f"tipo de propriedade FBX desconhecido {t!r}")

    def nodes(self, pos, end):
        hdr = "<QQQ" if self.wide else "<III"
        hlen = 24 if self.wide else 12
        while pos + hlen <= end:
            endoff, nprops, plen = struct.unpack_from(hdr, self.d, pos)
            if endoff == 0:
                return
            if endoff > len(self.d) or endoff <= pos:
                raise FormatError("FBX com offset de nó inválido (truncado/corrompido)")
            nlen = self.d[pos + hlen]
            name = self.d[pos + hlen + 1: pos + hlen + 1 + nlen].decode("ascii", "replace")
            p = pos + hlen + 1 + nlen
            props = []
            for _ in range(nprops):
                v, p = self._prop(p)
                props.append(v)
            children_start = pos + hlen + 1 + nlen + plen
            yield name, props, children_start, endoff
            pos = endoff


def _fbx_array(v):
    _, t, length, enc, raw = v
    if enc == 1:
        raw = zlib.decompress(raw)
    fmt = {"i": "i", "l": "q", "f": "f", "d": "d", "b": "b"}[t]
    return struct.unpack(f"<{length}{fmt}", raw[: length * struct.calcsize(fmt)])


def _s(v):
    return v.decode("utf-8", "replace") if isinstance(v, (bytes, bytearray)) else str(v)


def inspect_fbx(path: Path) -> dict:
    data = path.read_bytes()
    if data.startswith(b"Kaydara FBX Binary"):
        return _inspect_fbx_binary(path, data)
    head = data[:4096].decode("utf-8", "replace")
    if "FBXHeaderExtension" in head or "; FBX" in head:
        return _inspect_fbx_ascii(data.decode("utf-8", "replace"))
    raise FormatError("arquivo .fbx sem cabeçalho FBX binário ou ASCII")


def _inspect_fbx_binary(path: Path, data: bytes) -> dict:
    r = _FbxReader(data)
    tris = 0
    tri_known = True
    geoms = 0
    materials, textures, deps = [], [], []
    limbs = 0
    limb_names = []
    skins = 0
    anim_stacks = []
    unit = None
    up_axis = None
    lo = hi = None

    def walk(start, end, depth, parent):
        nonlocal tris, tri_known, geoms, limbs, skins, unit, up_axis, lo, hi
        for name, props, cs, ce in r.nodes(start, end):
            if parent == "Objects":
                cls = _s(props[2]) if len(props) > 2 else ""
                label = _s(props[1]).split("\x00")[0] if len(props) > 1 else ""
                if name == "Geometry" and cls == "Mesh":
                    geoms += 1
                elif name == "Material":
                    materials.append(label)
                elif name == "Model" and cls == "LimbNode":
                    limbs += 1
                    limb_names.append(label)
                elif name == "Deformer" and cls == "Skin":
                    skins += 1
                elif name == "AnimationStack":
                    anim_stacks.append(label)
            if name == "PolygonVertexIndex" and props and isinstance(props[0], tuple):
                try:
                    arr = _fbx_array(props[0])
                    n = 0
                    for v in arr:
                        n += 1
                        if v < 0:
                            tris += max(n - 2, 0)
                            n = 0
                except (zlib.error, struct.error):
                    tri_known = False
            if name == "Vertices" and props and isinstance(props[0], tuple) and parent == "Geometry":
                try:
                    arr = _fbx_array(props[0])
                    xs, ys, zs = arr[0::3], arr[1::3], arr[2::3]
                    if xs:
                        a, b = [min(xs), min(ys), min(zs)], [max(xs), max(ys), max(zs)]
                        lo = a if lo is None else [min(lo[i], a[i]) for i in range(3)]
                        hi = b if hi is None else [max(hi[i], b[i]) for i in range(3)]
                except (zlib.error, struct.error):
                    pass
            if name in ("RelativeFilename", "FileName") and props and parent in ("Texture", "Video"):
                ref = _s(props[0]).replace("\\", "/")
                if ref and ref not in textures:
                    textures.append(ref)
            if name == "P" and parent == "Properties70" and props:
                key = _s(props[0])
                if key == "UnitScaleFactor" and len(props) > 4:
                    unit = props[4]
                elif key == "UpAxis" and len(props) > 4:
                    up_axis = props[4]
            if ce > cs:
                walk(cs, ce, depth + 1, name)

    try:
        walk(27, len(data), 0, "")
    except (struct.error, IndexError) as exc:
        raise FormatError(f"FBX binário corrompido: {exc}") from exc
    # texture refs: keep the RelativeFilename-like (prefer relative) entries
    for t in textures:
        deps.append({"ref": t, "role": "texture"})
    return {
        "kind_hint": "model" if geoms else ("animation" if anim_stacks else "other"),
        "triangles": tris if tri_known else None,
        "meshes": geoms,
        "materials": sorted(set(materials)),
        "textures": textures,
        "rig": rig_info(skins, limb_names, limbs),
        "animations": anim_stacks,
        "bbox": _bbox_dict(lo, hi, "fbx:geometry-vertices(local, sem transformações)"),
        "dependencies": deps,
        "fbx_version": r.version,
        "fbx_encoding": "binary",
        "unit_scale_factor": unit,
        "up_axis": up_axis,
    }


def rig_info(skins: int, names, count=None) -> dict:
    """Rig summary with a skeleton signature: sha256 of the sorted, de-duplicated joint names.
    Two files with the same signature share joint names exactly, so animations can be retargeted 1:1."""
    clean = sorted({str(n).split("::")[-1].strip() for n in names if n})
    count = count if count is not None else len(clean)
    if not skins and not count:
        return {"skinned": False}
    out = {"skinned": skins > 0, "skins": skins, "joints": count}
    if clean:
        out["skeleton_signature"] = hashlib.sha256("\n".join(clean).encode("utf-8")).hexdigest()[:16]
        out["joint_names_sample"] = clean[:6]
    return out


def _inspect_fbx_ascii(text: str) -> dict:
    ver = re.search(r"FBXVersion:\s*(\d+)", text)
    geoms = len(re.findall(r'Geometry:\s*\d+,\s*"[^"]*",\s*"Mesh"', text))
    mats = re.findall(r'Material:\s*\d+,\s*"Material::([^"]*)"', text)
    limb_names = re.findall(r'Model:\s*\d+,\s*"(?:Model::)?([^"]*)",\s*"LimbNode"', text)
    limbs = len(limb_names)
    skins = len(re.findall(r'Deformer:\s*\d+,\s*"[^"]*",\s*"Skin"', text))
    stacks = re.findall(r'AnimationStack:\s*\d+,\s*"AnimStack::([^"]*)"', text)
    tex = sorted(set(m.replace("\\", "/") for m in re.findall(r'RelativeFilename:\s*"([^"]+)"', text)))
    tris = 0
    tri_known = geoms > 0
    for m in re.finditer(r"PolygonVertexIndex:\s*\*?\d*\s*\{?\s*(?:a:)?\s*([-\d,\s]+)", text):
        n = 0
        for tok in m.group(1).replace("\n", ",").split(","):
            tok = tok.strip()
            if not tok:
                continue
            try:
                v = int(tok)
            except ValueError:
                tri_known = False
                break
            n += 1
            if v < 0:
                tris += max(n - 2, 0)
                n = 0
    lo = hi = None
    for m in re.finditer(r"\bVertices:\s*\*?\d*\s*\{?\s*(?:a:)?\s*([-\d.eE,+\s]+)", text):
        try:
            vals = [float(x) for x in m.group(1).replace("\n", ",").split(",") if x.strip()]
        except ValueError:
            continue
        xs, ys, zs = vals[0::3], vals[1::3], vals[2::3]
        if xs and len(xs) == len(zs):
            a, b = [min(xs), min(ys), min(zs)], [max(xs), max(ys), max(zs)]
            lo = a if lo is None else [min(lo[i], a[i]) for i in range(3)]
            hi = b if hi is None else [max(hi[i], b[i]) for i in range(3)]
    return {"kind_hint": "model" if geoms else ("animation" if stacks else "other"),
            "triangles": tris if tri_known else None, "meshes": geoms,
            "materials": sorted(set(mats)), "textures": tex,
            "rig": rig_info(skins, limb_names, limbs),
            "animations": stacks, "bbox": _bbox_dict(lo, hi, "fbx-ascii:geometry-vertices(local, sem transformações)"),
            "dependencies": [{"ref": t, "role": "texture"} for t in tex],
            "fbx_version": int(ver.group(1)) if ver else None, "fbx_encoding": "ascii"}


# --------------------------------------------------------------------- DAE
def inspect_dae(path: Path) -> dict:
    import xml.etree.ElementTree as ET
    raw = path.read_bytes()
    if b"<!ENTITY" in raw[:4096]:
        raise FormatError("DAE com declaração ENTITY recusada por segurança")
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        raise FormatError(f"XML COLLADA inválido: {exc}") from exc
    ns = root.tag.split("}")[0] + "}" if root.tag.startswith("{") else ""
    tris = 0
    for t in root.iter(f"{ns}triangles"):
        tris += int(t.get("count", 0))
    for pl in list(root.iter(f"{ns}polylist")) + list(root.iter(f"{ns}polygons")):
        vc = pl.find(f"{ns}vcount")
        if vc is not None and vc.text:
            tris += sum(max(int(v) - 2, 0) for v in vc.text.split())
        else:
            tris += int(pl.get("count", 0))
    geoms = len(list(root.iter(f"{ns}geometry")))
    mats = [m.get("name") or m.get("id") for m in root.iter(f"{ns}material")]
    imgs = [i.text.strip() for i in root.iter(f"{ns}init_from") if i.text and re.search(r"\.(png|jpe?g|tga|bmp|dds)$", i.text.strip(), re.I)]
    imgs = sorted(set(unquote(i).replace("file://", "").replace("\\", "/") for i in imgs))
    skins = len(list(root.iter(f"{ns}skin")))
    joint_names = [n.get("name") or n.get("sid") or n.get("id") for n in root.iter(f"{ns}node") if n.get("type") == "JOINT"]
    joints = len(joint_names)
    clips = [c.get("name") or c.get("id") for c in root.iter(f"{ns}animation_clip")]
    if not clips and list(root.iter(f"{ns}animation")):
        clips = ["(animação sem clipe nomeado)"]
    unit = root.find(f"{ns}asset/{ns}unit")
    up = root.find(f"{ns}asset/{ns}up_axis")
    author = root.find(f"{ns}asset/{ns}contributor/{ns}author")
    copyright_ = root.find(f"{ns}asset/{ns}contributor/{ns}copyright")
    meta = {"author": author.text.strip() if author is not None and author.text else None,
            "copyright": copyright_.text.strip() if copyright_ is not None and copyright_.text else None}
    return {"kind_hint": "model" if geoms else ("animation" if clips else "other"), "triangles": tris, "meshes": geoms,
            "materials": sorted(set(filter(None, mats))), "textures": imgs,
            "rig": rig_info(skins, joint_names, joints),
            "animations": clips, "bbox": None, "dependencies": [{"ref": i, "role": "texture"} for i in imgs],
            "unit_meter": float(unit.get("meter")) if unit is not None and unit.get("meter") else None,
            "up_axis": up.text.strip() if up is not None and up.text else None,
            "embedded_meta": {k: v for k, v in meta.items() if v}}


# ------------------------------------------------------------------ images
def inspect_image(path: Path) -> dict:
    with open(path, "rb") as f:
        head = f.read(64 * 1024)
    ext = path.suffix.lower()
    w = h = None
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        w, h = struct.unpack(">II", head[16:24])
    elif head[:2] == b"\xff\xd8":
        i = 2
        while i < len(head) - 9:
            if head[i] != 0xFF:
                i += 1
                continue
            marker = head[i + 1]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack(">HH", head[i + 5:i + 9])
                break
            seg = struct.unpack(">H", head[i + 2:i + 4])[0]
            i += 2 + seg
    elif head.startswith(b"#?RADIANCE") or head.startswith(b"#?RGBE"):
        m = re.search(rb"\n-Y (\d+) \+X (\d+)", head)
        if m:
            h, w = int(m.group(1)), int(m.group(2))
    elif ext in (".png", ".jpg", ".jpeg", ".hdr"):
        raise FormatError("cabeçalho de imagem inválido para a extensão")
    return {"kind_hint": "texture", "width": w, "height": h}


INSPECTORS = {".gltf": inspect_gltf, ".glb": inspect_gltf, ".obj": inspect_obj, ".mtl": inspect_mtl,
              ".stl": inspect_stl, ".ply": inspect_ply, ".fbx": inspect_fbx, ".dae": inspect_dae,
              ".png": inspect_image, ".jpg": inspect_image, ".jpeg": inspect_image, ".hdr": inspect_image}


def inspect(path: Path) -> dict:
    """Return verifiable facts. Raises FormatError for structurally invalid files."""
    fn = INSPECTORS.get(path.suffix.lower())
    if fn is None:
        return {}
    try:
        return fn(path)
    except FormatError:
        raise
    except (ValueError, KeyError, IndexError, TypeError, struct.error, zlib.error, UnicodeDecodeError, OverflowError) as exc:
        raise FormatError(f"{type(exc).__name__}: {exc}") from exc


def kind_for(ext: str) -> str:
    ext = ext.lower()
    if ext in MODEL_EXTS:
        return "model"
    if ext == ".mtl":
        return "material-library"
    if ext == ".bin":
        return "buffer"
    if ext in TEXTURE_EXTS:
        return "texture"
    if ext in DOC_EXTS:
        return "document"
    if ext in LINK_EXTS:
        return "link"
    if ext in ACTIVE_EXTS:
        return "active-content"
    return "other"

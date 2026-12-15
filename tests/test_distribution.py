"""End-to-end tests for packaging, installing, syncing, updating and uninstalling VGB.

Uses a synthetic library inside a temporary copy of the skill; no network, nothing touches the real ~/.claude.
Run from the repository root:  python -m unittest discover -s tests -v
"""
import importlib.util
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile
import zlib
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SKILL = REPO / "skills" / "vgb"
INSTALLER = REPO / "installers" / "vgb_installer.py"
PACKAGER = REPO / "tools" / "package_release.py"
CC0_PACK = "terrenos/kaykit/block-bits/test-fixture"           # scope covered by a CC0 rule in license-evidence.json
QAL_PACK = "criaturas/quaternius/bestiary-dungeon-monsters-kit/test-fixture"  # restricted (Quaternius QAL)


def png_bytes():
    chunk = lambda t, b: struct.pack(">I", len(b)) + t + b + struct.pack(">I", zlib.crc32(t + b))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"\x00\x20\x60\xff")) + chunk(b"IEND", b""))


def run(*cmd, env=None, check=True):
    r = subprocess.run([sys.executable, *map(str, cmd)], capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    if check and r.returncode != 0:
        raise AssertionError(f"{cmd} failed ({r.returncode}):\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
    return r


def load_sync(root: Path):
    os.environ["VGB_SKILL_ROOT"] = str(root)
    spec = importlib.util.spec_from_file_location("library_sync", SKILL / "scripts" / "library-sync.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    del os.environ["VGB_SKILL_ROOT"]
    return mod


class DistributionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="vgb-dist-"))
        cls.env = {**os.environ, "CLAUDE_CONFIG_DIR": str(cls.tmp / "claude-home"), "VGB_CACHE_DIR": str(cls.tmp / "cache"),
                   "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
        cls.env.pop("VGB_SKILL_ROOT", None)
        # 1. fixture skill with a small library
        cls.src = cls.tmp / "src" / "vgb"
        shutil.copytree(SKILL, cls.src, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "assets", "asset-index.*", ".vgb-install.json"))
        lib = cls.src / "assets" / "biblioteca-3d"
        cc0 = lib / CC0_PACK
        (cc0 / "Textures").mkdir(parents=True)
        (cc0 / "block.obj").write_text("mtllib block.mtl\nv 0 0 0\nv 1 0 0\nv 1 1 0\nv 0 1 1\nusemtl m\nf 1 2 3\nf 1 3 4\n")
        (cc0 / "block.mtl").write_text("newmtl m\nKd 1 1 1\nmap_Kd Textures/block_color.png\n")
        (cc0 / "Textures" / "block_color.png").write_bytes(png_bytes())
        (cc0 / "crate.obj").write_text("v 0 0 0\nv 2 0 0\nv 2 2 0\nf 1 2 3\n")
        qal = lib / QAL_PACK
        qal.mkdir(parents=True)
        (qal / "monster.obj").write_text("v 0 0 0\nv 1 0 0\nv 0 1 0\nf 1 2 3\n")
        unknown = lib / "outros" / "unknown-source" / "mystery"
        unknown.mkdir(parents=True)
        (unknown / "thing.obj").write_text("v 0 0 0\nv 1 0 0\nv 0 1 0\nf 1 2 3\n")
        run(cls.src / "scripts" / "asset-engine.py", "index", env=cls.env)
        # 2. package (tiny part size forces several parts)
        cls.dist = cls.tmp / "dist"
        out = run(PACKAGER, "--skill", cls.src, "--out", cls.dist, "--version", "9.9.9", "--part-size", "100", env=cls.env)
        cls.pack_report = json.loads(out.stdout[out.stdout.index("{"):])
        cls.project = cls.tmp / "game"
        cls.project.mkdir()
        cls.dest = cls.project / ".claude" / "skills" / "vgb"

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def install(self, *extra, command="install", check=True):
        return run(INSTALLER, command, "--scope", "project", "--project-dir", self.project, *extra, env=self.env, check=check)

    def test_1_package_only_redistributable(self):
        names = sorted(p.name for p in self.dist.iterdir())
        self.assertIn("vgb-core.zip", names)
        self.assertIn("SHA256SUMS.txt", names)
        self.assertGreaterEqual(sum(n.startswith("vgb-assets-part-") for n in names), 2)
        packed = set()
        for z in self.dist.glob("vgb-assets-part-*.zip"):
            packed |= set(zipfile.ZipFile(z).namelist())
        self.assertIn(f"vgb/assets/biblioteca-3d/{CC0_PACK}/Textures/block_color.png", packed)
        self.assertFalse(any("quaternius" in n or "unknown-source" in n for n in packed))
        excluded = json.loads((self.dist / "vgb-excluded-by-license.json").read_text())
        self.assertEqual(excluded["count"], 2)
        manifest = json.loads((self.dist / "manifest.json").read_text())
        self.assertEqual(manifest["library_files"], 4)
        sums = (self.dist / "SHA256SUMS.txt").read_text()
        for p in manifest["parts"]:
            self.assertIn(f"{p['sha256']}  {p['name']}", sums)
        # public catalog: only packed (redistributable) rows, FTS consistent
        self.assertIn(f"{manifest['catalog']['sha256']}  vgb-catalog-public.zip", sums)
        cat_dir = self.tmp / "catalog-public"
        with zipfile.ZipFile(self.dist / "vgb-catalog-public.zip") as z:
            self.assertEqual(sorted(z.namelist()), ["vgb/catalog/asset-index.json", "vgb/catalog/asset-index.sqlite"])
            z.extractall(cat_dir)
        import sqlite3
        con = sqlite3.connect(cat_dir / "vgb" / "catalog" / "asset-index.sqlite")
        rels = {r[0] for r in con.execute("SELECT rel_path FROM assets")}
        self.assertEqual(len(rels), 4)
        self.assertFalse(any("quaternius" in r or "unknown-source" in r for r in rels))
        self.assertEqual(con.execute("SELECT COUNT(*) FROM assets_fts").fetchone()[0], 4)
        con.close()
        js = json.loads((cat_dir / "vgb" / "catalog" / "asset-index.json").read_text(encoding="utf-8"))
        self.assertEqual(js["count"], 4)

    def test_2_offline_install_update_and_use(self):
        out = self.install("--offline", self.dist)
        self.assertIn("VGB — Vero Gamer Builder pronta", out.stdout)
        self.assertNotIn("sincronização da biblioteca falhou", out.stdout)
        self.assertIn("Biblioteca: SYNCED", out.stdout)
        self.assertTrue((self.dest / "SKILL.md").is_file())
        self.assertTrue((self.dest / "assets" / "biblioteca-3d" / CC0_PACK / "Textures" / "block_color.png").is_file())
        self.assertFalse((self.dest / "assets" / "biblioteca-3d" / QAL_PACK).exists())
        self.assertIn('"PASS"', run(self.dest / "scripts" / "vgb.py", "verify", env=self.env).stdout)
        found = run(self.dest / "scripts" / "asset-engine.py", "search", "block", "--text", env=self.env).stdout
        self.assertIn("block", found.lower())
        # use from an unrelated project: import with dependencies
        other = self.tmp / "other-project"
        other.mkdir()
        res = json.loads(run(self.dest / "scripts" / "asset-engine.py", "search", "block", "--limit", "1", env=self.env).stdout)
        aid = (res["results"] if isinstance(res, dict) else res)[0]["id"]
        run(self.dest / "scripts" / "asset-engine.py", "import", aid, "--project", other, "--engine", "threejs", env=self.env)
        self.assertTrue(any(p.name == "block_color.png" for p in other.rglob("*")))
        # update: same packages -> nothing re-extracted, library preserved
        out = self.install("--offline", self.dist, command="update")
        state = json.loads((self.dest / ".vgb-install.json").read_text())
        self.assertEqual(len(state["library"]["packs"]), len(list(self.dist.glob("vgb-assets-part-*.zip"))))
        self.assertTrue((self.dest / "assets" / "biblioteca-3d" / CC0_PACK / "block.obj").is_file())
        self.assertTrue(any((Path(self.env["CLAUDE_CONFIG_DIR"]) / "vgb-backups").iterdir()))

    def test_3_tampered_pack_rejected(self):
        bad = self.tmp / "dist-bad"
        shutil.copytree(self.dist, bad)
        part = sorted(bad.glob("vgb-assets-part-*.zip"))[0]
        data = bytearray(part.read_bytes())
        data[40] ^= 0xFF
        part.write_bytes(bytes(data))
        r = run(self.src / "scripts" / "library-sync.py", "sync", "--offline", bad, "--force", env=self.env, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("SHA-256", r.stderr + r.stdout)

    def test_4_zip_slip_and_executables_blocked(self):
        evil = self.tmp / "evil.zip"
        with zipfile.ZipFile(evil, "w") as z:
            z.writestr("biblioteca-3d/../../escape.txt", "x")
            z.writestr("biblioteca-3d/pack/run-me.exe", "MZ")
            z.writestr("biblioteca-3d/pack/ok.obj", "v 0 0 0\n")
        root = self.tmp / "slip-skill"
        lib = root / "assets" / "biblioteca-3d"
        sync = load_sync(root)
        rep = sync.extract_pack(evil, lib)
        self.assertEqual(rep["extracted"], 1)
        self.assertEqual(rep["blocked"], ["pack/run-me.exe"])
        self.assertEqual(len(rep["unsafe"]), 1)
        self.assertFalse((self.tmp / "escape.txt").exists())
        self.assertFalse((root / "escape.txt").exists())

    def test_5_uninstall_restore_purge(self):
        if not self.dest.exists():
            self.install("--offline", self.dist)
        self.install(command="uninstall")
        self.assertFalse(self.dest.exists())
        self.install(command="restore")
        self.assertTrue((self.dest / "SKILL.md").is_file())
        self.assertTrue((self.dest / "assets" / "biblioteca-3d" / CC0_PACK / "block.obj").is_file())
        status = json.loads(self.install(command="status").stdout)
        self.assertEqual(status["core_integrity"], "PASS")
        self.install("--purge", command="uninstall")
        self.assertFalse(self.dest.exists())

    def test_8_core_zip_is_reproducible(self):
        a, b = self.tmp / "repro-a", self.tmp / "repro-b"
        run(PACKAGER, "--skill", SKILL, "--core-only", "--out", a, env=self.env)
        os.utime(SKILL / "SKILL.md")  # a new mtime must not change the bytes
        run(PACKAGER, "--skill", SKILL, "--core-only", "--out", b, env=self.env)
        self.assertEqual((a / "vgb-core.zip").read_bytes(), (b / "vgb-core.zip").read_bytes())

    def test_9_audit_release(self):
        audit = REPO / "tools" / "audit_release.py"
        self.assertIn('"PASS"', run(audit, self.dist, env=self.env).stdout)
        bad = self.tmp / "dist-audit"
        shutil.copytree(self.dist, bad)
        part = sorted(bad.glob("vgb-assets-part-*.zip"))[0]
        with zipfile.ZipFile(part, "a") as z:
            z.writestr(f"vgb/assets/biblioteca-3d/{QAL_PACK}/monster.obj", "v 0 0 0\n")
            z.writestr("vgb/assets/biblioteca-3d/outros/x/run.exe", b"MZ")
        out = run(audit, bad, env=self.env, check=False)
        self.assertEqual(out.returncode, 1)
        self.assertIn("licença sem redistribuição", out.stdout)
        self.assertIn("executável", out.stdout)
        self.assertIn("SHA-256 diferente", out.stdout)

    def test_6_core_only_from_checkout(self):
        proj = self.tmp / "core-only"
        proj.mkdir()
        run(INSTALLER, "install", "--scope", "project", "--project-dir", proj, "--core-only", env=self.env)
        d = proj / ".claude" / "skills" / "vgb"
        self.assertIn('"PASS"', run(d / "scripts" / "vgb.py", "verify", env=self.env).stdout)
        self.assertFalse((d / "assets" / "biblioteca-3d").exists())

    def test_7_source_organised_zip_is_remapped(self):
        """Zips published per source (as in the original collection) land in the library layout."""
        z = self.tmp / "KayKit.zip"
        with zipfile.ZipFile(z, "w") as zf:
            zf.writestr("KayKit/block-bits/KayKit_BlockBits_1.0_FREE/License.txt", "CC0 1.0")
            zf.writestr("KayKit/block-bits/KayKit_BlockBits_1.0_FREE/Assets/gltf/block.gltf", "{}")
            zf.writestr("Unknown/thing/model.obj", "v 0 0 0\n")
        root = self.tmp / "remap-skill"
        shutil.copytree(SKILL / "catalog", root / "catalog")
        sync = load_sync(root)
        rep = sync.extract_pack(z, root / "assets" / "biblioteca-3d")
        lib = root / "assets" / "biblioteca-3d"
        self.assertEqual(rep["remapped"], 2)
        self.assertTrue((lib / "terrenos/kaykit/block-bits/KayKit_BlockBits_1.0_FREE/Assets/gltf/block.gltf").is_file())
        self.assertTrue((lib / "Unknown/thing/model.obj").is_file())  # unmapped files keep their path


if __name__ == "__main__":
    unittest.main(verbosity=2)

#!/usr/bin/env python3
"""Tests synthetic fixtures only, no network or installation into a real project."""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
sys.dont_write_bytecode=True
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
import vgb


def copy_core(dst):
    for rel, src in vgb.file_set(vgb.ROOT).items():
        out = Path(dst) / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, out)
    shutil.copy2(vgb.ROOT / vgb.MANIFEST, Path(dst) / vgb.MANIFEST)

class VGBTests(unittest.TestCase):
    def test_integrity(self):
        self.assertEqual(vgb.verify()['status'],'PASS')
    def test_tampered_file(self):
        with tempfile.TemporaryDirectory() as t:
            copy=Path(t)/'copy'; copy_core(copy)
            with (copy/'README.md').open('a',encoding='utf-8') as f:f.write('\ntampered')
            with self.assertRaises(ValueError):vgb.verify(copy)
    def test_extra_file(self):
        with tempfile.TemporaryDirectory() as t:
            copy=Path(t)/'copy'; copy_core(copy); (copy/'extra.txt').write_text('x')
            with self.assertRaises(ValueError):vgb.verify(copy)
    def test_install_plan_then_apply_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t); out=vgb.install(p); self.assertEqual(out['status'],'PLAN_ONLY');self.assertFalse((p/'.claude').exists())
            self.assertEqual(vgb.install(p,True)['status'],'INSTALLED_FILES')
            self.assertEqual(vgb.verify(p/'.claude/skills'/vgb.NAME)['status'],'PASS')
            with self.assertRaises(ValueError):vgb.install(p,True)
    def test_verify_rejects_symlink(self):
        with tempfile.TemporaryDirectory() as t:
            copy=Path(t)/'copy'; copy_core(copy)
            try: (copy/'external').symlink_to(Path(t))
            except (OSError,NotImplementedError): self.skipTest('symlink unavailable')
            with self.assertRaises(ValueError):vgb.verify(copy)
    def test_install_refuses_symlink_destination(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'project';p.mkdir(); outside=Path(t)/'outside';outside.mkdir()
            try: (p/'.claude').symlink_to(outside,target_is_directory=True)
            except (OSError,NotImplementedError): self.skipTest('symlink unavailable')
            with self.assertRaises(ValueError):vgb.install(p,True)
            self.assertEqual(list(outside.iterdir()),[])
    def test_doctor(self):
        with tempfile.TemporaryDirectory() as t:
            self.assertGreaterEqual(vgb.doctor(t)['free_bytes'],0)
    @unittest.skipUnless(shutil.which('git'),'git not available')
    def test_repo_inventory(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)
            def git(*args):subprocess.run(['git','-C',t,*args],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
            git('init');git('config','user.email','fixture@example.invalid');git('config','user.name','Fixture')
            (p/'SKILL.md').write_text('example');(p/'tool.py').write_text('raise RuntimeError("DO NOT EXECUTE")');(p/'LICENSE').write_text('fixture only')
            git('add','.');git('commit','-m','fixture')
            out=vgb.audit(p);self.assertEqual(out['tracked_files'],3);self.assertEqual(out['worktree_status'],'NOT_CHECKED');self.assertIn('tool.py',out['scripts_and_workflows']);self.assertEqual(len(out['documents']),2)
    def make_run(self,arm,score,status='PASS',case='x',repeat=1,critical=False):
        return dict(case_id=case,repeat=repeat,arm=arm,status=status,scores={k:score for k in vgb.WEIGHTS},critical_failure=critical,evidence=['synthetic fixture only'])
    def test_evaluate_pairs_and_incomplete(self):
        out=vgb.evaluate({'runs':[self.make_run('A',60),self.make_run('B',80),self.make_run('A',50,case='y'),self.make_run('B',0,status='BLOCKED',case='y')]})
        self.assertEqual(out['paired'],1);self.assertAlmostEqual(out['mean_delta_points'],20);self.assertEqual(len(out['incomplete_pairs']),1)
    def test_evaluate_duplicate(self):
        with self.assertRaises(ValueError):vgb.evaluate({'runs':[self.make_run('A',50),self.make_run('A',60)]})
    def test_evaluate_no_evidence(self):
        r=self.make_run('A',50);r['evidence']=[]
        with self.assertRaises(ValueError):vgb.evaluate({'runs':[r]})
    def test_evaluate_critical_regression(self):
        o=vgb.evaluate({'runs':[self.make_run('A',70),self.make_run('B',20,status='FAIL',critical=True)]})
        self.assertEqual(len(o['critical_failures']),1);self.assertEqual(len(o['regressions']),1)
    def test_evaluate_invalid_scores(self):
        with self.assertRaises(ValueError):vgb.evaluate({'runs':[self.make_run('A',float('nan'))]})

if __name__=='__main__':unittest.main(verbosity=2)

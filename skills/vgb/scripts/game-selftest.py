#!/usr/bin/env python3
"""Test only original VERO routing and evidence contracts, with synthetic files."""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
sys.dont_write_bytecode=True
import importlib.util
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location('game_tools',Path(__file__).with_name('game-tools.py'))
g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)

class Tests(unittest.TestCase):
    def test_catalog(self):
        c=json.loads((g.ROOT/'references/gamedev-catalog.json').read_text())
        self.assertEqual(len(c['skills']),82);self.assertEqual(len(set(x['name'] for x in c['skills'])),82)
    def test_routes_exist(self):
        for e in g.ENGINE_SKILLS:
            for f in g.FEATURES:
                self.assertEqual(g.route(e,f)['status'],'HINTS_ONLY')
    def test_focus(self):
        r=g.route('godot','movement','platformer');self.assertEqual([x['name'] for x in r['candidate_skills']],['godot-2d-movement','input-systems','platformer']);self.assertNotIn('game-loop',[x['name'] for x in r['candidate_skills']])
    def test_unreal(self):
        r=g.route('unreal','full-game');self.assertIn('references/unreal-windows.md',r['references']);self.assertEqual(r['candidate_skills'][0]['name'],'game-loop')
    def test_multiplayer(self):
        r=g.route('roblox','multiplayer');self.assertIn('references/multiplayer-coop.md',r['references']);self.assertEqual(r['candidate_skills'][0]['name'],'roblox-networking')
    def test_missing_native(self):
        r=g.route('babylonjs','core');self.assertEqual(r['candidate_skills'],[])
    def test_invalid_route(self):
        with self.assertRaises(ValueError):g.route('madeup','movement')
    def fixture(self,p,profile):
        stages=[]
        for name,kinds in g.PROFILES[profile]:
            ev=[]
            for k in sorted(kinds):
                f=p/(name+'-'+k+'.txt');f.write_text('synthetic test data '+name+k);ev.append(dict(kind=k,path=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
            stages.append(dict(stage=name,status='PASS',reason='synthetic only',evidence=ev))
        return dict(profile=profile,subject='synthetic',revision='fixture',stages=stages)
    def test_all_profiles_complete(self):
        for profile in g.PROFILES:
            with tempfile.TemporaryDirectory() as d:
                p=Path(d);r=self.fixture(p,profile);self.assertEqual(g.gate(profile,r,p)['status'],'RECORD_COMPLETE')
    def test_incomplete(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);r=self.fixture(p,'asset');r['stages']=r['stages'][:2];self.assertEqual(g.gate('asset',r,p)['status'],'RECORD_INCOMPLETE')
    def test_out_of_order(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);r=self.fixture(p,'asset');r['stages'][0],r['stages'][1]=r['stages'][1],r['stages'][0]
            with self.assertRaises(ValueError):g.gate('asset',r,p)
    def test_no_pass_after_block(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);r=self.fixture(p,'game');r['stages'][0]['status']='BLOCKED'
            with self.assertRaises(ValueError):g.gate('game',r,p)
    def test_hash(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);r=self.fixture(p,'game');(p/r['stages'][0]['evidence'][0]['path']).write_text('changed')
            with self.assertRaises(ValueError):g.gate('game',r,p)
    def test_traversal(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);r=self.fixture(p,'game');r['stages'][0]['evidence'][0]['path']='../file'
            with self.assertRaises(ValueError):g.gate('game',r,p)
    def test_missing_kind(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);r=self.fixture(p,'asset');r['stages'][0]['evidence'].pop()
            with self.assertRaises(ValueError):g.gate('asset',r,p)
    def test_link(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);r=self.fixture(p,'game');f=p/r['stages'][0]['evidence'][0]['path'];t=p/'target';f.rename(t)
            try:f.symlink_to(t)
            except (OSError,NotImplementedError):self.skipTest('symlink unavailable')
            with self.assertRaises(ValueError):g.gate('game',r,p)

if __name__=='__main__': unittest.main(verbosity=2)

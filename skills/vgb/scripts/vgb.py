#!/usr/bin/env python3
"""VGB core utilities (stdlib only): doctor, audit, verify, install, evaluate.
No network, no dependency installation, no secret reads. Paths resolve from this file."""
import argparse
import hashlib
import json
import math
import os
import platform
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = 'vgb'
MANIFEST = 'MANIFEST.sha256.json'
# Mutable payloads have their own integrity checks (asset-engine.py validate).
MUTABLE_DIRS = {'assets/biblioteca-3d', 'catalog/thumbnails', 'catalog/logs', 'tests/__pycache__'}
MUTABLE_FILES = {'catalog/asset-index.sqlite', 'catalog/asset-index.json', 'catalog/asset-index.json.tmp', 'licenses/license-evidence.local.json', '.vgb-install.json', '.vgb-release-manifest.json'}
WEIGHTS = dict(functional=.35, robustness=.25, experience=.20, security=.15, efficiency=.05)


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def file_set(root):
    # Core distribution and mutable asset payloads have independent manifests.
    # Prune payload trees before walking: an asset search must not hash gigabytes.
    result = {}
    for here, dirs, files in os.walk(root, followlinks=False):
        parent = Path(here)
        for name in list(dirs):
            p = parent / name
            rel = p.relative_to(root)
            if p.is_symlink() or getattr(p.lstat(), 'st_file_attributes', 0) & 0x400:
                raise ValueError(f'Symlink/reparse point prohibited: {rel}')
            if rel.as_posix() in MUTABLE_DIRS or name == '__pycache__' or rel.as_posix() == '.git':
                dirs.remove(name)
        for name in files:
            p = parent / name
            rel = p.relative_to(root)
            if p.is_symlink() or getattr(p.lstat(), 'st_file_attributes', 0) & 0x400:
                raise ValueError(f'Symlink/reparse point prohibited: {rel}')
            if p.suffix == '.pyc' or rel.as_posix() == '.git':
                continue
            if p.is_file() and rel.as_posix() != MANIFEST and rel.as_posix() not in MUTABLE_FILES:
                result[rel.as_posix()] = p
    return result


def verify(root=ROOT):
    root = Path(root).resolve(strict=True)
    mp = root / MANIFEST
    if mp.is_symlink():
        raise ValueError('Symlink manifest prohibited')
    manifest = json.loads(mp.read_text(encoding='utf-8'))
    if manifest.get('algorithm') != 'sha256' or manifest.get('name') != NAME:
        raise ValueError('Wrong manifest format or skill name')
    expected = manifest['files']
    if not isinstance(expected, dict) or not expected:
        raise ValueError('Empty/invalid file inventory')
    actual = file_set(root)
    missing, extra = sorted(set(expected)-set(actual)), sorted(set(actual)-set(expected))
    changed = [k for k in sorted(set(expected)&set(actual)) if digest(actual[k]) != expected[k]]
    required = {'SKILL.md','README.md','scripts/vgb.py','scripts/selftest.py','scripts/asset-engine.py','scripts/vgb_catalog.py','scripts/vgb_formats.py','references/asset-library.md','references/engine-import.md','references/sources.json'}
    if not required <= actual.keys():
        raise ValueError('Required files missing')
    skill = actual['SKILL.md'].read_text(encoding='utf-8')
    if not re.match(r'\A---\s*\nname: vgb\s*\ndescription: .+?\n(?:[a-z-]+: .+?\n)*---\s*\n', skill, re.S):
        raise ValueError('Invalid SKILL.md frontmatter')
    for name in re.findall(r'`((?:references|scripts)/[^`\s]+)`', skill):
        if name not in actual:
            raise ValueError(f'Unresolved reference: {name}')
    if missing or extra or changed:
        raise ValueError(json.dumps(dict(missing=missing,extra=extra,changed=changed)))
    return dict(status='PASS',files=len(actual),scope='core file integrity and entrypoint; the 3D library is verified separately with asset-engine.py validate; not authenticity or runtime validation')


def write_manifest(root=ROOT):
    """Regenerate the core manifest after a deliberate change (never to mask corruption)."""
    root = Path(root).resolve(strict=True)
    files = {k: digest(v) for k, v in sorted(file_set(root).items())}
    (root / MANIFEST).write_text(json.dumps(dict(name=NAME, algorithm='sha256', files=files), indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    return dict(status='WRITTEN', files=len(files))


def workspace(path):
    p = Path(path).expanduser().resolve(strict=True)
    if not p.is_dir():
        raise ValueError('Workspace must be an existing directory')
    return p


def doctor(path):
    p = workspace(path)
    d = shutil.disk_usage(p)
    tools = {t: bool(shutil.which(t)) for t in ['git','gh','python','py','node','npm','ffmpeg','ffprobe','blender','godot','assimp','FBX2glTF','UnrealEditor','Unity','winget','cl','makensis','ISCC','claude']}
    return dict(status='OBSERVED',host=dict(system=platform.system(),machine=platform.machine(),python=platform.python_version(),cpu_threads=os.cpu_count()),workspace=str(p),free_bytes=d.free,tools_on_path=tools,project_markers=[x for x in ['.git','CLAUDE.md','.claude','AGENTS.md','package.json','pyproject.toml','Cargo.toml','go.mod','project.godot','ProjectSettings','default.project.json'] if (p/x).exists()],notes=['PATH detection does not prove working installation or compatibility','Host is not necessarily target hardware','No GPU/VRAM or actual performance measured','Local output: review before sharing'])


def run_git(repo, args):
    cmd = ['git','-c','core.hooksPath='+os.devnull,'-c','core.fsmonitor=false','-C',str(repo),*args]
    cp = subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=40,check=False)
    if cp.returncode:
        raise ValueError(f'Git inspection failed ({cp.returncode}); check repository/access locally')
    return cp.stdout


def audit(path):
    p = workspace(path)
    # Only read tracked metadata and selected documentation hashes; do not execute project code.
    top = Path(os.fsdecode(run_git(p,['rev-parse','--show-toplevel']).strip())).resolve()
    if top != p:
        raise ValueError('Specify the repository root, not a child directory')
    sha = run_git(p,['rev-parse','HEAD']).decode('ascii').strip()
    paths = [os.fsdecode(x) for x in run_git(p,['ls-files','-z']).split(b'\0') if x]
    selected, manifests, scripts, skipped = [], [], [], []
    for rel in sorted(set(paths)):
        q = p / rel
        # Reject symlink traversal, including symlink parent directories.
        if any(a.is_symlink() for a in [q,*q.parents] if a != p and p in a.parents):
            skipped.append(dict(path=rel,reason='symlink')); continue
        try:
            q.resolve().relative_to(p)
        except ValueError:
            skipped.append(dict(path=rel,reason='outside root')); continue
        n=q.name.lower()
        if n in ('package.json','package-lock.json','pnpm-lock.yaml','yarn.lock','pyproject.toml','requirements.txt','cargo.toml','go.mod','dockerfile'):
            manifests.append(rel)
        if q.suffix.lower() in ('.py','.sh','.ps1','.bat','.cmd','.js','.mjs','.ts') or rel.startswith('.github/workflows/'):
            scripts.append(rel)
        if n in ('skill.md','agents.md','readme.md','claude.md') or n.startswith(('license','licence','notice','copying')):
            if q.is_file() and q.stat().st_size <= 10*1024*1024:
                selected.append(dict(path=rel,sha256=digest(q),size=q.stat().st_size))
            else:
                skipped.append(dict(path=rel,reason='not regular file or exceeds 10 MiB'))
    # Avoid git status: refreshing the index can invoke configured filters.
    return dict(status='INVENTORY_ONLY',commit=sha,worktree_status='NOT_CHECKED',tracked_files=len(set(paths)),documents=selected,manifests=manifests,scripts_and_workflows=scripts,skipped=skipped,notes=['Hashes describe current worktree bytes, not necessarily HEAD','No license interpretation, secret scan, dependency audit, or execution performed','Review filenames before sharing'])


def install(path,apply=False,source=ROOT,with_library=False):
    p=workspace(path)
    source=Path(source).resolve(strict=True)
    verify(source)
    for d in (p/'.claude',p/'.claude/skills'):
        if d.is_symlink() or (d.exists() and not d.is_dir()):
            raise ValueError(f'Unsafe destination component: {d.name}')
    dest=p/'.claude/skills'/NAME
    if dest.exists() or dest.is_symlink():
        raise ValueError('Destination already exists; refusing overwrite. Use staging and approved backup/upgrade.')
    if p==source or source in p.parents:
        raise ValueError('Cannot install skill into its own source tree')
    if not apply:
        return dict(status='PLAN_ONLY',destination=str(dest),changes=False)
    dest.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.vgb-stage-',dir=dest.parent) as tmp:
        stage=Path(tmp)/NAME
        stage.mkdir()
        for rel, src in file_set(source).items():
            out = stage / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, out)
        shutil.copy2(source / MANIFEST, stage / MANIFEST)
        if with_library:
            for rel in ('assets/biblioteca-3d',):
                if (source/rel).is_dir():
                    shutil.copytree(source/rel, stage/rel)
            for rel in ('catalog/asset-index.sqlite','catalog/asset-index.json'):
                if (source/rel).is_file():
                    shutil.copy2(source/rel, stage/rel)
        verify(stage)
        if dest.exists() or dest.is_symlink():
            raise ValueError('Destination appeared during staging; refused overwrite')
        stage.rename(dest)
    verify(dest)
    return dict(status='INSTALLED_FILES',destination=str(dest),runtime_discovery='NOT_RUN; confirm /vgb in a new Claude Code session', asset_payloads='COPIED' if with_library else 'NOT_COPIED; use installers/install.* or --with-library')


def evaluate(data):
    runs=data.get('runs')
    if not isinstance(runs,list) or not runs:
        raise ValueError('Expected non-empty runs array')
    pairs={}; counts={s:0 for s in ('PASS','FAIL','BLOCKED','NOT_RUN')}; critical=[]
    for r in runs:
        if not isinstance(r,dict): raise ValueError('Run must be object')
        case,rep,arm,status=r.get('case_id'),r.get('repeat'),r.get('arm'),r.get('status')
        if not isinstance(case,str) or not case.strip() or type(rep) is not int or rep<1 or arm not in ('A','B') or status not in counts:
            raise ValueError('Invalid case_id, repeat, arm or status')
        key=(case,rep); pair=pairs.setdefault(key,{})
        if arm in pair: raise ValueError(f'Duplicate run: {key}, {arm}')
        counts[status]+=1
        if type(r.get('critical_failure')) is not bool: raise ValueError('critical_failure must be boolean')
        if r.get('critical_failure'): critical.append(dict(case_id=case,repeat=rep,arm=arm))
        score=None
        if status in ('PASS','FAIL'):
            s=r.get('scores'); evidence=r.get('evidence')
            if not isinstance(s,dict) or set(s)!=set(WEIGHTS) or not isinstance(evidence,list) or not evidence or any(not isinstance(x,str) or not x.strip() for x in evidence):
                raise ValueError('Scored runs require five scores and evidence references')
            for v in s.values():
                if type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=100:
                    raise ValueError('Scores must be finite numbers between 0 and 100')
            score=sum(s[k]*w for k,w in WEIGHTS.items())
        pair[arm]=dict(status=status,score=score)
    compared=[]; incomplete=[]
    for (case,rep),pair in sorted(pairs.items()):
        if set(pair)=={'A','B'} and all(x['score'] is not None for x in pair.values()):
            a,b=pair['A']['score'],pair['B']['score']
            compared.append(dict(case_id=case,repeat=rep,A=round(a,4),B=round(b,4),delta_points=round(b-a,4)))
        else: incomplete.append(dict(case_id=case,repeat=rep,arms={k:v['status'] for k,v in pair.items()}))
    delta=[x['delta_points'] for x in compared]
    return dict(status='COMPUTED_FROM_INPUT_NOT_INDEPENDENTLY_VERIFIED',run_counts=counts,paired=len(delta),incomplete_pairs=incomplete,mean_delta_points=round(statistics.mean(delta),4) if delta else None,median_delta_points=round(statistics.median(delta),4) if delta else None,stdev_delta_points=round(statistics.stdev(delta),4) if len(delta)>1 else None,regressions=[x for x in compared if x['delta_points']<0],critical_failures=critical,pairs=compared,notes=['No evidence authenticity validation; no intelligence percentage claim','Critical failure in arm B blocks promotion; incomplete pairs require investigation','Report actual environment and sample limitations'])


def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='command',required=True)
    for cmd,flag in [('doctor','--workspace'),('audit','--repo'),('install','--workspace'),('evaluate','--input')]:
        q=sub.add_parser(cmd); q.add_argument(flag,required=True)
        if cmd=='install': q.add_argument('--apply',action='store_true'); q.add_argument('--with-library',action='store_true')
    sub.add_parser('verify'); sub.add_parser('write-manifest')
    a=p.parse_args()
    try:
        if a.command=='verify': result=verify()
        elif a.command=='write-manifest': result=write_manifest()
        elif a.command=='doctor': result=doctor(a.workspace)
        elif a.command=='audit': result=audit(a.repo)
        elif a.command=='install': result=install(a.workspace,a.apply,with_library=a.with_library)
        else: result=evaluate(json.loads(Path(a.input).read_text(encoding='utf-8')))
        print(json.dumps(result,ensure_ascii=False,indent=2)); return 0
    except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError) as exc:
        print(json.dumps(dict(status='ERROR',error=str(exc)),ensure_ascii=False),file=sys.stderr); return 2

if __name__=='__main__':
    sys.exit(main())

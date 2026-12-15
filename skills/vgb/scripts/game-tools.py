#!/usr/bin/env python3
"""Original VERO routing hints and evidence bookkeeping; no installs or upstream execution."""
import argparse
import hashlib
import json
import sys
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
ENGINE_SKILLS = {
    'godot': {'core':'godot-nodes-scenes','movement':'godot-2d-movement','physics':'godot-physics','animation':'godot-animation','visual':'godot-3d-essentials','ui':'godot-ui-control','multiplayer':'godot-multiplayer','save':'godot-resources','release':'godot-export','test':'godot-gdscript-headless-testing'},
    'unity': {'core':'unity-csharp-scripting','movement':'unity-input-system','physics':'unity-physics','animation':'unity-animation','ai':'unity-navmesh','save':'unity-scriptableobjects','release':'unity-build-pipeline','test':'unity-csharp-scripting'},
    'unreal': {'core':'unreal-cpp-gameplay','movement':'unreal-enhanced-input','ai':'unreal-behavior-trees','visual':'unreal-niagara','release':'unreal-packaging'},
    'roblox': {'core':'roblox-luau','physics':'roblox-physics','animation':'roblox-characters','ui':'roblox-ui','multiplayer':'roblox-networking','save':'roblox-datastores','economy':'roblox-simulator-economy','test':'roblox-studio-workflow','release':'roblox-studio-workflow'},
    'threejs': {'core':'threejs-scene-setup','visual':'threejs-materials-lighting','assets':'threejs-gltf-loading','animation':'threejs-gltf-loading','test':'web-game-playtest'},
    'phaser': {'core':'phaser-core','physics':'phaser-arcade-physics','test':'web-game-playtest'},
    'pixijs': {'core':'pixijs-rendering','test':'web-game-playtest'},
    'ebitengine': {'core':'ebitengine-game'}, 'bevy': {'core':'bevy-ecs'},
    'pygame': {'core':'pygame-core'}, 'love2d': {'core':'love2d-core'}, 'defold': {'core':'defold-core'},
    'babylonjs': {}, 'html': {'test':'web-game-playtest'}, 'custom': {}, 'unspecified': {},
}
FEATURE_SKILLS = {'movement':'input-systems','physics':'physics-tuning','animation':'game-feel','ai':'game-ai','visual':'game-visuals','assets':'create-game-assets','ui':'game-ui-ux','save':'save-systems','audio':'audio-design','camera':'camera-systems','performance':'performance-optimization','procedural':'procedural-gen','dialogue':'dialogue-systems','level':'level-design','shader':'shader-programming'}
GENRES = {'platformer','roguelike','rpg','fps-shooter','tower-defense','card-game','visual-novel','survival-crafting','puzzle'}
FEATURES = set(FEATURE_SKILLS) | {'core','multiplayer','economy','test','release','full-game','prototype','jam'}
# Require tangible local artifacts; these names describe evidence, not test validity.
PROFILES = {
    'asset': [('blockout',{'report','visual'}),('structure',{'report','visual'}),('form',{'report','visual'}),('material',{'report','visual'}),('surface',{'report','visual'}),('lighting',{'report','visual'}),('interaction',{'report','runtime'}),('optimization',{'report','runtime','visual'})],
    'multiplayer': [('contract',{'report'}),('simulation',{'report','test'}),('real-clients',{'test','runtime'}),('impairment',{'test','runtime'}),('regression',{'test','report'}),('packaged-session',{'test','runtime'})],
    'game': [('brief',{'report'}),('playable',{'runtime'}),('rules',{'test','runtime'}),('visual',{'visual','runtime'}),('performance',{'report','runtime'}),('packaged',{'test','runtime','report'})],
}


def route(engine, feature, genre=None):
    if engine not in ENGINE_SKILLS or feature not in FEATURES or (genre is not None and genre not in GENRES):
        raise ValueError('Unsupported explicit engine/feature/genre; inspect project instead of guessing')
    native = ENGINE_SKILLS[engine]
    selected = []
    def add(name):
        if name and name not in selected:
            selected.append(name)
    if feature in ('full-game','prototype','jam'):
        add({'full-game':'game-loop','prototype':'prototype-fast','jam':'game-jam'}[feature]); add(native.get('core'))
    else:
        add(native.get(feature)); add(FEATURE_SKILLS.get(feature))
        if not selected: add(native.get('core'))
    add(genre)
    ref = ['references/game-production.md']
    if engine == 'unreal': ref.append('references/unreal-windows.md')
    if feature in ('assets','visual','animation'): ref.append('references/asset-pipeline.md')
    if feature == 'multiplayer': ref.append('references/multiplayer-coop.md')
    if feature == 'release': ref.append('references/quality-release.md')
    if feature == 'full-game': ref.append('references/games.md')
    catalog = json.loads((ROOT/'references/gamedev-catalog.json').read_text(encoding='utf-8'))
    index = {x['name']:x for x in catalog['skills']}
    return {'status':'HINTS_ONLY','engine':engine,'feature':feature,'genre':genre,'candidate_skills':[index[n] for n in selected], 'references':ref, 'notes':['Explicit inputs only; verify project engine and pinned version first.','Candidates are not installed or individually audited; resolve selected paths in reviewed clone.','Use the smallest relevant subset; no auto-install or execution.','Babylon.js/HTML/custom or missing specialists: consult reviewed engine docs.']}


def evidence_path(root, name):
    # Portable, unambiguous relative paths; reject links and traversal.
    if not isinstance(name,str) or not name or '\\' in name or ':' in name or '\x00' in name:
        raise ValueError('Evidence path must be a relative POSIX path')
    if any(x in ('','.','..') for x in name.split('/')):
        raise ValueError('Unsafe evidence path')
    rel=PurePosixPath(name)
    if rel.is_absolute(): raise ValueError('Absolute evidence path')
    p=root
    for part in rel.parts:
        p=p/part
        if p.is_symlink(): raise ValueError('Symlink evidence prohibited')
    p.resolve(strict=True).relative_to(root)
    if not p.is_file() or p.stat().st_size==0: raise ValueError('Evidence missing, empty or not a file')
    return p


def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest()


def gate(profile, record, workspace):
    root=Path(workspace).resolve(strict=True)
    if not root.is_dir(): raise ValueError('Workspace is not a directory')
    if profile not in PROFILES: raise ValueError('Unknown profile')
    if record.get('profile')!=profile or not isinstance(record.get('stages'),list): raise ValueError('Wrong profile or missing stages')
    if not isinstance(record.get('subject'),str) or not record['subject'].strip(): raise ValueError('Subject required')
    if not isinstance(record.get('revision'),str) or not record['revision'].strip(): raise ValueError('Revision required')
    stages=record['stages']; definition=PROFILES[profile]
    if len(stages)>len(definition): raise ValueError('Too many stages')
    blocked=False; results=[]; count=0
    for i,(name,required) in enumerate(definition):
        if i>=len(stages): results.append({'stage':name,'status':'NOT_RUN'});blocked=True;continue
        s=stages[i]
        if not isinstance(s,dict) or s.get('stage')!=name: raise ValueError('Stages missing, duplicated or out of order')
        status=s.get('status')
        if status not in ('PASS','FAIL','BLOCKED','NOT_RUN'): raise ValueError('Bad stage status')
        if status=='PASS' and blocked: raise ValueError('Cannot approve a stage after failed, blocked or unrun stage')
        reason=s.get('reason')
        if not isinstance(reason,str) or not reason.strip(): raise ValueError('Stage decision requires rationale')
        ev=s.get('evidence',[])
        if not isinstance(ev,list): raise ValueError('Evidence must be array')
        kinds=set();seen=set()
        for a in ev:
            if not isinstance(a,dict) or a.get('kind') not in ('report','visual','runtime','test'): raise ValueError('Invalid evidence kind')
            p=evidence_path(root,a.get('path'))
            if a['path'] in seen: raise ValueError('Duplicate evidence within stage')
            seen.add(a['path']);kinds.add(a['kind'])
            if digest(p)!=a.get('sha256'): raise ValueError('Evidence hash mismatch: '+a['path'])
            count+=1
        if status=='PASS' and not required<=kinds: raise ValueError('Required evidence kinds missing: '+str(sorted(required-kinds)))
        if status!='PASS': blocked=True
        results.append({'stage':name,'status':status,'evidence_count':len(ev)})
    return {'status':'RECORD_COMPLETE' if not blocked else 'RECORD_INCOMPLETE','profile':profile,'revision':record['revision'],'stages':results,'evidence_hashes_checked':count,'scope':'Bookkeeping only; does not validate artifact contents, truth of reported tests, rendering quality or release readiness.'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    p=sub.add_parser('route');p.add_argument('--engine',choices=sorted(ENGINE_SKILLS),required=True);p.add_argument('--feature',choices=sorted(FEATURES),required=True);p.add_argument('--genre',choices=sorted(GENRES))
    p=sub.add_parser('gate');p.add_argument('--profile',choices=sorted(PROFILES),required=True);p.add_argument('--input',required=True);p.add_argument('--workspace',required=True)
    args=parser.parse_args()
    try:
        if args.command=='route': result=route(args.engine,args.feature,args.genre)
        else: result=gate(args.profile,json.loads(Path(args.input).read_text(encoding='utf-8')),args.workspace)
        print(json.dumps(result,indent=2,ensure_ascii=False))
        return 2 if result['status']=='RECORD_INCOMPLETE' else 0
    except (ValueError,OSError,TypeError,KeyError,AttributeError) as e:
        print(json.dumps({'status':'INVALID','error':str(e)}),file=sys.stderr);return 1

if __name__=='__main__': sys.exit(main())

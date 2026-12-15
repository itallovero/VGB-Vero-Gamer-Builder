# 🏎️ 3D racing · Corrida 3D — Three.js

**Prompt (EN)**

> Build a 3D arcade racing game in Three.js with 3 AI opponents, laps, a timer and a minimap.

**Prompt (PT-BR)**

> Crie um jogo de corrida arcade 3D em Three.js com 3 oponentes, voltas, cronômetro e minimapa.

## Asset plan — [`roles.json`](roles.json)

```bash
python <skill>/scripts/asset-engine.py select --plan examples/02-racing/roles.json --engine threejs --redistributable
python <skill>/scripts/asset-engine.py import <ids...> --project . --engine threejs --dry-run   # review first
python <skill>/scripts/asset-engine.py import <ids...> --project . --engine threejs
```

`<skill>` is `~/.claude/skills/vgb` (global) or `.claude/skills/vgb` (project scope).

## Picks verified against the public catalog (v1.0.0)

Top result per role from `select` on the published `vgb-catalog-public.zip`. IDs are not listed because they
depend on your local index; VGB reports what it finds in *your* installed catalog.

| Role | Top pick | Format | Tris | Rig | License | Source/pack |
|---|---|---|---:|---|---|---|
| `player_car` | Race | `glb` | 1,952 | no | CC0-1.0 | kenney/car-kit |
| `kart` | Go kart | `glb` | 3,828 | no | CC-BY-3.0 | poly-pizza/racing-kit |
| `track` | Race Track | `glb` | 3,466 | no | CC-BY-3.0 | poly-pizza/racing-kit |
| `track_props` | Cone | `glb` | 172 | no | CC0-1.0 | kenney/car-kit |

## What VGB delivers

Fixed-step physics, lap counter & timer, waypoint AI racers, minimap, playtest checklist. The import writes `vgb-manifest.json` and `VGB-CREDITS.md` (with the CC BY attributions, when any) into the project.

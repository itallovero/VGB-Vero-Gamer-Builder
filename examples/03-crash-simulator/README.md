# 💥 Crash simulator · Simulador de colisões — Babylon.js

**Prompt (EN)**

> Make a car crash simulator in Babylon.js: drive into barriers, see damage feedback and a slow-motion replay.

**Prompt (PT-BR)**

> Crie um simulador de colisões de carros em Babylon.js: bater em barreiras, ver feedback de dano e replay em câmera lenta.

## Asset plan — [`roles.json`](roles.json)

```bash
python <skill>/scripts/asset-engine.py select --plan examples/03-crash-simulator/roles.json --engine babylonjs --redistributable
python <skill>/scripts/asset-engine.py import <ids...> --project . --engine babylonjs --dry-run   # review first
python <skill>/scripts/asset-engine.py import <ids...> --project . --engine babylonjs
```

`<skill>` is `~/.claude/skills/vgb` (global) or `.claude/skills/vgb` (project scope).

## Picks verified against the public catalog (v1.0.0)

Top result per role from `select` on the published `vgb-catalog-public.zip`. IDs are not listed because they
depend on your local index; VGB reports what it finds in *your* installed catalog.

| Role | Top pick | Format | Tris | Rig | License | Source/pack |
|---|---|---|---:|---|---|---|
| `vehicle` | Sedan | `glb` | 2,032 | no | CC0-1.0 | kenney/car-kit |
| `truck` | Truck | `glb` | 2,082 | no | CC0-1.0 | kenney/car-kit |
| `obstacles` | Barrier Red | `glb` | 28 | no | CC0-1.0 | kenney/racing-kit |
| `street` | Road Bump | `glb` | 94 | no | CC0-1.0 | kenney/racing-kit |

## What VGB delivers

Rigid-body physics, impact/damage feedback, slow-mo replay, multiple cameras. The import writes `vgb-manifest.json` and `VGB-CREDITS.md` (with the CC BY attributions, when any) into the project.

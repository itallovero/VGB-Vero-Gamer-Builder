# 🗺️ Open world · Mundo aberto — Three.js

**Prompt (EN)**

> Create a small open-world city in Three.js where you can walk, enter cars and see NPCs, with chunk streaming.

**Prompt (PT-BR)**

> Crie uma pequena cidade de mundo aberto em Three.js onde dá para andar, entrar em carros e ver NPCs, com carregamento por chunks.

## Asset plan — [`roles.json`](roles.json)

```bash
python <skill>/scripts/asset-engine.py select --plan examples/07-open-world/roles.json --engine threejs --redistributable
python <skill>/scripts/asset-engine.py import <ids...> --project . --engine threejs --dry-run   # review first
python <skill>/scripts/asset-engine.py import <ids...> --project . --engine threejs
```

`<skill>` is `~/.claude/skills/vgb` (global) or `.claude/skills/vgb` (project scope).

## Picks verified against the public catalog (v1.0.0)

Top result per role from `select` on the published `vgb-catalog-public.zip`. IDs are not listed because they
depend on your local index; VGB reports what it finds in *your* installed catalog.

| Role | Top pick | Format | Tris | Rig | License | Source/pack |
|---|---|---|---:|---|---|---|
| `city` | Building Large 2 | `gltf` | 45,122 | no | CC0-1.0 | quaternius/downtown-city-megakit |
| `streets` | Road Straight | `gltf` | 58 | no | CC0-1.0 | kaykit/city-builder-bits |
| `cars` | Taxi | `glb` | 2,072 | no | CC0-1.0 | kenney/car-kit |
| `npc` | Rogue | `glb` | 7,562 | yes | CC0-1.0 | kaykit/adventurers |

## What VGB delivers

Chunk streaming, drivable cars, NPC wander, LOD. The import writes `vgb-manifest.json` and `VGB-CREDITS.md` (with the CC BY attributions, when any) into the project.

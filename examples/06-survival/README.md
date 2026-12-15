# 🌲 Survival · Sobrevivência — Godot 4

**Prompt (EN)**

> Make a survival game in Godot 4: gather wood and stone, craft tools, keep a campfire alive through the night.

**Prompt (PT-BR)**

> Crie um jogo de sobrevivência no Godot 4: coletar madeira e pedra, fabricar ferramentas e manter a fogueira acesa durante a noite.

## Asset plan — [`roles.json`](roles.json)

```bash
python <skill>/scripts/asset-engine.py select --plan examples/06-survival/roles.json --engine godot --redistributable
python <skill>/scripts/asset-engine.py import <ids...> --project . --engine godot --dry-run   # review first
python <skill>/scripts/asset-engine.py import <ids...> --project . --engine godot
```

`<skill>` is `~/.claude/skills/vgb` (global) or `.claude/skills/vgb` (project scope).

## Picks verified against the public catalog (v1.0.0)

Top result per role from `select` on the published `vgb-catalog-public.zip`. IDs are not listed because they
depend on your local index; VGB reports what it finds in *your* installed catalog.

| Role | Top pick | Format | Tris | Rig | License | Source/pack |
|---|---|---|---:|---|---|---|
| `trees` | Tree | `gltf` | 584 | no | CC0-1.0 | kaykit/block-bits |
| `rocks` | Rock A | `gltf` | 30 | no | CC0-1.0 | kaykit/space-base-bits |
| `tools` | Axe A | `gltf` | 1,206 | no | CC0-1.0 | kaykit/fantasy-weapons-bits |
| `camp` | Tent | `glb` | 86 | no | CC0-1.0 | kenney/racing-kit |

## What VGB delivers

Day/night cycle, gathering, crafting recipes, hunger/warmth. The import writes `vgb-manifest.json` and `VGB-CREDITS.md` (with the CC BY attributions, when any) into the project.

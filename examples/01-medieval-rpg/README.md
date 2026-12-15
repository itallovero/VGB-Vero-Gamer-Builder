# 🏰 Medieval RPG · RPG medieval — Godot 4

**Prompt (EN)**

> Make a third-person medieval RPG in Godot 4: a knight explores a village, fights skeletons and loots chests. Use VGB's library.

**Prompt (PT-BR)**

> Crie um RPG medieval em terceira pessoa no Godot 4: um cavaleiro explora uma vila, luta contra esqueletos e saqueia baús. Use a biblioteca da VGB.

## Asset plan — [`roles.json`](roles.json)

```bash
python <skill>/scripts/asset-engine.py select --plan examples/01-medieval-rpg/roles.json --engine godot --redistributable
python <skill>/scripts/asset-engine.py import <ids...> --project . --engine godot --dry-run   # review first
python <skill>/scripts/asset-engine.py import <ids...> --project . --engine godot
```

`<skill>` is `~/.claude/skills/vgb` (global) or `.claude/skills/vgb` (project scope).

## Picks verified against the public catalog (v1.0.0)

Top result per role from `select` on the published `vgb-catalog-public.zip`. IDs are not listed because they
depend on your local index; VGB reports what it finds in *your* installed catalog.

| Role | Top pick | Format | Tris | Rig | License | Source/pack |
|---|---|---|---:|---|---|---|
| `hero` | Knight | `glb` | 5,800 | yes | CC0-1.0 | kaykit/adventurers |
| `enemy` | Skeleton Warrior | `glb` | 5,934 | yes | CC0-1.0 | kaykit/skeletons |
| `village` | House | `glb` | 1,666 | no | CC0-1.0 | kaykit/medieval-builder-pack |
| `props` | Barrel | `glb` | 788 | no | CC0-1.0 | kaykit/dungeon |

## What VGB delivers

Third-person controller, enemy AI states (idle/chase/attack), inventory, save/load, VGB-CREDITS.md. The import writes `vgb-manifest.json` and `VGB-CREDITS.md` (with the CC BY attributions, when any) into the project.

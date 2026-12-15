# 🥊 Fighting · Luta — Unity

**Prompt (EN)**

> Create a 1v1 3D fighting game in Unity with combos, rounds and health bars.

**Prompt (PT-BR)**

> Crie um jogo de luta 3D 1x1 no Unity com combos, rounds e barras de vida.

## Asset plan — [`roles.json`](roles.json)

```bash
python <skill>/scripts/asset-engine.py select --plan examples/04-fighting/roles.json --engine unity --redistributable
python <skill>/scripts/asset-engine.py import <ids...> --project . --engine unity --dry-run   # review first
python <skill>/scripts/asset-engine.py import <ids...> --project . --engine unity
```

`<skill>` is `~/.claude/skills/vgb` (global) or `.claude/skills/vgb` (project scope).

## Picks verified against the public catalog (v1.0.0)

Top result per role from `select` on the published `vgb-catalog-public.zip`. IDs are not listed because they
depend on your local index; VGB reports what it finds in *your* installed catalog.

| Role | Top pick | Format | Tris | Rig | License | Source/pack |
|---|---|---|---:|---|---|---|
| `fighter_a` | Barbarian | `fbx` | 7,123 | yes | CC0-1.0 | kaykit/adventurers |
| `fighter_b` | Rogue | `fbx` | 7,562 | yes | CC0-1.0 | kaykit/adventurers |
| `moves` | Rig Large Combat Melee | `fbx` | 9,148 | yes | CC0-1.0 | kaykit/character-animations |
| `arena` | Floor Tile Grate | `fbx` | 142 | no | CC0-1.0 | kaykit/dungeon-pack |

## What VGB delivers

Hitboxes/hurtboxes, input buffer & combos, rounds, health UI. The import writes `vgb-manifest.json` and `VGB-CREDITS.md` (with the CC BY attributions, when any) into the project.

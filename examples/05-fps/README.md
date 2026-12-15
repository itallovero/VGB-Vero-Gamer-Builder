# 🔫 FPS · FPS — Unreal Engine 5

**Prompt (EN)**

> Build a wave-survival FPS in Unreal Engine 5 inside a dungeon, with weapon pickups and a scoreboard.

**Prompt (PT-BR)**

> Crie um FPS de sobrevivência por ondas no Unreal Engine 5 dentro de uma masmorra, com armas coletáveis e placar.

## Asset plan — [`roles.json`](roles.json)

```bash
python <skill>/scripts/asset-engine.py select --plan examples/05-fps/roles.json --engine unreal --redistributable
python <skill>/scripts/asset-engine.py import <ids...> --project . --engine unreal --dry-run   # review first
python <skill>/scripts/asset-engine.py import <ids...> --project . --engine unreal
```

`<skill>` is `~/.claude/skills/vgb` (global) or `.claude/skills/vgb` (project scope).

## Picks verified against the public catalog (v1.0.0)

Top result per role from `select` on the published `vgb-catalog-public.zip`. IDs are not listed because they
depend on your local index; VGB reports what it finds in *your* installed catalog.

| Role | Top pick | Format | Tris | Rig | License | Source/pack |
|---|---|---|---:|---|---|---|
| `weapons` | Crossbow Rare | `fbx` | 528 | no | CC0-1.0 | kaykit/dungeon |
| `melee` | Sword A | `fbx` | 292 | no | CC0-1.0 | kaykit/fantasy-weapons-bits |
| `level` | Wall | `fbx` | 5,760 | no | CC0-1.0 | kaykit/dungeon |
| `enemies` | Skeleton Mage | `fbx` | 4,588 | yes | CC0-1.0 | kaykit/skeletons |

## What VGB delivers

Weapon pickups, wave spawner, scoreboard, Unreal import notes (scale/axis). The import writes `vgb-manifest.json` and `VGB-CREDITS.md` (with the CC BY attributions, when any) into the project.

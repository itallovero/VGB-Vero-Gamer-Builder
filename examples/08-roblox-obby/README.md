# 🧱 Roblox obby · Obby no Roblox — Roblox Studio

**Prompt (EN)**

> Build a Roblox obby with moving platforms, checkpoints, coins and a leaderboard.

**Prompt (PT-BR)**

> Crie um obby no Roblox com plataformas móveis, checkpoints, moedas e placar.

## Asset plan — [`roles.json`](roles.json)

```bash
python <skill>/scripts/asset-engine.py select --plan examples/08-roblox-obby/roles.json --engine roblox --redistributable
python <skill>/scripts/asset-engine.py import <ids...> --project . --engine roblox --dry-run   # review first
python <skill>/scripts/asset-engine.py import <ids...> --project . --engine roblox
```

`<skill>` is `~/.claude/skills/vgb` (global) or `.claude/skills/vgb` (project scope).

## Picks verified against the public catalog (v1.0.0)

Top result per role from `select` on the published `vgb-catalog-public.zip`. IDs are not listed because they
depend on your local index; VGB reports what it finds in *your* installed catalog.

| Role | Top pick | Format | Tris | Rig | License | Source/pack |
|---|---|---|---:|---|---|---|
| `platforms` | Platform 1x1x1 Blue | `fbx` | 84 | no | CC0-1.0 | kaykit/platformer |
| `collectibles` | Star | `fbx` | 420 | no | CC0-1.0 | kaykit/mini-game-variety-pack |
| `hazards` | Tile Spikes | `fbx` | 388 | no | CC0-1.0 | kaykit/dungeon |
| `decor` | Flag A Blue | `fbx` | 502 | no | CC0-1.0 | kaykit/platformer |

## What VGB delivers

Luau checkpoints, moving platforms (TweenService), coins, leaderstats. The import writes `vgb-manifest.json` and `VGB-CREDITS.md` (with the CC BY attributions, when any) into the project.

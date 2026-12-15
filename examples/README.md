# Examples · Exemplos

Each example folder has the prompt (EN/PT-BR), a `roles.json` asset plan, the top picks verified against the public catalog v1.0.0, and what VGB delivers.
Asset names below are **search intents**, not guaranteed IDs — VGB reports what it actually finds in your installed catalog.

> Cada exemplo mostra o prompt, as buscas que a VGB faz na biblioteca, o que importa e o que entrega. Os nomes são
> intenções de busca, não IDs garantidos: a VGB informa o que realmente encontrou no catálogo instalado.

| # | Game | Engine | Library queries (examples) | Delivery |
|---|---|---|---|---|
| 1 | [🏰 Medieval RPG](01-medieval-rpg/) | Godot 4 | `select --plan roles.json --engine godot` with roles *hero (rigged, animated)*, *skeleton enemy*, *village buildings*, *props (chest, barrel)* | third-person controller, AI states, inventory, save, credits |
| 2 | [🏎️ 3D racing](02-racing/) | Three.js | `search "race car" --engine threejs --max-tris 8000`, `search "race track"` | fixed-step physics, laps & timer, AI racers, minimap, playtest |
| 3 | [💥 Crash simulator](03-crash-simulator/) | Babylon.js | `search "car" --format glb`, `search "barrier"`, `search "city road"` | rigid-body physics, damage feedback, slow-mo replay, cameras |
| 4 | [🥊 Fighting](04-fighting/) | Unity | `search "knight" --rigged --animated`, `search "arena"` | hitboxes/hurtboxes, combos, rounds, health UI |
| 5 | [🔫 FPS](05-fps/) | Unreal 5 | `search "weapon" --category armas`, `search "dungeon"`, `search "skeleton" --rigged` | weapon pickups, wave spawner, scoreboard |
| 6 | [🌲 Survival](06-survival/) | Godot 4 | `search "tree"`, `search "rock"`, `search "axe"`, `search "campfire"` | day/night, gathering, crafting, hunger |
| 7 | [🗺️ Open world](07-open-world/) | Three.js | `select --need "downtown buildings"`, `search "car"`, `search "character" --animated` | chunk streaming, drivable cars, NPCs, LOD |
| 8 | [🧱 Roblox obby](08-roblox-obby/) | Roblox Studio | `search "platform" --format fbx`, `search "coin"` | Luau checkpoints, moving platforms, leaderboard |

## What a role plan looks like

```json
[
  {"role": "hero",    "query": "knight",          "rigged": true, "animated": true},
  {"role": "enemy",   "query": "skeleton warrior", "rigged": true},
  {"role": "village", "query": "medieval house",   "category": "construcoes"},
  {"role": "props",   "query": "barrel chest crate", "max_tris": 3000}
]
```

```bash
python <skill>/scripts/asset-engine.py select --plan roles.json --engine godot
python <skill>/scripts/asset-engine.py import <ids...> --project . --engine godot --dry-run   # review the plan
python <skill>/scripts/asset-engine.py import <ids...> --project . --engine godot
```

The import keeps relative paths (so `.gltf → .bin → textures` and `.obj → .mtl → textures` keep working), skips identical
files, refuses to overwrite different ones, and writes `vgb-manifest.json` + `VGB-CREDITS.md` into the project.
Then VGB follows `skills/vgb/references/engine-import.md` for the engine-specific steps (scale, axis, materials, rig).

All examples use only the public (CC0 / CC-BY) edition of the library (`--redistributable`). `tests/test_examples.py` validates every `roles.json`.

# Third-party licenses · Licenças de terceiros

The MIT license of this repository applies **only** to VGB's own code and documentation.
The 3D assets distributed in GitHub Releases (`vgb-assets-part-*.zip`) keep **their own licenses**, recorded per file
with evidence in [`skills/vgb/licenses/license-evidence.json`](skills/vgb/licenses/license-evidence.json)
and summarised in [`skills/vgb/licenses/RELATORIO-LICENCAS.md`](skills/vgb/licenses/RELATORIO-LICENCAS.md).

> A licença MIT deste repositório vale **somente** para o código e a documentação da VGB. Os assets 3D mantêm suas próprias licenças.

## Public edition · Edição pública

| License | Redistribution | Files (v1.0.0 build) | Evidence types |
|---|---|---:|---|
| [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) | ✅ yes, no attribution required | 20,124 | license file in the pack, official model page, Git blob identity in a CC0 repository |
| [CC-BY-3.0](https://creativecommons.org/licenses/by/3.0/) | ✅ yes, **attribution required** | 11 | official model page |
| VGB collection metadata | ✅ yes | 3 | collection index |

### CC0-1.0 packs

KayKit (Kay Lousberg): adventurers, animations, block-bits, board-game-bits, character-animations, city-builder-bits, dungeon,
dungeon-pack, fantasy-weapons-bits, forest, furniture-bits, halloween-bits, holiday-bits, medieval-builder-pack, medieval-hexagon,
mini-game-variety-pack, mixed-bag-1, mixed-bag-2, platformer, prototype-bits, resource-bits, restaurant-bits, rpg-tools-bits,
skeleton-pack, skeletons, space-base-bits, spooktober ·
Kenney: car-kit, racing-kit ·
Quaternius: downtown-city-megakit, medieval-village-megakit, modular-character-outfits-fantasy, universal-animation-library ·
Mint: boats, camping, clothing, furniture, kitchen, mitologia ·
OpenSource3DAssets: abm, aero-system, avatar-garden, christmas, medieval-fair, momuspark, towers ·
Poly Pizza: dragon, racing-kit (CC0 items) · Grab3D: grab3d.

### CC-BY-3.0 — required attributions · atribuições exigidas

- Dragon Surveying — Emmett "TawpShelf" Baber — CC BY 3.0 — https://poly.pizza/m/esNK-8cq6mr
- Dragon — Poly by Google — CC BY 3.0 — https://poly.pizza/m/aQ6YU1JK1wC
- Dragon — jeremy — CC BY 3.0 — https://poly.pizza/m/3ZuMS3IRb0C
- Go Kart — Zsky — CC BY 3.0 — https://poly.pizza/m/MkByxZCSMA
- Go kart — Poly by Google — CC BY 3.0 — https://poly.pizza/m/3hkutVs0AAV
- Knights Character Kit — Jacques Fourie — CC BY 3.0 — https://poly.pizza/m/3r2JcOZShpE
- Race Track — MrYeast — CC BY 3.0 — https://poly.pizza/m/ZZ5bnVRH5y
- Red Dragon — Tomek Zamojski — CC BY 3.0 — https://poly.pizza/m/5SgYrV6nhws
- StoneBrook Race Circuit — Lostinside — CC BY 3.0 — https://poly.pizza/m/m8O6mE0anP
- Suit — Quaternius — CC BY 3.0 — https://poly.pizza/m/sOUciDsoVV
- Track Kit — Zsky — CC BY 3.0 — https://poly.pizza/m/V8Mg367aK3

When VGB imports a CC-BY asset into your project it writes these credits to `VGB-CREDITS.md`; keep them in your game's credits.

## Not distributed · Não distribuído

| License | Files | Packs | Reason |
|---|---:|---|---|
| LicenseRef-Quaternius-QAL-1.0 | 69 | quaternius/bestiary-dungeon-monsters-kit, quaternius/characters-fantasy-races | allows use inside games, but not redistribution of the raw files in a public repository |

Assets with unknown or restrictive licenses stay out of the public edition until redistribution is proven
(`tools/package_release.py` only packs files whose catalog entry has `redistributable = 1`).

## Tools referenced (not bundled)

Blender (GPL), assimp (BSD-3-Clause) and FBX2glTF (BSD-3-Clause) are optional converters detected on the user's machine; VGB does not ship or install them.

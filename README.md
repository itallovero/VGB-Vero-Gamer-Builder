<div align="center">

<img src="branding/banner.svg" alt="VGB — Vero Gamer Builder · Build Better Games with AI." width="100%">

<br>

[![CI](https://github.com/itallovero/VGB-Vero-Gamer-Builder/actions/workflows/ci.yml/badge.svg)](https://github.com/itallovero/VGB-Vero-Gamer-Builder/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/itallovero/VGB-Vero-Gamer-Builder?include_prereleases&color=1D4ED8&label=release)](https://github.com/itallovero/VGB-Vero-Gamer-Builder/releases)
[![Downloads](https://img.shields.io/github/downloads/itallovero/VGB-Vero-Gamer-Builder/total?color=2563EB)](https://github.com/itallovero/VGB-Vero-Gamer-Builder/releases)
[![Stars](https://img.shields.io/github/stars/itallovero/VGB-Vero-Gamer-Builder?color=3B82F6)](https://github.com/itallovero/VGB-Vero-Gamer-Builder/stargazers)
[![Issues](https://img.shields.io/github/issues/itallovero/VGB-Vero-Gamer-Builder?color=60A5FA)](https://github.com/itallovero/VGB-Vero-Gamer-Builder/issues)
[![License: MIT](https://img.shields.io/badge/code-MIT-0EA5E9)](LICENSE)
[![Platforms](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-1E40AF)](#-install)
[![Claude Code Skill](https://img.shields.io/badge/Claude%20Code-skill-38BDF8)](https://docs.claude.com/en/docs/claude-code/skills)

**An advanced AI-powered game development skill for Claude Code** — intelligent 3D asset selection,<br>
reusable production workflows, multi-engine support and automated game creation.

[**Install**](#-install) · [**How it works**](#-how-it-works) · [**Prompts**](#-example-prompts) · [**Asset Engine**](#-vgb-asset-engine) · [**Engines**](#-supported-engines) · [**FAQ**](#-troubleshooting) · [**Português 🇧🇷**](README.pt-BR.md)

</div>

---

## ✨ Why VGB

Most AI game prototypes end up as grey cubes and spheres. **VGB** gives Claude Code a game-studio workflow *and* its own searchable 3D library, so the first thing it does is look for a real, licensed model — a knight, a race car, a pine tree — and import it with every texture and dependency into your project.

<table>
<tr>
<td width="33%" valign="top">

### 🎮 Ships playable games
A mandatory 12-step flow: requirements → genre, style and engine → architecture and art direction → assets → mechanics → **real playtests** → fixes → optimisation → documented delivery.

</td>
<td width="33%" valign="top">

### 🧊 Native 3D library
A catalog of ~20k CC0 / CC-BY files (characters, creatures, vehicles, cities, nature, weapons, furniture, animations) searchable in **English and Portuguese**, without loading gigabytes into the model's context.

</td>
<td width="33%" valign="top">

### ⚖️ License-aware
Each file carries its license and the **evidence** for it. Only redistributable assets are published, CC-BY credits are generated automatically (`VGB-CREDITS.md`) and metadata is never invented.

</td>
</tr>
<tr>
<td valign="top">

### 🔌 Multi-engine
Import routes for **Unreal, Unity, Godot, Roblox Studio, Three.js, Babylon.js, Bevy and Defold**. VGB respects the engine you choose and never forces one.

</td>
<td valign="top">

### 🛡️ Safe by design
SHA-256 manifests, zip-slip protection, no executables taken from asset packs, no admin rights, atomic install with automatic backup.

</td>
<td valign="top">

### 🧪 Tested, not assumed
Results are recorded as PASS / FAIL / BLOCKED / NOT_RUN. Engine compatibility is labelled *"by format, not tested"* until a real import proves it.

</td>
</tr>
</table>

---

## 🚀 Install

> **Requirements:** [Claude Code](https://docs.claude.com/en/docs/claude-code/overview) · Python **3.10+** · ~3.5 GB free disk for the full 3D library (about 1 MB for the skill alone). No admin rights needed.

<table>
<tr><th>🪟 Windows (PowerShell)</th><th>🍎 macOS · 🐧 Linux</th></tr>
<tr>
<td>

```powershell
irm https://raw.githubusercontent.com/itallovero/VGB-Vero-Gamer-Builder/main/installers/install.ps1 | iex
```

</td>
<td>

```bash
curl -fsSL https://raw.githubusercontent.com/itallovero/VGB-Vero-Gamer-Builder/main/installers/install.sh | bash
```

</td>
</tr>
</table>

The installer:

1. finds Python and your Claude Code folder (`~/.claude/skills/vgb`, or `%USERPROFILE%\.claude\skills\vgb` on Windows);
2. downloads the skill, checks its **SHA-256 manifest** and installs it atomically, keeping a backup of any previous version;
3. downloads the **3D library** from GitHub Releases (resumable, SHA-256 verified, incremental), extracts it safely and builds the catalog;
4. tells you how to start.

Then open Claude Code in **any** project and type:

```text
/vgb create a 3D racing game in Three.js with a low-poly style
```

…or just describe the game: the skill activates from context.

<details>
<summary><b>Install options: project scope, specific version, offline, skill only</b></summary>

| Goal | Windows | macOS / Linux |
|---|---|---|
| Only for the current project (`.claude/skills/vgb`) | `$env:VGB_SCOPE='project'; irm …/install.ps1 \| iex` | `curl -fsSL …/install.sh \| bash -s -- --scope project` |
| A specific Release | `$env:VGB_TAG='v1.0.0'; irm …/install.ps1 \| iex` | `… \| bash -s -- --tag v1.0.0` |
| Skill without the 3D library | `$env:VGB_CORE_ONLY='1'; irm …/install.ps1 \| iex` | `… \| bash -s -- --core-only` |
| Offline (folder with the Release files) | `.\installers\install.ps1 -Offline $HOME\vgb-release` | `./installers/install.sh --offline ~/vgb-release` |
| From a clone | `.\installers\install.ps1` | `./installers/install.sh` |

</details>

<details>
<summary><b>Manual install (no installer)</b></summary>

1. Download this repository ([ZIP](https://github.com/itallovero/VGB-Vero-Gamer-Builder/archive/refs/heads/main.zip)) and copy the `skills/vgb` folder to `~/.claude/skills/vgb` (Windows: `%USERPROFILE%\.claude\skills\vgb`).
2. Check the skill: `python ~/.claude/skills/vgb/scripts/vgb.py verify`
3. Download the 3D library: `python ~/.claude/skills/vgb/scripts/library-sync.py sync`.
   Or download the `vgb-assets-part-*.zip` files from [Releases](https://github.com/itallovero/VGB-Vero-Gamer-Builder/releases) and run `library-sync.py sync --offline <folder>`.
4. Open a new Claude Code session and type `/vgb`.

</details>

<details>
<summary><b>Claude apps (claude.ai / desktop) — light edition</b></summary>

Zip the `skills/vgb` folder and upload it as a custom skill in Claude's settings. The procedures, references and scripts all work. The 3D library and catalog only exist in a local Claude Code install, so in the apps VGB uses the assets you upload, or intentional stylised geometry.

</details>

### Update · Uninstall

| | Windows | macOS / Linux |
|---|---|---|
| **Update** (only changed packs are downloaded) | `irm …/installers/update.ps1 \| iex` | `curl -fsSL …/installers/update.sh \| bash` |
| **Uninstall** (moved to `~/.claude/vgb-backups`) | `irm …/installers/uninstall.ps1 \| iex` | `curl -fsSL …/installers/uninstall.sh \| bash` |
| **Uninstall for good** | `.\installers\uninstall.ps1 -Purge` | `./installers/uninstall.sh --purge` |
| **Restore last backup** | `.\installers\install.ps1 -Command restore` | `VGB_COMMAND=restore ./installers/install.sh` |
| **Status** | `.\installers\install.ps1 -Command status` | `VGB_COMMAND=status ./installers/install.sh` |

`…` = `https://raw.githubusercontent.com/itallovero/VGB-Vero-Gamer-Builder/main`

---

## 🧭 How it works

```mermaid
flowchart LR
    A["🗣️ Your request<br/><i>/vgb medieval RPG in Godot</i>"] --> B["1–3 · Requirements,<br/>genre, style, engine,<br/>architecture & art direction"]
    B --> C{"4 · Search the<br/>native 3D library"}
    C -->|"search · select"| D["5–7 · Pick the best fit,<br/>check compatibility,<br/>import + dependencies"]
    C -.->|"nothing suitable"| E["Generate / use your<br/>assets (never fake metadata)"]
    D --> F["8 · Mechanics, UI,<br/>systems, audio"]
    E --> F
    F --> G["9–11 · Playtest, fix,<br/>optimise (measured)"]
    G --> H["12 · Runnable project<br/>+ docs + VGB-CREDITS.md"]
    style C fill:#1D4ED8,color:#fff,stroke:#60A5FA
    style H fill:#0EA5E9,color:#fff,stroke:#38BDF8
```

What Claude actually runs inside your project:

```bash
python <skill>/scripts/asset-engine.py search "knight" --engine godot --rigged --limit 5 --text
python <skill>/scripts/asset-engine.py select --need "race car" --engine threejs --max-tris 5000
python <skill>/scripts/asset-engine.py import <id> --project . --engine threejs
# → copies the model, .bin, textures, .mtl and license notice, keeping relative paths,
#   skips identical files and writes vgb-manifest.json + VGB-CREDITS.md
```

---

## 💬 Example prompts

| Game | Prompt (any language works) |
|---|---|
| 🏰 Medieval RPG | `/vgb Create a medieval third-person RPG in Godot 4 with a village, a knight player, skeleton enemies and an inventory.` |
| 🏎️ 3D racing | `/vgb Build a low-poly 3D racing game in Three.js: 3 laps, lap timer, AI opponents and a minimap.` |
| 💥 Crash simulator | `/vgb Make a car crash physics sandbox in Babylon.js with deformable-looking damage, slow-motion replay and a camera rig.` |
| 🥊 Fighting | `/vgb Create a 1v1 fighting game in Unity with two rigged characters, combos, health bars and a round system.` |
| 🔫 FPS | `/vgb Prototype an arena FPS in Unreal Engine 5 with weapon pickups, waves of enemies and a scoreboard.` |
| 🌲 Survival | `/vgb Make a survival game in Godot: day/night cycle, gathering wood and stone, crafting and hunger.` |
| 🗺️ Open world | `/vgb Build an open-world city explorer in Three.js with drivable cars, NPCs and streaming chunks.` |
| 🧱 Roblox | `/vgb Create a Roblox obby with checkpoints, moving platforms and a leaderboard (Luau), importing props via FBX.` |

More details on how each prompt flows through search, selection and import: [`examples/`](examples/README.md).

---

## 🧊 VGB Asset Engine

A local, stdlib-only Python engine (`skills/vgb/scripts/asset-engine.py`) backed by **SQLite FTS5 + JSON**.

| Command | What it does |
|---|---|
| `index` / `update` | Catalog the library; `update` is incremental (size/mtime + SHA-256) |
| `search` | Full text in PT/EN with synonyms; filters `--category --format --license --engine --rigged --animated --max-tris --redistributable --style` |
| `select` | Best asset per need or per role plan (`--plan roles.json`), favouring one visual style |
| `info` | Verified metadata: bbox, triangles, materials, textures, rig, animations, license + evidence, dependencies |
| `import` | Copies the asset and its dependencies into the project, writes the manifest and credits; `--dry-run` shows the plan |
| `convert` | FBX/OBJ/DAE → glTF via Blender, assimp or FBX2glTF (if installed) |
| `validate` · `stats` · `licenses` | SHA-256 integrity, missing dependencies, duplicates, license report |
| `add` · `thumbnails` · `tools` | Add your own packs, render previews (Blender), detect converters |

What gets extracted from the files themselves: glTF/GLB (including `asset.extras` author/license), OBJ/MTL, STL, PLY, binary/ASCII FBX, DAE and images. Anything that can't be verified is stored as **unknown**.

### The library

| | Release v1.0.0 (public edition) |
|---|---|
| Files published | **20,213** · 2.99 GiB uncompressed · 3 parts, 2.28 GiB to download |
| Licenses | **CC0-1.0**: 20,202 files · **CC-BY-3.0**: 11 files (credits in [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md)) |
| Kept out | 69 files (143 MiB) under the restrictive Quaternius QAL 1.0, listed in `vgb-excluded-by-license.json` |
| Sources | KayKit, Kenney, Quaternius (CC0 packs), Poly Pizza, Mint, OpenSource3DAssets, Grab3D |

#### Release assets

| File | What it is |
|---|---|
| `vgb-core.zip` | The skill without the library (~190 KB), verified by `MANIFEST.sha256.json`; byte-reproducible from the tag |
| `vgb-assets-part-001…003.zip` | The 3D library, ≤ 1 GiB each, **only redistributable files** |
| `vgb-catalog-public.zip` | The indexed catalog (SQLite FTS5 + JSON) of exactly those files: browse or search before downloading |
| `manifest.json` · `SHA256SUMS.txt` | Versions, sizes, file counts and SHA-256 of every package (the installer checks each download) |
| `vgb-excluded-by-license.json` | What was left out and why |

The installers and `library-sync.py` download, verify and install these automatically.

---

## 🕹️ Supported engines

| Engine | Preferred formats | Status |
|---|---|---|
| Three.js | glTF/GLB | ✅ Playable demo with 16 library models, automated playtest 13/13 (v1.0.0 build) |
| Babylon.js | glTF/GLB | 🔷 Import route documented, *by format, not tested* |
| Godot 4 | glTF/GLB, OBJ | 🔷 Import route documented, *by format, not tested* |
| Unity | FBX, glTF (glTFast) | 🔷 Import route documented, *by format, not tested* |
| Unreal Engine 5 | FBX, glTF (Interchange) | 🔷 Import route + Windows guide, *by format, not tested* |
| Roblox Studio | FBX, OBJ | 🔷 Import route documented, *by format, not tested* |
| Bevy · Defold | glTF | 🔷 Routes documented, *by format, not tested* |

Ran a real import? Record it in `catalog/compat-tests.json` and run `asset-engine.py refresh-rules`. The catalog will then report it as tested.

---

## 🗂️ Repository layout

```text
skills/vgb/            the skill (SKILL.md, scripts, references, catalog rules, license evidence)
installers/            install / update / uninstall for Windows (.ps1) and macOS/Linux (.sh)
tools/                 package_release.py — builds the core zip, ≤1 GiB asset parts, manifest and SHA256SUMS
tests/                 end-to-end tests: packaging, offline install, update, tampering, zip-slip, restore
examples/              8 example games (prompt, roles.json asset plan, verified picks)
docs/                  releasing guide, test report and release notes (v1.0.0.md)
branding/              logo and banner (SVG)
```

---

## 🩺 Troubleshooting

<details>
<summary><b><code>/vgb</code> doesn't show up in Claude Code</b></summary>

Open a **new** session (skills are discovered at startup). Check that `~/.claude/skills/vgb/SKILL.md` exists and run `python ~/.claude/skills/vgb/scripts/vgb.py verify`.

</details>

<details>
<summary><b>"Python 3.10+ is required"</b></summary>

Windows: `winget install Python.Python.3.12`. macOS: `brew install python`. Linux: use your package manager (`sudo apt install python3`). Then run the installer again.

</details>

<details>
<summary><b>The library didn't download / "No Release published"</b></summary>

The skill works without the library; Claude just won't find assets to import yet. Once the packs are on Releases, run
`python ~/.claude/skills/vgb/scripts/library-sync.py sync`. Interrupted downloads resume where they stopped.

</details>

<details>
<summary><b>"SHA-256 mismatch"</b></summary>

The download is corrupted or was tampered with, and nothing from that pack is extracted. Run `sync` again. If it keeps failing, [open an issue](https://github.com/itallovero/VGB-Vero-Gamer-Builder/issues/new/choose).

</details>

<details>
<summary><b>PowerShell blocks the script</b></summary>

The `irm … | iex` command doesn't need any execution-policy changes. To run the downloaded `.ps1` files, use `powershell -ExecutionPolicy Bypass -File .\installers\install.ps1`. That only affects that one process.

</details>

---

## ⚠️ Known limitations

- Engine compatibility other than Three.js is **declared by format**, not proven by a real import in each engine.
- In the Claude apps (claude.ai), the skill runs without the native library.
- `convert` and `thumbnails` need Blender, assimp or FBX2glTF installed locally. VGB never installs them for you.
- The library is about 3 GB. Use `--core-only` if you only want the workflows.
- macOS: `install.sh` is the same POSIX script tested on Linux, but it has not been run on a Mac yet. CI covers Linux and Windows.

---

## 📜 License & credits

- **VGB code and documentation:** [MIT](LICENSE) © 2026 Itallo Vero · VERO LABS.
- **3D assets:** each keeps its **own license** (CC0-1.0 or CC-BY-3.0 in the public edition). The MIT license does **not** apply to them. See [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md). For CC-BY assets, VGB generates the required credits in your project.
- Thanks to the creators who release free assets: **Kay Lousberg (KayKit)**, **Kenney**, **Quaternius**, **Poly Pizza** authors, **OpenSource3DAssets**, **Mint** and **Grab3D**.

## 🤝 Contributing

Issues and pull requests are welcome. Start with [CONTRIBUTING.md](CONTRIBUTING.md). For security reports, see [SECURITY.md](SECURITY.md).

<div align="center">
<br>
<img src="branding/logo.svg" width="72" alt="VGB logo"><br>
<b>VGB — Vero Gamer Builder</b> · a <b>VERO LABS</b> project by <b>Itallo Vero</b><br>
<i>Build Better Games with AI.</i>
</div>

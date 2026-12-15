# Test report · Relatório de testes — VGB v1.0.0

Results are listed as **PASS**, **FAIL**, **NOT_RUN** — nothing here is simulated.
Two sources: (A) the public-repository session (Linux container, Python 3.13, PowerShell 7.4.6) and
(B) the local Windows build that produced the skill and the library (summarised from
[`skills/vgb/references/validation-report.md`](../skills/vgb/references/validation-report.md)).
CI re-runs (A) on Windows and Linux on every push: see the **CI** badge in the README.

## A · Public distribution (this repository)

| Test | Result | Evidence |
|---|---|---|
| Repo checks: required files, SKILL.md frontmatter, JSON, relative links, secrets, personal paths, no binaries | PASS | `python tools/check_repo.py` → 0 problems; the checker was also shown to flag a planted token, Windows user path and broken link |
| Core integrity manifest | PASS | `vgb.py verify` → PASS (46 files + manifest) |
| Skill self-tests | PASS | `selftest.py` 13/13 · `game-selftest.py` 15/15 |
| Distribution end-to-end (`tests/test_distribution.py`) | PASS 6/6 | below |
| ↳ packaging keeps only redistributable files, ≥2 parts, SHA256SUMS + manifest | PASS | CC0 fixture packed; Quaternius-QAL and unknown-license fixtures excluded and listed |
| ↳ offline install (project scope) from Release files, library extracted, catalog built, search works | PASS | |
| ↳ use from a separate project: `import` copies model + `.mtl` + texture with relative paths | PASS | |
| ↳ incremental update (same SHA-256 → pack skipped, library preserved, backup created) | PASS | |
| ↳ tampered pack rejected before extraction | PASS | "SHA-256 não confere" |
| ↳ zip-slip (`../`) and `.exe` inside a pack blocked | PASS | |
| ↳ uninstall → restore (library kept) → status → purge | PASS | |
| ↳ core-only install from checkout | PASS | |
| Asset Engine on a real OBJ pack: index → PT search "carro de corrida" → info (bbox, triangles) → import with deps | PASS | manual run |
| `install.sh` / `update.sh` / `uninstall.sh` syntax + ShellCheck | PASS | |
| `install.ps1` / `update.ps1` / `uninstall.ps1` on PowerShell 7 (Linux): install, update, status, purge | PASS | |
| **Live install from GitHub, clean HOME:** `curl -fsSL …/install.sh \| bash` (global scope) | PASS | skill downloaded from `main`, manifest PASS, library reports `NO_RELEASE` cleanly |
| **Live `irm … \| iex` install + `update.ps1 \| iex`** (PowerShell 7) | PASS | session not closed, backup created, no `VGB_COMMAND` left behind |
| **Full live install with the library**: `curl …/install.sh \| bash` in a clean HOME, Release `Vero-Assets-3D` (7 zips, 2.4 GiB) | PASS | every pack verified against GitHub's SHA-256 digest; source-organised zips remapped via `packs.json`; 20,282 files and 3.2 GiB in 14 categories; catalog SYNCED |
| Catalog after install | PASS | 13,375 models · 1,322 textures · 3,176 MTL · 2,291 glTF buffers · 220 rigged models · 77 files with animations · 3,317 duplicate copies; formats FBX 5,236, OBJ 3,176, glTF 2,315, GLB 1,777, DAE 759, STL 112 |
| Licenses recognised | PASS | CC0-1.0 20,202 · CC-BY-3.0 11 · Quaternius QAL (restricted) 69 · unknown 0 |
| `validate --full` (SHA-256 recomputed for 20,282 files) | PASS | 0 missing, 0 corrupted, 0 hash mismatches, 0 missing required dependencies |
| Search / select / import on the real library | PASS | `search "cavaleiro" --rigged` → KayKit Knight (CC0, 5,800 tris, rigged); `select --need "carro de corrida" --engine threejs` → Kenney `race.glb`; `import` → model + texture + pack license + `VGB-CREDITS.md` in an empty project |
| Incremental `update.sh` from GitHub | PASS | all 7 packs skipped (same SHA-256), library kept, previous core backed up (22 s) |
| Windows PowerShell 5.1 + Windows tests | PASS (CI `windows-latest`) | installer smoke on PowerShell 7 and 5.1; full test suite |
| macOS | NOT_RUN | CI macOS jobs never got a runner (queued, then cancelled); `install.sh` is POSIX bash + Python and passes on Linux |
| `/vgb` discovery inside Claude Code | NOT_RUN here | PASS in the local build (B) |

### Bugs found and fixed while testing
- Windows checkouts converted LF→CRLF and broke the SHA-256 manifest (found by CI on `windows-latest`) → `.gitattributes` forces LF; files that came with CRLF were normalised.
- `library-sync.py sync` ended with `TypeError` (duplicate `source` key in its JSON result) after extracting — found by CI; renamed to `installed_from`, and the test now asserts `Biblioteca: SYNCED`.
- Windows pipes default to cp1252, so printing `✔`/`—` crashed → installer, library-sync and packager force UTF-8 output and child processes.
- PowerShell installers had non-ASCII characters that Windows PowerShell 5.1 can mis-read without a BOM → ASCII-only.
- `asset-engine.py import` crashed with `FileNotFoundError` when a pack's license notice wasn't present locally → now skipped.
- `restore` picked the wrong backup (directory mtime doesn't change when moved) → backups are ordered by a nanosecond timestamp in the name.

## B · Local Windows build (skill + library)

Windows 11, Python 3.12, Node 24, Chrome, Blender 4.5.9 — as reported by the build:

- PASS: frontmatter/structure, core manifest, 27 Asset Engine unit tests, selftest + game-selftest (3 skipped: symlinks need privilege on Windows).
- PASS: 5 installer end-to-end tests of the local build's installer.
- PASS: SHA-256 validation of 20,207 library files — 0 corrupted, 0 missing required dependencies, 0 unknown licenses.
- PASS: global install, independence from the source folder, use in an empty separate project, `/vgb` listed in a new Claude Code session.
- PASS: playable Three.js demo with 16 library models — automated playtest 13/13; `convert` FBX→GLB and `thumbnails` with Blender.
- PARTIAL: `/vgb` in a non-interactive session (skill loaded, tool execution not permitted in that test).
- NOT_RUN: real imports in Unity, Unreal, Roblox Studio and Godot — compatibility is declared *by format, not tested*.

## Known gaps
- The 27 Asset Engine unit tests and the `docs/legacy/` copies of the original Codex files mentioned in the skill's changelog live in the local build and are not yet in this repository.

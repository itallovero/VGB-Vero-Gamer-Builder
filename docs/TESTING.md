# Test report · Relatório de testes — VGB v1.0.0

Results are listed as **PASS**, **FAIL**, **NOT_RUN** — nothing here is simulated.
Three sources: (A) the public-repository session (Linux container, Python 3.13, PowerShell 7.4.6),
(C) the v1.0.0 release-packaging session (Linux container, Python 3.13) and (B) the local Windows build that produced the skill and the library (summarised from
[`skills/vgb/references/validation-report.md`](../skills/vgb/references/validation-report.md)).
CI re-runs (A) on Windows and Linux on every push: see the **CI** badge in the README.

## A · Public distribution (this repository)

| Test | Result | Evidence |
|---|---|---|
| Repo checks: required files, SKILL.md frontmatter, JSON, relative links, secrets, personal paths, no binaries | PASS | `python tools/check_repo.py` → 0 problems; the checker was also shown to flag a planted token, Windows user path and broken link |
| Core integrity manifest | PASS | `vgb.py verify` → PASS (46 files + manifest) |
| Skill self-tests | PASS | `selftest.py` 13/13 · `game-selftest.py` 15/15 |
| Distribution end-to-end (`tests/test_distribution.py`) | PASS 9/9 | below (+ public catalog, reproducible core, release audit in C) |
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

## C · v1.0.0 release packages (public edition)

Built from the 7 source zips of the `Vero-Assets-3D` Release (each checked against GitHub's SHA-256 digest) with
`library-sync.py sync --offline` + `tools/package_release.py`, then audited with `tools/audit_release.py`.

| Test | Result | Evidence |
|---|---|---|
| Source audit | PASS | 20,282 files; `Quaternius.zip` contains the two QAL 1.0 packs (69 files) → excluded; no executables; `.url` files are only the authors' web links |
| Packaging | PASS | `vgb-core.zip` (47 files) + 3 parts (≤ 1 GiB) with 20,213 files / 2.99 GiB + `vgb-catalog-public.zip` + `manifest.json` + `SHA256SUMS.txt` + exclusion report (69) |
| `audit_release.py` | PASS | sums match, no QAL file, no executable, parts < 2 GiB, CRC OK, catalog = packed files, no local paths/e-mails in metadata |
| Reproducibility | PASS | core and asset parts byte-identical across two independent builds; core identical to a build from a clean checkout |
| Workflow `publish-release.yml` steps, run locally in a clean worktree (except the `gh` calls) | PASS | tests → core reference → digest check → sync (20,282) → package (20,213) → audit → `cmp` core |
| Install from these packages: `install.sh` fetched from `main`, clean HOME, **project scope**, `--offline` | PASS | skill PASS; library SYNCED, 20,213 files in 45 s |
| `validate --full` on the installed catalog | PASS | 20,213 hashed · 0 missing · 0 corrupted · 0 hash mismatches · 0 missing dependencies · 0 unknown or restricted licenses |
| Search + import | PASS | `search "cavaleiro" --rigged` → KayKit Knight; `import` of `chest.gltf` copied `.gltf` + `.bin` + texture + pack `License.txt`; CC-BY Go kart import wrote its attribution to `VGB-CREDITS.md` |
| 8 example plans (`examples/*/roles.json`) on the installed public catalog | PASS | every top pick matches the example READMEs |
| Uninstall (project scope) | PASS | skill removed, recoverable backup kept, imported project assets untouched |
| Install from the **published** v1.0.0 Release | NOT_RUN | this session may not create Releases (GitHub returns 403 for that session type); run `publish-release.yml`, then `install.sh --tag v1.0.0` |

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

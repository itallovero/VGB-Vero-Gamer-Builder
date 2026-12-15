# Changelog

All notable changes to VGB — Vero Gamer Builder. Format: [Keep a Changelog](https://keepachangelog.com/), versions: [SemVer](https://semver.org/).
The skill's own detailed history lives in [`skills/vgb/references/changelog.md`](skills/vgb/references/changelog.md).

## [1.0.0] — 2026-12-15

### Added
- Official public repository: README in English and Portuguese, VERO LABS blue branding (`branding/`), examples, docs, CI and issue templates.
- `skills/vgb/scripts/library-sync.py`: downloads the native 3D library from GitHub Releases (latest or `--tag`). SHA-256 is checked against `SHA256SUMS.txt` or GitHub's per-asset digest. Downloads resume via HTTP Range, extraction is safe (zip-slip, links and executables are blocked), updates are incremental per pack, offline mode works, and the catalog is reindexed afterwards.
- `installers/`: `install`, `update` and `uninstall` for Windows (`.ps1`) and macOS/Linux (`.sh`), driven by `vgb_installer.py`. Global or per-project scope, atomic swap with backups, `restore` and `status`, no admin rights.
- `tools/package_release.py`: builds `vgb-core.zip` and asset parts of up to 1 GiB containing **only redistributable** files, plus `manifest.json`, `SHA256SUMS.txt` and the exclusion report. `--all` builds the local full backup.
- `tests/test_distribution.py`: end-to-end tests for packaging, offline install, use from another project, incremental update, tampering, zip-slip, uninstall, restore and purge.
- `vgb-catalog-public.zip` in every Release: the indexed catalog (SQLite FTS5 + JSON) of exactly the published files, so the library can be browsed before download.
- `examples/`: eight example games (medieval RPG, racing, crash simulator, fighting, FPS, survival, open world, Roblox obby), each with EN/PT-BR prompts, a `roles.json` asset plan and the top picks verified against the public catalog; `tests/test_examples.py` validates them.
- `tools/audit_release.py`: audits a Release folder before publishing (checksums, no restricted-license or executable files, part sizes, CRC, catalog = packed files, no local paths or e-mails).
- `.github/workflows/publish-release.yml` (manual): builds the public edition from the per-source zips of an existing Release, audits it and creates the Release; never overwrites.
- Release v1.0.0 assets: `vgb-core.zip`, `vgb-assets-part-001…003.zip` (20,213 CC0/CC-BY files, 2.99 GiB), `vgb-catalog-public.zip`, `manifest.json`, `SHA256SUMS.txt`, `vgb-excluded-by-license.json` (69 Quaternius QAL 1.0 files left out).

### Changed
- `vgb-core.zip` and the asset parts are byte-reproducible (fixed timestamps/permissions). The Release workflow now checks an already-published `vgb-core.zip` against `SHA256SUMS.txt` instead of overwriting it.
- `SKILL.md`: one section now covers both environments, with and without the installed library. Adds `argument-hint` and `library-sync.py`.

### Fixed
- `asset-engine.py import` no longer crashes (FileNotFoundError) when a pack's license notice isn't present locally.

### Skill 1.0.0 (Claude Code migration)
- Migration from the Codex conventions, the VGB Asset Engine, license evidence per file and the Three.js demo. See the skill changelog.

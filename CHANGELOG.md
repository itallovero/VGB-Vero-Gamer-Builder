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

### Changed
- `SKILL.md`: one section now covers both environments, with and without the installed library. Adds `argument-hint` and `library-sync.py`.

### Fixed
- `asset-engine.py import` no longer crashes (FileNotFoundError) when a pack's license notice isn't present locally.

### Skill 1.0.0 (Claude Code migration)
- Migration from the Codex conventions, the VGB Asset Engine, license evidence per file and the Three.js demo. See the skill changelog.

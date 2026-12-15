# Contributing · Contribuindo

Thanks for helping make VGB better! · Obrigado por ajudar a melhorar a VGB!

## Ground rules
- **Never invent metadata, licenses or test results.** Unknown stays *unknown*; untested stays *not tested*.
- **Only redistributable assets** go into Releases. "Free" is not the same as "redistributable" — include the evidence (license file, official page) in `skills/vgb/licenses/license-evidence.json`.
- Keep the skill **stdlib-only Python 3.10+** and cross-platform (Windows, macOS, Linux).
- `SKILL.md` stays short; details go to `skills/vgb/references/` and are loaded on demand.
- No executables, credentials, personal paths or large binaries in Git.

## Development
```bash
git clone https://github.com/itallovero/VGB-Vero-Gamer-Builder
cd VGB-Vero-Gamer-Builder
python skills/vgb/scripts/vgb.py write-manifest   # after any deliberate change inside skills/vgb
python tools/check_repo.py                          # structure, frontmatter, links, secrets
python -m unittest discover -s tests -v             # distribution end-to-end tests
(cd skills/vgb && python scripts/selftest.py && python scripts/game-selftest.py)
./installers/install.sh --scope project --project-dir /tmp/try-vgb --core-only
```

## Pull requests
1. One topic per PR; describe **what** changed and **how you tested it** (commands + results).
2. Update `CHANGELOG.md` and both READMEs when behaviour changes.
3. For engine compatibility claims, attach evidence (engine version, steps, screenshot/log) and record it in `catalog/compat-tests.json`.

## Adding assets
Use `asset-engine.py add` locally, document the license evidence, run `asset-engine.py validate`, then package with
`tools/package_release.py` — never commit asset binaries to Git.

## What & why · O quê e por quê

<!-- Describe the change and the problem it solves. -->

## How it was tested · Como foi testado

<!-- Exact commands and results. Mark anything not run as NOT_RUN. -->
- [ ] `python tools/check_repo.py`
- [ ] `python skills/vgb/scripts/vgb.py verify` (ran `write-manifest` after deliberate changes in `skills/vgb`)
- [ ] `python -m unittest discover -s tests`
- [ ] `cd skills/vgb && python scripts/selftest.py && python scripts/game-selftest.py`

## Checklist
- [ ] No secrets, personal paths or asset binaries committed
- [ ] Licenses: new assets/sources have redistribution evidence (free ≠ redistributable)
- [ ] `CHANGELOG.md` and both READMEs updated when behaviour changes

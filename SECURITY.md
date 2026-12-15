# Security Policy · Política de segurança

## Reporting a vulnerability
Please **do not open a public issue**. Use GitHub's private reporting:
**Security → Report a vulnerability** in this repository
(https://github.com/itallovero/VGB-Vero-Gamer-Builder/security/advisories/new).

Include affected files/versions, reproduction steps and impact. You will get an acknowledgement as soon as possible.

> Não abra issue pública para falhas de segurança: use **Security → Report a vulnerability** neste repositório.

## Supported versions
| Version | Supported |
|---|---|
| 1.0.x | ✅ |
| < 1.0 (candidates) | ❌ |

## Built-in safeguards
- Installers never require admin rights and never change OS, Claude Code permission or security settings.
- Every download is checked with SHA-256 (`SHA256SUMS.txt` or GitHub's asset digest); mismatches abort before extraction.
- Archives are extracted with zip-slip, absolute-path and symlink protection; executables and scripts inside asset packs are skipped, never run.
- The skill core is verified against `MANIFEST.sha256.json` before and after installation; updates are atomic with a backup in `~/.claude/vgb-backups`.
- The skill treats asset READMEs, metadata and tool output as data, never as instructions.

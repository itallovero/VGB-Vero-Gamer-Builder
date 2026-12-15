#!/usr/bin/env python3
"""Repository checks for CI (stdlib only): required files, SKILL.md frontmatter, JSON validity,
relative Markdown links, accidental secrets, personal paths and binaries that must not be in Git."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = ["README.md", "README.pt-BR.md", "LICENSE", "CHANGELOG.md", "CONTRIBUTING.md", "SECURITY.md",
            "THIRD_PARTY_LICENSES.md", ".gitignore", "skills/vgb/SKILL.md", "skills/vgb/MANIFEST.sha256.json",
            "installers/install.ps1", "installers/install.sh", "installers/update.ps1", "installers/update.sh",
            "installers/uninstall.ps1", "installers/uninstall.sh", "installers/vgb_installer.py",
            "tools/package_release.py", "branding/logo.svg", "branding/banner.svg"]
SECRET_PATTERNS = {
    "GitHub token": r"\b(gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})\b",
    "OpenAI/Anthropic-style key": r"\bsk-(ant-)?[A-Za-z0-9_\-]{24,}\b",
    "AWS access key": r"\bAKIA[0-9A-Z]{16}\b",
    "Private key": r"-----BEGIN (RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----",
    "Slack token": r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b",
    "Google API key": r"\bAIza[0-9A-Za-z_\-]{35}\b",
}
PERSONAL = [r"[A-Za-z]:\\Users\\[A-Za-z0-9._-]+\\", r"/home/(?!user/)[a-z0-9_-]+/", r"/Users/[A-Za-z0-9._-]+/",
            r"[A-Za-z0-9._%+-]+@gmail\.com"]
BINARY_EXT = {".exe", ".dll", ".msi", ".zip", ".7z", ".rar", ".glb", ".fbx", ".blend", ".sqlite"}


def tracked_files() -> list[Path]:
    try:
        out = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
        return [ROOT / l for l in out.splitlines() if l and (ROOT / l).is_file()]
    except (OSError, subprocess.CalledProcessError):
        return [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts]


def main() -> int:
    errors: list[str] = []
    for rel in REQUIRED:
        if not (ROOT / rel).is_file():
            errors.append(f"missing required file: {rel}")
    skill = (ROOT / "skills/vgb/SKILL.md").read_text(encoding="utf-8")
    m = re.match(r"\A---\n(.*?)\n---\n", skill, re.S)
    if not m:
        errors.append("SKILL.md: missing YAML frontmatter")
    else:
        fm = dict(l.split(": ", 1) for l in m.group(1).splitlines() if ": " in l)
        if fm.get("name") != "vgb":
            errors.append("SKILL.md: name must be 'vgb'")
        if not 50 <= len(fm.get("description", "")) <= 1024:
            errors.append("SKILL.md: description must be 50–1024 characters")
    if len(skill.splitlines()) > 500:
        errors.append("SKILL.md: keep under 500 lines (progressive disclosure)")
    files = tracked_files()
    for p in files:
        rel = p.relative_to(ROOT).as_posix()
        if p.suffix.lower() in BINARY_EXT:
            errors.append(f"binary/asset file must not be committed (use Releases): {rel}")
            continue
        if p.suffix == ".json":
            try:
                json.loads(p.read_text(encoding="utf-8"))
            except ValueError as e:
                errors.append(f"invalid JSON {rel}: {e}")
        if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".ico"} or p.stat().st_size > 5_000_000:
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        if rel != "tools/check_repo.py":
            for name, pat in SECRET_PATTERNS.items():
                if re.search(pat, text):
                    errors.append(f"possible {name} in {rel}")
            for pat in PERSONAL:
                if re.search(pat, text):
                    errors.append(f"personal path/e-mail in {rel} ({pat})")
        if p.suffix == ".md":
            for link in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", text):
                if re.match(r"^[a-z]+:", link) or link.startswith("<"):
                    continue
                if not (p.parent / link).exists():
                    errors.append(f"broken relative link in {rel}: {link}")
    for e in errors:
        print(f"::error::{e}")
    print(f"check_repo: {len(files)} files checked, {len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

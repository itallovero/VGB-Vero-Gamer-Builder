# Instalação, atualização e distribuição

Repositório oficial: https://github.com/itallovero/VGB-Vero-Gamer-Builder

## Onde a skill fica

- Global (todos os projetos): `~/.claude/skills/vgb` (Windows: `%USERPROFILE%\.claude\skills\vgb`; respeita `CLAUDE_CONFIG_DIR`).
- Por projeto: `<projeto>/.claude/skills/vgb`.
- Invocação: automática pelo contexto (descrição) ou `/vgb <pedido>`. Se não aparecer, abra uma nova sessão do Claude Code.

## Instaladores (`installers/` do repositório)

| Ação | Windows (PowerShell) | macOS/Linux |
|---|---|---|
| Instalar | `install.ps1 [-Scope global\|project] [-ProjectDir p] [-Tag vX.Y.Z] [-Offline dir] [-CoreOnly] [-NoReindex]` | `install.sh [--scope global\|project] [--project-dir p] [--tag vX.Y.Z] [--offline dir] [--core-only] [--no-reindex]` |
| Atualizar | `update.ps1` (mesmas opções) | `update.sh` (mesmas opções) |
| Desinstalar | `uninstall.ps1 [-Purge]` | `uninstall.sh [--purge]` |
| Restaurar / estado | `install.ps1 -Command restore` · `-Command status` | `VGB_COMMAND=restore install.sh` · `VGB_COMMAND=status install.sh` |

Os scripts são bootstraps de `installers/vgb_installer.py` (Python 3.10+, só biblioteca padrão, sem administrador):

1. Obtém o núcleo: `vgb-core.zip` da Release (se publicado, com SHA-256), senão o código da branch/tag no GitHub; ou um checkout local / pasta `--offline`.
2. Extrai com proteção contra zip-slip e links, confere o `MANIFEST.sha256.json` (`vgb.py verify`), monta numa pasta de staging.
3. Troca a instalação de forma atômica, preservando biblioteca, catálogo, miniaturas e `.vgb-install.json`; a versão anterior vai para `~/.claude/vgb-backups/`.
4. Chama `scripts/library-sync.py sync` para baixar a biblioteca (pule com `--core-only`).

Desinstalar move para `~/.claude/vgb-backups/` (recuperável com `restore`); `--purge` apaga.

## Biblioteca 3D (`scripts/library-sync.py`)

- Lê a Release `latest` (ou `--tag`) pela API pública do GitHub; considera pacote de assets todo `*.zip` exceto `vgb-core*.zip`, backups e catálogos.
- Checksum: `SHA256SUMS.txt` da Release; na falta dele, o `digest` SHA-256 que o GitHub publica para cada arquivo. Sem nenhum dos dois, avisa e registra o hash calculado.
- Download com retomada (HTTP Range) em cache (`%LOCALAPPDATA%\vgb\cache` ou `~/.cache/vgb`), apagado após extrair (`--keep-cache` mantém).
- Extração aceita zips com raiz `vgb/assets/biblioteca-3d/`, `assets/biblioteca-3d/`, `biblioteca-3d/` ou o conteúdo direto da biblioteca; bloqueia `..`, caminhos absolutos, links e executáveis/scripts.
- Incremental: pacotes com o mesmo SHA-256 já instalados são pulados; arquivos idênticos não são regravados. Depois reindexa (`asset-engine.py index`).
- Offline: `sync --offline <pasta com os zips e SHA256SUMS.txt>`.

## Publicar uma Release (`tools/package_release.py`)

```bash
python tools/package_release.py --skill ~/.claude/skills/vgb --out dist --version 1.0.0
gh release create v1.0.0 dist/* --title "VGB v1.0.0" --notes-file docs/RELEASING.md
```

Gera `vgb-core.zip`, `vgb-assets-part-NNN.zip` (≤ 1 GiB, **somente** arquivos com `redistributable=1` no catálogo),
`vgb-excluded-by-license.json`, `manifest.json` e `SHA256SUMS.txt`. Também é possível anexar os arquivos pela página
"Draft a new release" do GitHub (limite de 2 GiB por arquivo). `--all` gera um backup local completo — nunca publique.

## Verificação após instalar

```bash
python ~/.claude/skills/vgb/scripts/vgb.py verify
python ~/.claude/skills/vgb/scripts/library-sync.py status
python ~/.claude/skills/vgb/scripts/asset-engine.py validate
python ~/.claude/skills/vgb/scripts/asset-engine.py search "knight" --text --limit 3
```

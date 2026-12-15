# Publicando a biblioteca 3D no GitHub Releases · Releasing the 3D library

A skill busca a biblioteca sozinha na **Release mais recente** (`latest`) deste repositório. Basta anexar os zips de assets
a uma Release: o `library-sync.py` (e os instaladores) encontram, baixam, verificam e instalam tudo.

> The skill fetches its library from the **latest Release**. Attach the asset zips to a Release and `library-sync.py`
> (and the installers) will find, download, verify and install them.

## Regras que a skill espera

| Regra | Por quê |
|---|---|
| Arquivos `.zip`, **cada um com menos de 2 GiB** (recomendado ≤ 1 GiB) | limite do GitHub por arquivo; partes menores retomam mais rápido |
| Nome **não** começa com `vgb-core` e **não** contém `backup` nem `catalog` | esses nomes são ignorados como pacotes de assets |
| Dentro do zip, manter os caminhos da biblioteca: `vgb/assets/biblioteca-3d/<categoria>/<fonte>/<pacote>/…` (ou começar direto em `biblioteca-3d/…`) | as licenças são reconhecidas pelo caminho (`license-evidence.json`) |
| **Fora**: `criaturas/quaternius/bestiary-dungeon-monsters-kit/` e `personagens/quaternius/characters-fantasy-races/` | licença Quaternius QAL 1.0 não permite redistribuir os arquivos brutos |
| Release **publicada** (não rascunho, não pré-release) | `releases/latest` ignora rascunhos e pré-releases |

## Caminho recomendado: GitHub Actions (sem baixar nada no PC)

1. Deixe os zips por fonte numa Release publicada (hoje: `Vero-Assets-3D`) e as notas em `docs/vX.Y.Z.md`.
2. Abra **Actions → Publish Release (core + public library) → Run workflow**, informe `tag` (ex.: `v1.0.0`) e `source_tag`
   (ex.: `Vero-Assets-3D`) e clique em **Run workflow**.
3. O workflow roda os testes, baixa os zips da Release de origem, confere o SHA-256 de cada um com o digest do GitHub,
   reconstrói e indexa a biblioteca, gera os pacotes **só com arquivos redistribuíveis**, roda `tools/audit_release.py`,
   confere que o `vgb-core.zip` é idêntico ao do checkout limpo e cria a Release com todos os arquivos. Ele nunca sobrescreve
   uma Release que já existe.

Os pacotes são reproduzíveis: a mesma biblioteca gera os mesmos bytes, em qualquer máquina.

## Alternativa: empacotador local (Windows)

No PC onde a VGB completa está instalada, numa pasta com este repositório clonado ou baixado:

```powershell
py -3 tools\package_release.py --skill "$env:USERPROFILE\.claude\skills\vgb" --out "$HOME\vgb-release" --version 1.0.0
```

Ele gera em `$HOME\vgb-release`:

- `vgb-assets-part-001.zip`, `-002.zip`, … (≤ 1 GiB, **só arquivos redistribuíveis**, com as dependências)
- `vgb-core.zip`, `vgb-catalog-public.zip` (catálogo só com os arquivos publicados), `manifest.json`, `SHA256SUMS.txt` e `vgb-excluded-by-license.json` (o que ficou de fora e por quê)

Depois:

1. Abra https://github.com/itallovero/VGB-Vero-Gamer-Builder/releases e clique em **v1.0.0 → Edit** (ou **Draft a new release**).
2. Arraste **todos** os arquivos de `$HOME\vgb-release` para "Attach binaries". Se perguntar, substitua `vgb-core.zip` e `SHA256SUMS.txt`.
3. Clique em **Update release** / **Publish release** (sem marcar "pre-release").

Com o GitHub CLI: `gh release upload v1.0.0 $HOME\vgb-release\* --clobber`.

## Caminho manual (sem o empacotador)

1. Abra `%USERPROFILE%\.claude\skills\vgb\assets\biblioteca-3d`.
2. **Antes**, mova para fora dessa pasta (temporariamente) `criaturas\quaternius\bestiary-dungeon-monsters-kit` e
   `personagens\quaternius\characters-fantasy-races` (licença QAL). Depois selecione **pastas de categoria inteiras** e use *Compactar para arquivo ZIP*,
   até ~1 GiB por zip. Exemplo: `vgb-assets-personagens.zip`, `vgb-assets-veiculos.zip`, …
   (o zip deve conter `personagens/…`, `veiculos/…` na raiz: a skill trata a raiz do zip como a raiz da biblioteca).
3. Devolva as duas pastas QAL ao lugar. Anexe os zips à Release como acima. Sem `SHA256SUMS.txt`, a skill usa o SHA-256 que o próprio GitHub publica para cada arquivo.

## Conferir

Em qualquer máquina:

```bash
python ~/.claude/skills/vgb/scripts/library-sync.py sync
python ~/.claude/skills/vgb/scripts/asset-engine.py stats
python ~/.claude/skills/vgb/scripts/asset-engine.py search "knight" --text --limit 3
```

## Novas versões

1. Atualize `skills/vgb/references/changelog.md` e `CHANGELOG.md`; rode `python skills/vgb/scripts/vgb.py write-manifest`.
2. `git tag vX.Y.Z && git push origin vX.Y.Z`: o workflow **Release** roda os testes, gera `vgb-core.zip` + `SHA256SUMS.txt` e cria a Release.
   Se a Release já existir com um `vgb-core.zip`, o workflow **não sobrescreve**: só confere se o zip gerado da tag tem o mesmo SHA-256 do `SHA256SUMS.txt` publicado (o núcleo é reproduzível).
3. Anexe os pacotes de assets (só os que mudaram precisam ser novos; o `update` baixa apenas partes com SHA-256 diferente).

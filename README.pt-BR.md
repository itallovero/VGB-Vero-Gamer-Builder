<div align="center">

<img src="branding/banner.svg" alt="VGB — Vero Gamer Builder · Build Better Games with AI." width="100%">

<br>

[![CI](https://github.com/itallovero/VGB-Vero-Gamer-Builder/actions/workflows/ci.yml/badge.svg)](https://github.com/itallovero/VGB-Vero-Gamer-Builder/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/itallovero/VGB-Vero-Gamer-Builder?include_prereleases&color=1D4ED8&label=release)](https://github.com/itallovero/VGB-Vero-Gamer-Builder/releases)
[![Downloads](https://img.shields.io/github/downloads/itallovero/VGB-Vero-Gamer-Builder/total?color=2563EB&label=downloads)](https://github.com/itallovero/VGB-Vero-Gamer-Builder/releases)
[![Stars](https://img.shields.io/github/stars/itallovero/VGB-Vero-Gamer-Builder?color=3B82F6)](https://github.com/itallovero/VGB-Vero-Gamer-Builder/stargazers)
[![Issues](https://img.shields.io/github/issues/itallovero/VGB-Vero-Gamer-Builder?color=60A5FA)](https://github.com/itallovero/VGB-Vero-Gamer-Builder/issues)
[![Licença: MIT](https://img.shields.io/badge/c%C3%B3digo-MIT-0EA5E9)](LICENSE)
[![Plataformas](https://img.shields.io/badge/plataforma-Windows%20%7C%20macOS%20%7C%20Linux-1E40AF)](#-instalação)
[![Skill do Claude Code](https://img.shields.io/badge/Claude%20Code-skill-38BDF8)](https://docs.claude.com/pt/docs/claude-code/skills)

**Uma skill avançada de desenvolvimento de jogos com IA para o Claude Code**: seleção inteligente de assets 3D,<br>
fluxos de produção reutilizáveis, suporte a várias engines e criação automatizada de jogos.

[**Instalação**](#-instalação) · [**Como funciona**](#-como-funciona) · [**Prompts**](#-exemplos-de-prompts) · [**Asset Engine**](#-vgb-asset-engine) · [**Engines**](#-engines-suportadas) · [**Problemas**](#-solução-de-problemas) · [**English 🇺🇸**](README.md)

</div>

---

## ✨ Por que a VGB

Protótipos de jogos feitos por IA costumam acabar cheios de cubos e esferas cinza. A **VGB** dá ao Claude Code um fluxo de estúdio de jogos *e* uma biblioteca 3D própria e pesquisável. A primeira coisa que ela faz é procurar um modelo de verdade e licenciado (um cavaleiro, um carro de corrida, um pinheiro) e importá-lo para o seu projeto com todas as texturas e dependências.

<table>
<tr>
<td width="33%" valign="top">

### 🎮 Entrega jogos jogáveis
Fluxo obrigatório de 12 passos: requisitos → gênero, estilo e engine → arquitetura e direção de arte → assets → mecânicas → **playtests reais** → correções → otimização → entrega documentada.

</td>
<td width="33%" valign="top">

### 🧊 Biblioteca 3D nativa
Catálogo com cerca de 20 mil arquivos CC0 / CC-BY (personagens, criaturas, veículos, cidades, natureza, armas, móveis, animações), pesquisável em **português e inglês**, sem carregar gigabytes no contexto da IA.

</td>
<td width="33%" valign="top">

### ⚖️ Consciente de licenças
Cada arquivo traz a licença e a **evidência** dela. Só o que pode ser redistribuído é publicado, os créditos CC-BY são gerados automaticamente (`VGB-CREDITS.md`) e nenhum metadado é inventado.

</td>
</tr>
<tr>
<td valign="top">

### 🔌 Várias engines
Rotas de importação para **Unreal, Unity, Godot, Roblox Studio, Three.js, Babylon.js, Bevy e Defold**. A VGB respeita a engine que você escolher e nunca impõe uma.

</td>
<td valign="top">

### 🛡️ Segura por padrão
Manifestos SHA-256, proteção contra zip-slip, nenhum executável vindo dos pacotes de assets, nada de administrador e instalação atômica com backup automático.

</td>
<td valign="top">

### 🧪 Testada, não suposta
Os resultados são registrados como PASS / FAIL / BLOCKED / NOT_RUN. A compatibilidade com cada engine fica marcada como *"por formato, não testado"* até que uma importação real a comprove.

</td>
</tr>
</table>

---

## 🚀 Instalação

> **Requisitos:** [Claude Code](https://docs.claude.com/pt/docs/claude-code/overview) · Python **3.10+** · cerca de 3,5 GB livres para a biblioteca 3D completa (só a skill ocupa cerca de 1 MB). Não precisa de administrador.

<table>
<tr><th>🪟 Windows (PowerShell)</th><th>🍎 macOS · 🐧 Linux</th></tr>
<tr>
<td>

```powershell
irm https://raw.githubusercontent.com/itallovero/VGB-Vero-Gamer-Builder/main/installers/install.ps1 | iex
```

</td>
<td>

```bash
curl -fsSL https://raw.githubusercontent.com/itallovero/VGB-Vero-Gamer-Builder/main/installers/install.sh | bash
```

</td>
</tr>
</table>

O instalador:

1. encontra o Python e a pasta do Claude Code (`~/.claude/skills/vgb`, ou `%USERPROFILE%\.claude\skills\vgb` no Windows);
2. baixa a skill, confere o **manifesto SHA-256** e instala de forma atômica, guardando backup da versão anterior;
3. baixa a **biblioteca 3D** do GitHub Releases (com retomada, verificação SHA-256 e atualização incremental), extrai com segurança e monta o catálogo;
4. mostra como começar.

Depois, abra o Claude Code em **qualquer** projeto e digite:

```text
/vgb crie um jogo de corrida 3D em Three.js com estilo low-poly
```

Você também pode só descrever o jogo: a skill é ativada pelo contexto.

<details>
<summary><b>Opções: escopo de projeto, versão específica, offline, só a skill</b></summary>

| Objetivo | Windows | macOS / Linux |
|---|---|---|
| Só no projeto atual (`.claude/skills/vgb`) | `$env:VGB_SCOPE='project'; irm …/install.ps1 \| iex` | `curl -fsSL …/install.sh \| bash -s -- --scope project` |
| Release específica | `$env:VGB_TAG='v1.0.0'; irm …/install.ps1 \| iex` | `… \| bash -s -- --tag v1.0.0` |
| Skill sem a biblioteca 3D | `$env:VGB_CORE_ONLY='1'; irm …/install.ps1 \| iex` | `… \| bash -s -- --core-only` |
| Offline (pasta com os arquivos da Release) | `.\installers\install.ps1 -Offline $HOME\vgb-release` | `./installers/install.sh --offline ~/vgb-release` |
| A partir de um clone | `.\installers\install.ps1` | `./installers/install.sh` |

</details>

<details>
<summary><b>Instalação manual (sem instalador)</b></summary>

1. Baixe este repositório ([ZIP](https://github.com/itallovero/VGB-Vero-Gamer-Builder/archive/refs/heads/main.zip)) e copie a pasta `skills/vgb` para `~/.claude/skills/vgb` (Windows: `%USERPROFILE%\.claude\skills\vgb`).
2. Confira a skill: `python ~/.claude/skills/vgb/scripts/vgb.py verify`
3. Baixe a biblioteca 3D: `python ~/.claude/skills/vgb/scripts/library-sync.py sync`.
   Se preferir, baixe os arquivos `vgb-assets-part-*.zip` em [Releases](https://github.com/itallovero/VGB-Vero-Gamer-Builder/releases) e rode `library-sync.py sync --offline <pasta>`.
4. Abra uma nova sessão do Claude Code e digite `/vgb`.

</details>

<details>
<summary><b>Apps do Claude (claude.ai / desktop): edição leve</b></summary>

Compacte a pasta `skills/vgb` em um zip e envie como skill personalizada nas configurações do Claude. Procedimentos, referências e scripts funcionam. A biblioteca 3D e o catálogo só existem numa instalação local do Claude Code; por isso, nos apps, a VGB usa os assets que você enviar ou geometria com estilo intencional.

</details>

### Atualizar · Desinstalar

| | Windows | macOS / Linux |
|---|---|---|
| **Atualizar** (baixa só os pacotes que mudaram) | `irm …/installers/update.ps1 \| iex` | `curl -fsSL …/installers/update.sh \| bash` |
| **Desinstalar** (vai para `~/.claude/vgb-backups`) | `irm …/installers/uninstall.ps1 \| iex` | `curl -fsSL …/installers/uninstall.sh \| bash` |
| **Desinstalar de vez** | `.\installers\uninstall.ps1 -Purge` | `./installers/uninstall.sh --purge` |
| **Restaurar o último backup** | `.\installers\install.ps1 -Command restore` | `VGB_COMMAND=restore ./installers/install.sh` |
| **Estado** | `.\installers\install.ps1 -Command status` | `VGB_COMMAND=status ./installers/install.sh` |

`…` = `https://raw.githubusercontent.com/itallovero/VGB-Vero-Gamer-Builder/main`

---

## 🧭 Como funciona

```mermaid
flowchart LR
    A["🗣️ Seu pedido<br/><i>/vgb RPG medieval no Godot</i>"] --> B["1–3 · Requisitos,<br/>gênero, estilo, engine,<br/>arquitetura e direção de arte"]
    B --> C{"4 · Consulta a<br/>biblioteca 3D nativa"}
    C -->|"search · select"| D["5–7 · Escolhe o melhor,<br/>verifica compatibilidade,<br/>importa + dependências"]
    C -.->|"nada adequado"| E["Gera / usa seus assets<br/>(sem inventar metadados)"]
    D --> F["8 · Mecânicas, UI,<br/>sistemas, áudio"]
    E --> F
    F --> G["9–11 · Playtest, correção,<br/>otimização (medida)"]
    G --> H["12 · Projeto executável<br/>+ docs + VGB-CREDITS.md"]
    style C fill:#1D4ED8,color:#fff,stroke:#60A5FA
    style H fill:#0EA5E9,color:#fff,stroke:#38BDF8
```

O que o Claude realmente executa no seu projeto:

```bash
python <skill>/scripts/asset-engine.py search "cavaleiro" --engine godot --rigged --limit 5 --text
python <skill>/scripts/asset-engine.py select --need "carro de corrida" --engine threejs --max-tris 5000
python <skill>/scripts/asset-engine.py import <id> --project . --engine threejs
# → copia o modelo, .bin, texturas, .mtl e o aviso de licença mantendo os caminhos relativos,
#   pula arquivos idênticos e grava vgb-manifest.json + VGB-CREDITS.md
```

---

## 💬 Exemplos de prompts

| Jogo | Prompt |
|---|---|
| 🏰 RPG medieval | `/vgb Crie um RPG medieval em terceira pessoa no Godot 4 com vila, cavaleiro jogável, esqueletos inimigos e inventário.` |
| 🏎️ Corrida 3D | `/vgb Faça um jogo de corrida 3D low-poly em Three.js: 3 voltas, cronômetro, oponentes com IA e minimapa.` |
| 💥 Simulador de colisões | `/vgb Crie um simulador de batidas de carro em Babylon.js com dano visual, replay em câmera lenta e câmeras cinematográficas.` |
| 🥊 Luta | `/vgb Crie um jogo de luta 1x1 no Unity com dois personagens com rig, combos, barras de vida e sistema de rounds.` |
| 🔫 FPS | `/vgb Prototipe um FPS de arena na Unreal Engine 5 com armas para coletar, ondas de inimigos e placar.` |
| 🌲 Sobrevivência | `/vgb Faça um jogo de sobrevivência no Godot com ciclo dia/noite, coleta de madeira e pedra, crafting e fome.` |
| 🗺️ Mundo aberto | `/vgb Crie um mundo aberto urbano em Three.js com carros dirigíveis, NPCs e carregamento por regiões.` |
| 🧱 Roblox | `/vgb Crie um obby no Roblox com checkpoints, plataformas móveis e placar (Luau), importando props via FBX.` |

Em [`examples/`](examples/README.md) você vê o passo a passo de busca, seleção e importação de cada prompt.

---

## 🧊 VGB Asset Engine

Motor local em Python, só com a biblioteca padrão (`skills/vgb/scripts/asset-engine.py`), apoiado em **SQLite FTS5 + JSON**.

| Comando | O que faz |
|---|---|
| `index` / `update` | Cataloga a biblioteca; o `update` é incremental (tamanho/mtime + SHA-256) |
| `search` | Texto completo em PT/EN com sinônimos; filtros `--category --format --license --engine --rigged --animated --max-tris --redistributable --style` |
| `select` | Melhor asset por necessidade ou por plano de papéis (`--plan roles.json`), priorizando um único estilo visual |
| `info` | Metadados verificados: bbox, triângulos, materiais, texturas, rig, animações, licença + evidência, dependências |
| `import` | Copia o asset e as dependências para o projeto, grava o manifesto e os créditos; `--dry-run` mostra o plano |
| `convert` | FBX/OBJ/DAE → glTF via Blender, assimp ou FBX2glTF (se instalados) |
| `validate` · `stats` · `licenses` | Integridade SHA-256, dependências ausentes, duplicatas, relatório de licenças |
| `add` · `thumbnails` · `tools` | Adiciona pacotes próprios, gera miniaturas (Blender), detecta conversores |

O motor extrai informações dos próprios arquivos: glTF/GLB (incluindo autor e licença em `asset.extras`), OBJ/MTL, STL, PLY, FBX binário/ASCII, DAE e imagens. O que não puder ser verificado fica registrado como **desconhecido**.

### A biblioteca

| | Release v1.0.0 (edição pública) |
|---|---|
| Arquivos publicados | **20.213** · 2,99 GiB descompactados · 3 partes, 2,28 GiB para baixar |
| Licenças | **CC0-1.0**: 20.202 arquivos · **CC-BY-3.0**: 11 arquivos (créditos em [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md)) |
| Fora da edição pública | 69 arquivos (143 MiB) sob a licença restritiva Quaternius QAL 1.0, listados em `vgb-excluded-by-license.json` |
| Fontes | KayKit, Kenney, Quaternius (pacotes CC0), Poly Pizza, Mint, OpenSource3DAssets, Grab3D |

#### Arquivos da Release

| Arquivo | O que é |
|---|---|
| `vgb-core.zip` | A skill sem a biblioteca (~190 KB), verificada pelo `MANIFEST.sha256.json`; reproduzível byte a byte a partir da tag |
| `vgb-assets-part-001…003.zip` | A biblioteca 3D, até 1 GiB cada, **somente arquivos redistribuíveis** |
| `vgb-catalog-public.zip` | O catálogo indexado (SQLite FTS5 + JSON) exatamente desses arquivos: consulte antes de baixar |
| `manifest.json` · `SHA256SUMS.txt` | Versões, tamanhos, quantidade de arquivos e SHA-256 de cada pacote (o instalador confere cada download) |
| `vgb-excluded-by-license.json` | O que ficou de fora e por quê |

Os instaladores e o `library-sync.py` baixam, verificam e instalam tudo isso automaticamente.

---

## 🕹️ Engines suportadas

| Engine | Formatos preferidos | Status |
|---|---|---|
| Three.js | glTF/GLB | ✅ Demo jogável com 16 modelos da biblioteca, playtest automatizado 13/13 (build v1.0.0) |
| Babylon.js | glTF/GLB | 🔷 Rota documentada, *por formato, não testado* |
| Godot 4 | glTF/GLB, OBJ | 🔷 Rota documentada, *por formato, não testado* |
| Unity | FBX, glTF (glTFast) | 🔷 Rota documentada, *por formato, não testado* |
| Unreal Engine 5 | FBX, glTF (Interchange) | 🔷 Rota + guia para Windows, *por formato, não testado* |
| Roblox Studio | FBX, OBJ | 🔷 Rota documentada, *por formato, não testado* |
| Bevy · Defold | glTF | 🔷 Rotas documentadas, *por formato, não testado* |

Fez uma importação real? Registre em `catalog/compat-tests.json` e rode `asset-engine.py refresh-rules`. A partir daí o catálogo mostra essa engine como testada.

---

## 🗂️ Estrutura do repositório

```text
skills/vgb/            a skill (SKILL.md, scripts, referências, regras do catálogo, evidências de licença)
installers/            instalar / atualizar / desinstalar no Windows (.ps1) e no macOS/Linux (.sh)
tools/                 package_release.py — gera o zip do núcleo, partes de assets ≤1 GiB, manifesto e SHA256SUMS
tests/                 testes de ponta a ponta: empacotamento, instalação offline, atualização, adulteração, zip-slip, restauração
examples/              8 jogos de exemplo (prompt, plano de assets roles.json, escolhas verificadas)
docs/                  guia de Release e relatório de testes
branding/              logo e banner (SVG)
```

---

## 🩺 Solução de problemas

<details>
<summary><b><code>/vgb</code> não aparece no Claude Code</b></summary>

Abra uma sessão **nova** (as skills são descobertas na inicialização). Confira se `~/.claude/skills/vgb/SKILL.md` existe e rode `python ~/.claude/skills/vgb/scripts/vgb.py verify`.

</details>

<details>
<summary><b>"Python 3.10+ é necessário"</b></summary>

Windows: `winget install Python.Python.3.12`. macOS: `brew install python`. Linux: use o gerenciador de pacotes (`sudo apt install python3`). Depois rode o instalador de novo.

</details>

<details>
<summary><b>A biblioteca não baixou / "Nenhuma Release publicada"</b></summary>

A skill funciona sem a biblioteca, só não vai encontrar assets para importar. Quando os pacotes estiverem em Releases, rode
`python ~/.claude/skills/vgb/scripts/library-sync.py sync`. Downloads interrompidos continuam de onde pararam.

</details>

<details>
<summary><b>"SHA-256 não confere"</b></summary>

O download veio corrompido ou foi adulterado, e nada daquele pacote é extraído. Rode `sync` de novo. Se continuar falhando, [abra uma issue](https://github.com/itallovero/VGB-Vero-Gamer-Builder/issues/new/choose).

</details>

<details>
<summary><b>O PowerShell bloqueia o script</b></summary>

O comando `irm … | iex` não exige mudar a política de execução. Para rodar os arquivos `.ps1` baixados, use `powershell -ExecutionPolicy Bypass -File .\installers\install.ps1`. Isso vale só para aquele processo.

</details>

---

## ⚠️ Limitações conhecidas

- Exceto o Three.js, a compatibilidade com engines é **declarada por formato**, não comprovada por uma importação real em cada uma.
- Nos apps do Claude (claude.ai), a skill funciona sem a biblioteca nativa.
- `convert` e `thumbnails` precisam de Blender, assimp ou FBX2glTF instalados localmente. A VGB nunca instala essas ferramentas por conta própria.
- A biblioteca tem cerca de 3 GB. Use `--core-only` se quiser só os fluxos.
- macOS: o `install.sh` é o mesmo script POSIX testado no Linux, mas ainda não rodou num Mac. O CI cobre Linux e Windows.

---

## 📜 Licença e créditos

- **Código e documentação da VGB:** [MIT](LICENSE) © 2026 Itallo Vero · VERO LABS.
- **Assets 3D:** cada um mantém a **própria licença** (CC0-1.0 ou CC-BY-3.0 na edição pública). A licença MIT **não** se aplica a eles. Veja [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md). Para assets CC-BY, a VGB gera os créditos exigidos no seu projeto.
- Obrigado a quem publica assets gratuitos: **Kay Lousberg (KayKit)**, **Kenney**, **Quaternius**, autores do **Poly Pizza**, **OpenSource3DAssets**, **Mint** e **Grab3D**.

## 🤝 Contribuindo

Issues e pull requests são bem-vindos. Comece por [CONTRIBUTING.md](CONTRIBUTING.md). Para falhas de segurança, veja [SECURITY.md](SECURITY.md).

<div align="center">
<br>
<img src="branding/logo.svg" width="72" alt="Logo da VGB"><br>
<b>VGB — Vero Gamer Builder</b> · um projeto <b>VERO LABS</b> de <b>Itallo Vero</b><br>
<i>Build Better Games with AI.</i>
</div>

# Changelog

## 1.0.0 — Claude Code (2026-12-15)
- Migração para o padrão de skills do Claude Code: `name: vgb`, `description` + `when_to_use` com gatilhos, `argument-hint`, `$ARGUMENTS`, `${CLAUDE_SKILL_DIR}`, invocação automática e `/vgb`; instalação em `~/.claude/skills/vgb` ou `.claude/skills/vgb`. Convenções do Codex (`agents/openai.yaml`, `$vero-gamer-builder`, `.agents/skills`, handoff Codex) convertidas; originais preservados em `docs/legacy/` do repositório.
- Biblioteca 3D nativa em `assets/biblioteca-3d/` organizada por categorias, pacotes inteiros movidos como unidade (dependências preservadas), 20.207 arquivos verificados por SHA-256.
- VGB Asset Engine (stdlib): catálogo SQLite FTS5 + JSON; inspeção de glTF/GLB, OBJ/MTL, STL, PLY, FBX binário/ASCII, DAE e imagens; comandos index, update, search, info, select, import, convert, validate, add, thumbnails, stats, licenses, refresh-rules, tools.
- Licenças por arquivo com evidência (arquivo do pacote, página oficial, identidade de blob Git); edição pública só com redistribuição comprovada.
- Instaladores com Releases, retomada, SHA-256, extração segura, atualização incremental por parte, offline, desinstalação; empacotador de Release e backup.
- `vgb.py` migrado (install em `.claude/skills`, `write-manifest`, doctor com marcadores do Claude Code); `asset-library.py` virou camada de compatibilidade.
- Seleção inteligente: atributos do pedido ("com animações", "rigged") viram preferência de ranking; `rig.skeleton_signature` (nomes de ossos) liga modelos com rig sem clipes a bibliotecas de animação com o mesmo esqueleto (`compatible_animations`); arquivos de animação pura não substituem o modelo pedido; sinônimos PT→EN de verbos de animação.
- Demo jogável Three.js (corrida, 16 assets da biblioteca) com playtest automatizado.


## 0.3.0-candidate — 2026-12-14
- Add VGB Asset Library: read-only inventory, copy with SHA-256 and original paths, local catalog search, separate reviewed sharing stage, independent manifests and Git LFS publication workflow.
- Preserve all previous game and engineering modules. The source is not included in the bootstrap ZIP; Codex must import it on Windows.
- No local Windows asset ingestion, actual licensing audit, GitHub upload, engine import or runtime benchmark performed here.

## 0.2.1-candidate
- Renamed the skill to VGB - Vero Gamer Builder; identifier `vero-gamer-builder`, CLI helper `vgb.py`. Updated handoff, installation, metadata and integrity manifest.
- Preserved all previous modules, sources and functional scope. Legacy name appears only in history and migration guidance. Re-run original utility suites after rename.
- No new upstream or runtime benchmarks.

## 0.2.0-candidate — 2026-12-14
- Four explicitly provided primary repositories reviewed at documentation/architecture level; previous 15 sources retained as supplemental. Fifth source not supplied.
- Added 82-entry catalog index, three game production/asset/multiplayer playbooks, evidence gate and routing utilities, 15 new synthetic test methods.
- Preserved previous modules and tests. Updated handoff, audit, integration matrix, benchmarks and manifest.
- No upstream execution, pinned checkout, real engine or Codex A/B validation.

## 0.1.0-candidate — 2026-12-14
- Primeira síntese original VERO ASTRA CORE, com entrada única e especialização sob demanda.
- Recuperação de 14 fontes técnicas/contextuais e uma documentação oficial. Escopo original exato não confirmado.
- Adicionados contrato de execução, segurança, jogos, Unreal, 3D, motion, engenharia web, auditoria e avaliação.
- Distribuição candidata, não uma fusão integral auditada nem uma melhoria de modelo validada por benchmark.

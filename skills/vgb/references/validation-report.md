# Relatório de validação — VGB 1.0.0 (Claude Code)

Resultados reais da versão 1.0.0 (Windows 11, Python 3.12, Node 24, Chrome, Blender 4.5.9). Testes da distribuição pública (instaladores, Releases, library-sync): `docs/TESTING.md` no repositório; licenças e totais: `licenses/RELATORIO-LICENCAS.md`.

## Aprovados
- Frontmatter e estrutura da skill; manifesto do núcleo (`vgb.py verify`).
- 27 testes unitários do Asset Engine; `selftest.py` e `game-selftest.py` (3 pulados: links simbólicos exigem privilégio no Windows).
- 5 testes de ponta a ponta do instalador (instalar, atualizar só a parte alterada, desinstalar/restaurar/purgar, ZIP adulterado e zip-slip recusados, escopo de projeto).
- Validação completa da biblioteca com SHA-256 de 20.207 arquivos: 0 corrompidos, 0 dependências obrigatórias ausentes, 0 licenças desconhecidas.
- Instalação global, independência da pasta de origem, uso num projeto vazio separado.
- `/vgb` listado numa sessão nova do Claude Code.
- Demo Three.js jogável com 16 modelos da biblioteca: playtest automatizado 13/13.
- `convert` FBX→GLB e `thumbnails` com Blender.

## Parcial / não executado
- `/vgb` em sessão não interativa: a skill carregou, mas a execução de ferramentas não foi permitida no teste.
- Importação real em Unity, Unreal, Roblox Studio e Godot: não executada; compatibilidade declarada por formato ("não testado"). Registre testes reais em `catalog/compat-tests.json` e rode `asset-engine.py refresh-rules`.

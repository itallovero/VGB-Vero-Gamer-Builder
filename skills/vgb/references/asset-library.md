# Biblioteca 3D nativa e VGB Asset Engine

Substitui o fluxo 0.3 (`assets/library/` + `stage-share`, ver `docs/legacy/` no repositório). A biblioteca fica **dentro da skill instalada** e todos os caminhos são resolvidos a partir de `${CLAUDE_SKILL_DIR}`; nada depende da pasta onde a VGB foi construída.

## Estrutura

```
vgb/
  assets/biblioteca-3d/<categoria>[/<sub>]/<fonte>/<pacote>/...   # pacotes inteiros, caminhos internos preservados
  assets/biblioteca-3d/_acervo/        # índice original, créditos CC-BY, itens indisponíveis
  catalog/asset-index.sqlite           # SQLite + FTS5 (busca)
  catalog/asset-index.json             # mesmo conteúdo em JSON
  catalog/rules/                       # pacotes, palavras-chave/sinônimos, nomes, compatibilidade por engine
  catalog/compat-tests.json            # testes reais de importação (sobrescrevem o status "por formato")
  licenses/license-evidence.json       # regras de licença com evidência (curadas)
  licenses/license-evidence.local.json # regras adicionadas com `add` (do usuário)
```

Categorias encontradas no acervo: personagens (inclui vestuario), criaturas, veiculos/terrestres, veiculos/aquaticos, construcoes, arquitetura, urbano, natureza, vegetacao, terrenos, armas, mobiliario, objetos-interativos, animacoes, outros. Texturas, materiais (MTL) e buffers glTF continuam **dentro do pacote do modelo** para não quebrar referências; no catálogo recebem a categoria `texturas`/`materiais`. Não há pacotes autônomos de VFX, rigging ou veículos aéreos no acervo atual: rig e animações são metadados dos modelos (`rigged`, `joints`, `animations`). A pasta física segue o pacote; a categoria do catálogo pode ser refinada pelo nome do arquivo e registra a fonte em `category_source` (`heuristica:pacote`, `heuristica:nome-arquivo:<termo>`, `tipo-de-arquivo`, `conteudo:somente-animacao`).

## Campos do catálogo

`id` (estável, derivado do caminho), `name` (índice original quando existe; senão nome do arquivo), `description` (gerada só de fatos medidos), `category`/`subcategory`/`category_source`, `rel_path`, `format`, `kind` (model, animation, texture, material-library, buffer, document), `size`, `sha256`, `style`/`style_source` (heurística por fonte; vazio se desconhecido), `bbox` (min/max/size + método), `triangles`, `meshes`, `materials`, `textures`, `rigged`/`joints`/`rig` (com `skeleton_signature` e amostra de nomes de ossos), `animations`/`anim_count`, `engines` (rota + status), `dependencies` (ref, papel, caminho resolvido, método), `license`/`license_class`/`redistributable`/`attribution`/`license_evidence`, `keywords`, `status`/`status_reason`/`operational`, `variant_group`, `dup_of`, `embedded_meta` (autor/licença/gerador de glTF `asset`/`extras` e COLLADA), `extra` (versão FBX, unidade, eixo, encoding), `thumbnail`.

Extração verificável: glTF/GLB — triângulos por índices/POSITION, bbox com transformações de nós, skins/joints, animações, materiais, imagens externas/embutidas, buffers, `asset.copyright`/`extras`; OBJ — vértices, faces, bbox, `mtllib`, `usemtl`; MTL — materiais e `map_*`; STL — binário/ASCII, triângulos, bbox; PLY — cabeçalho; FBX binário — árvore de nós (geometrias, polígonos→triângulos, LimbNode, Skin, AnimationStack, materiais, texturas, UnitScaleFactor, UpAxis); FBX ASCII — os mesmos itens por expressão; DAE — triângulos, materiais, imagens, skin/joints, clipes, unidade, eixo, autor; PNG/JPG/HDR — dimensões. Bbox de FBX é local (sem transformações) e o campo `source` diz isso. glTF usa metros por especificação; demais formatos dependem de `extra.unit_*`.

## Comandos

```bash
AE="python ${CLAUDE_SKILL_DIR}/scripts/asset-engine.py"
$AE search "dragão" --license CC0 --max-tris 3000 --text
$AE search --category veiculos --engine roblox --format fbx,glb --limit 20
$AE search "personagem" --rigged --animated --engine godot
$AE info vgb-a32fd83658ba
$AE select --need "árvores low-poly para floresta" --engine threejs --top 5
$AE select --plan roles.json --engine unreal --redistributable --save selecao.json
$AE import vgb-a32fd83658ba --project . --engine godot --dry-run
$AE import vgb-a32fd83658ba --project . --engine godot --dest assets/vgb
$AE convert vgb-2b271dcdd502 build/knight.glb          # Blender > assimp > FBX2glTF, se instalados
$AE thumbnails --query "car" --limit 12                # Blender
$AE validate [--full] [--report validacao.json]
$AE update                                             # incremental por tamanho/mtime
$AE index                                              # reconstrução completa
$AE add ~/Downloads/pack.zip --category vegetacao --source-name autor --pack nome [--license CC0-1.0 --evidence "URL"]
$AE stats
$AE licenses --markdown LICENCAS.md [--list public|excluded]
$AE refresh-rules                                      # após editar regras de licença ou compat-tests.json
$AE tools
```

`roles.json` para `select --plan`:

```json
{"roles": [
  {"role": "herói", "query": "knight", "rigged": true, "max_tris": 12000},
  {"role": "inimigo", "query": "skeleton", "category": "criaturas", "rigged": true},
  {"role": "árvores", "query": "tree", "category": "vegetacao", "max_tris": 2000},
  {"role": "baú", "query": "chest", "category": "objetos-interativos"}
]}
```

## Seleção

`select` combina relevância textual (FTS5 BM25, sinônimos PT/EN, plural), formato preferido da engine (`catalog/rules/engine-compat.json`), rig/animação exigidos, orçamento de triângulos, avisos de dependência, licença e coerência de estilo com a primeira escolha, e devolve os motivos. Palavras de atributo no pedido ("com animações", "animado", "rigged", "com ossos") viram preferência de ranking, não texto de busca. Cada rig recebe `rig.skeleton_signature` (SHA-256 dos nomes de ossos ordenados; glTF/GLB, FBX binário/ASCII e DAE): quando um modelo com rig não traz clipes, `select` lista em `compatible_animations` os arquivos de animação da biblioteca com **exatamente os mesmos nomes de ossos** (ex.: personagens KayKit + `Rig_Large`/`Rig_Medium` das bibliotecas de animação). Nomes iguais permitem retarget 1:1, mas proporções podem diferir: teste na engine. Sem candidato: siga `asset-pipeline.md` e registre a lacuna.

## Importação

- Destino: `<projeto>/<dest>/<fonte>/<pacote>/<caminho interno>`; dependências seguem os mesmos caminhos relativos.
- Referência resolvida por nome (não exata) ou por caminho absoluto do autor (comum em FBX): uma cópia também vai para o caminho esperado ou para o lado do modelo. Os bytes nunca são editados.
- Idêntico (SHA-256) é pulado; diferente gera conflito e código 2 (`--overwrite` só se intencional).
- `vgb-manifest.json` registra id, arquivos, hashes, licença, evidência e rotas; `VGB-CREDITS.md` lista créditos e alerta sobre assets não redistribuíveis.
- `--require-redistributable` recusa assets sem direito de redistribuição (projetos open source).

## Integridade e manutenção

`validate` confere existência, tamanho, SHA-256 (`--full`), não indexados, corrompidos, dependências obrigatórias ausentes, avisos e licenças (código 1 se houver erro). `update` reindexa só o que mudou. Duplicatas (mesmo SHA-256) são mantidas para preservar referências e marcadas em `dup_of`; a busca mostra a primeira cópia (`--include-duplicates` para todas). Nada é apagado: o que fica fora da biblioteca operacional recebe `status`, `status_reason` e `operational=false`.

## Segurança

Não execute nem abra arquivos da biblioteca em programas que rodem scripts. `add` recusa links simbólicos, caminhos inseguros em ZIP e conteúdo executável. Blender é chamado com `--factory-startup --disable-autoexec` e só usa importadores de arquivo.

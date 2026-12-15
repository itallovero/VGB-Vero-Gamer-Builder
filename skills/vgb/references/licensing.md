# Licenças dos assets

Gratuito para baixar não significa redistribuível. Cada arquivo do catálogo recebe licença, classe, `redistributable` e a evidência que a sustenta (`licenses/license-evidence.json`). A regra mais específica vence (arquivo > prefixo de pacote mais longo).

## Classes

| Classe | Exemplos | Uso em jogo | Redistribuir arquivos brutos |
|---|---|---|---|
| CC0 | CC0-1.0 | livre | sim |
| CC-BY | CC-BY-3.0/4.0 | livre com crédito | sim, com crédito (autor, título, fonte, licença) |
| CC-BY-SA | CC-BY-SA-4.0 | crédito + compartilhar igual em adaptações do asset | sim, mesma licença |
| MIT | MIT | livre com aviso | sim, com aviso |
| restrita | Quaternius Asset License (QAL) 1.0 | livre dentro do produto | **não** como asset/pacote |
| desconhecida | sem evidência | não usar em projeto público sem verificar | **não** |
| metadados | índice do acervo, créditos | — | sim |

## Tipos de evidência aceitos

1. `arquivo-de-licenca-no-pacote` — License.txt/License_Standard.txt do próprio pacote (caminho + SHA-256).
2. `pagina-oficial-do-modelo` — página oficial do item com declaração de licença por modelo (URL, padrão encontrado, SHA-256 da página, data UTC).
3. `identidade-git-blob-em-repositorio-cc0` — os bytes do arquivo são idênticos a um blob de um repositório com licença declarada (hash de blob Git).
4. `declarada-pelo-usuario` — via `add --license X --evidence "..."`; sem evidência fica não redistribuível.

Licença em metadados embutidos (glTF `asset.copyright`/`extras`, COLLADA `contributor`) aparece em `embedded_meta` e serve como indício a confirmar, não como prova sozinha.

## Regras da edição pública

- Só entra arquivo com `redistributable=true` **e** toda a cadeia de dependências (buffers, MTL, texturas) também redistribuível.
- Arquivos de licença dos pacotes e o arquivo de créditos CC-BY acompanham os assets.
- Restritos (QAL) e desconhecidos ficam só na instalação local/backup do proprietário.
- O código da VGB é MIT; essa licença **não** se aplica aos assets.

## Em projetos

`import` grava `VGB-CREDITS.md` e `vgb-manifest.json`. Para jogos publicados, inclua as atribuições CC-BY nos créditos. Para repositórios públicos de jogos, use `--require-redistributable` ou não versione os arquivos de assets restritos.

## Relatório

`asset-engine.py licenses --markdown LICENCAS.md` gera o relatório por licença/classe/evidência/pacote e a lista de atribuições.

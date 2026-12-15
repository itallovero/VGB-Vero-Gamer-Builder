# Scope update: see primary-source-audit.md for the four user-supplied primary sources. The report below remains historical/supplemental from version 0.1.

# Relatório de fontes e fronteira de evidência — 14/12/2026

## Escopo real
A mensagem original faz referência a "todas essas skills e repositórios", mas não contém lista de URLs nem anexos. Foi feita recuperação contextual de referências anteriores. A lista abaixo é a base recuperada, não uma confirmação de que representa todas as fontes pretendidas. As fontes VERO e a lista de animação vêm do histórico; as decisões de arquitetura, segurança, benchmark e roteamento são síntese original desta entrega. Nenhum código upstream foi executado. Não foram clonadas nem lidas todas as árvores, dependências ou arquivos de terceiros. O ZIP não incorpora cópias de repositórios, binários, engines ou scripts upstream. Usar `fusion.md` para concluir a auditoria no computador autorizado. Não chamar este estágio de fusão integral.

## Fontes próprias e documentação
| Fonte | Evidência efetivamente consultada | Contribuição | Limite |
|---|---|---|---|
| VERO Prompt v1 | Guia VERO_Prompt_v1_Guia.md, trechos recuperados da biblioteca | Separar refinar/executar; preservar intenção, critérios e limites | Não foi extraído ZIP original |
| Codex Game Creation Master | README e trechos do SKILL.md recuperados da biblioteca | Game loop, pilares, tunables, architecture e DOD | Não foram lidos todos os atlas/playbooks |
| Animation Code V5 | RELATORIO_PESQUISA_V5.md, trechos recuperados | Um supervisor, um renderer por shot, gates visuais | Não foi recuperado pacote completo |
| Unreal Game Studio | README, SKILL.md, quatro referências completas e trechos de pc.py/setup.py do GitHub | Windows, arte, profiling, build, instalação e distinção cloud/local | Outros scripts e testes não foram auditados ou executados |
| VERO CITY ASTRA | README, unreal/README.md, docs/ue59/3.1.0-dev.md do GitHub | Caso de regressão/evidência real para QA e distribuição | Relato documental, não reexecução; GitHub não contém toda a última build |
| OpenAI Build skills | Página oficial consultada | Formato Agent Skills e distribuição progressiva | Verificar documentação/ambiente no momento de instalar |

URLs exatas das fontes recuperadas: ver `sources.json`. Para arquivos da biblioteca, os nomes são registrados como origem, não caminhos locais presumidos.

## Repositórios externos recuperados do relatório V5
| Repositório | Papel a aproveitar | Decisão inicial | Evidência/limites |
|---|---|---|---|
| remotion-dev/codex-plugin | Integração Codex/Remotion e composição | REFERENCE, depois ADAPTER | Página pública consultada; API/licença/versionamento a conferir |
| mromidev/claude-animated-shorts | Curta 2D em ambiente 3D | REFERENCE | Descrição pública; não prova combate rigado nem execução no Codex |
| heygen-com/hyperframes | Timeline HTML e render por frame | REFERENCE, depois ADAPTER | Página/release pública; conferir CLI, telemetria, licença e custo |
| AThevon/genjutsu | Tese de interação, UI e microinterações | ABSORB_METHOD | Descrição pública; não é motor de anime |
| Costumary/gsap-choreography | Coreografia de cursor, transição e timeline | ABSORB_METHOD | Descrição pública; validar seek e render sem loops |
| EL4CTEO/blender-skills | Especialistas de arte, QA e export | REFERENCE, depois ADAPTER | README descreve 32 skills e testes; não verificados localmente |
| VisualxIntelligence/motion-tools-and-skills | Catálogo, técnica, licenciamento e QA | REFERENCE | README registra licenças upstream; verificar cada pasta |
| Liamrjohnston/remotion-motion-graphics-skill | Gate de pesquisa e evidência visual | ABSORB_METHOD | README descreve workflow e MIT; não executar install.sh sem revisão |
| Hmzbo/animation-skills | Manim, Motion Canvas, Three.js e shaders | REFERENCE | README consultado; validar implementação por skill, não presumir todos os motores completos |

## Matriz de evolução
- Incorporar: interpretação de pedidos, seleção de especialista, arquitetura de jogo, pipeline de arte/motion, hardware real, performance e evidências de release. Implementado como regras e referências autorais, não como importação de código.
- Adicionar: segurança de supply chain, isolamento de contexto, avaliação pareada, utilitários de inventário/instalação e manifesto de integridade.
- Adiar: integração executável de upstream até pin de commits, revisão de licença/scripts, testes isolados e confirmação de escopo. Não atribuir nenhuma compatibilidade específica ao nome Astra 6.3 sem verificar o runtime real.
- Excluir: scripts de origem desconhecida, licenças incertas, duplicação de orquestradores, código de exemplos sem testes, comandos remotos de execução direta.

## Proveniência técnica própria consultada
GitHub blobs (SHA-1 de conteúdo, não commit de release): Unreal SKILL.md `35c82bbbe38694cb9ca2d2769f02d20244486f89`; windows.md `a807d7048b6deaf83eeab26cc18fb06be252ed66`; game.md `bd9318128f7396e213956379786b74b001ddd95c`; performance.md `86aa86913b5668f2ea500020f87e98eec8b03507`; release.md `219e055c133203cef3ab329b2a8c83872ee60fad`; VERO CITY README `46e2af78d8c83765ceae4574f41051f576961fda`; nota UE 3.1.0-dev `ced92a34089084ac14dd491c5cd75bff1fb586d3`; unreal/README.md `631fefa68bc94be9881ecd3f8658f7bde4c8b1da`. São referências de conteúdo observado, não pin de toda a árvore.

# Operação de agentes e aproveitamento do modelo

## Níveis de trabalho
- Rápido: correção pequena, única hipótese, teste direto. Não criar documentação desnecessária.
- Padrão: alteração que toca múltiplos arquivos; registrar plano curto, contratos e testes.
- Profundo: produto completo, migração, integração de skills, jogo 3D, bug complexo; criar plano persistente e revisável, checkpoints, riscos e testes reproduzíveis. Usar maior esforço de raciocínio apenas se o ambiente permitir e o usuário tiver escolhido essa capacidade; não alterar configurações globais.

## Paralelismo disciplinado
Usar no máximo as trilhas que o ambiente e a tarefa suportam. Distribuir componentes com contrato e propriedade de arquivo definidos. Evitar agentes concorrendo na mesma branch, banco, cena binária ou lockfile. Para subagente: objetivo, entradas, limites, arquivos permitidos, formato de saída, teste requerido, proibição de publicação/instalação. O supervisor integra, roda testes cruzados e resolve divergências. Se não houver subagentes, executar sequencialmente; não fingir uma equipe de agentes.

## Contexto e continuidade
- Selecionar referências progressivamente; ler apenas arquivos relevantes. Evitar repetir output gigante, logs e dependências vendorizadas. Resumir decisões com caminho/hash e evidência.
- Para tarefa longa, manter em pasta do projeto autorizada um registro do objetivo, baseline, decisões, arquivos alterados, comandos/testes, bloqueios e próxima ação. Não persistir credenciais nem cadeia de pensamento privada.
- Se faltar contexto, reler contrato e estado real do repositório; não concluir a partir de resumo antigo. Ao retomar, conferir diff e mudanças externas.
- Monitorar tempo/custo real quando disponível; definir limites de tentativas e ações externas. Não criar automações persistentes ou processos watchdog sem autorização. Não afirmar execução em segundo plano sem mecanismo real.

## Ferramentas
Descobrir ferramentas locais, MCPs e skills pelo catálogo/ambiente. Usar chamadas com schemas reais. Preferir operações somente leitura no diagnóstico. Distinguir execução local, sandbox, WSL, VM e cloud. Quando uma ferramenta é inacessível, usar alternativa disponível e marcar limitação. Não desativar proteções, aumentar permissões ou contornar aprovações. Não instalar todos os especialistas; ativar uma trilha principal por tarefa e complementos necessários.

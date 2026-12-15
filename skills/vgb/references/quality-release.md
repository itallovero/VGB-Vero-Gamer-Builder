# Qualidade, evidências e release

## Classificação de evidência
- PASS: critério definido e verificado por evidência adequada à afirmação (comando, teste, screenshot, vídeo, medição, inspeção ou execução externa conforme o caso).
- FAIL: critério testado e não satisfeito. Descrever reprodução e severidade.
- BLOCKED: pré-requisito, permissão, ambiente ou recurso impede teste. Não contabilizar como aprovado.
- NOT_APPLICABLE: justificar por que não se aplica.
- NOT_RUN: ainda não executado. Diferenciar de falha e bloqueio.

Separar static check, unit/integration test, render, execução real, teste em hardware alvo, teste de usuário e publicação verificada. Um nível não prova os demais. Não fabricar stdout, screenshots, benchmarks, porcentagens, commits ou nomes de modelos.

## Gates conforme escopo
| Gate | Evidência mínima |
|---|---|
| G0 Requisitos/ambiente | Brief, caminho, versões, autorizações, baseline e limites |
| G1 Funcionalidade | Fluxo principal, testes positivos/negativos, persistência e falhas relevantes |
| G2 Robustez | Tipos/lint/build/testes; regressão e revisão de diff; segurança quando aplicável |
| G3 Experiência | Capturas/execução reais, acessibilidade, responsividade, gameplay ou frames conforme tarefa |
| G4 Performance | Métrica e condições comparáveis; não exigido se irrelevante, justificar |
| G5 Entrega | Artefato correto, comandos de uso, integridade, execução/instalação adequada; publicação apenas autorizada |

Se houver P0 (segurança, perda de dados, crash/bloqueio do fluxo principal) ou P1 (funcionalidade central indisponível), não alegar release aprovada. Para protótipo, explicitar o que está fora do escopo. Revisar pendências após cada correção sem criar loop infinito.

## Relatório de entrega
- Resultado e escopo: o que existe, versão/commit, ambientes e arquivos.
- Decisões e suposições relevantes (incluindo as tomadas sem orientação explícita).
- Comandos executados, resultado, testes e links/caminhos de evidências; logs sanitizados.
- Gate por gate: status, severidade, evidência, pendência.
- Como executar/instalar/retomar; requisitos confirmados vs estimados; custo/limites e rollback.
- Se artefato publicado, URL verificada por download/teste e hash. Se não publicado, caminho local e autorização pendente.

## Critérios que não podem ser substituídos
- UI: print bonito não prova envio de formulário nem autenticação.
- Game: render offline não prova gameplay, build não prova FPS, 8 screenshots não provam partida completa, instalação na máquina de dev não prova compatibilidade em PC limpo.
- Vídeo: preview não prova render final nem sincronização de áudio.
- Skill: ZIP válido não prova que o agente a descobriu nem que gera resultados melhores.

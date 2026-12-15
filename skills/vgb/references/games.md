# Game studio — design, engenharia e QA

## Núcleo do jogo
Definir fantasia do jogador, 3–7 verbos, core loop, condição de sucesso/falha, progressão, câmera, controles, plataforma e orçamento de conteúdo. Para mundo aberto, definir exploração, densidade, travessia, orientação, NPCs e sistemas reativos antes de expandir o mapa. Para ação rápida, priorizar latência de input, cancelamento/encadeamento consistente, câmera, animação e telemetria; hitstop e efeitos não podem esconder perda de controle. Estabelecer uma fatia vertical que testa o risco mais alto. A fatia vertical é etapa, não entrega final se pedido for jogo completo.

## Engine e arquitetura
- Respeitar engine indicada. Se indefinida, selecionar conforme plataforma, objetivo visual, equipe, ferramentas e hardware: Unreal para 3D de PC com pipeline compatível; Unity/Godot quando justificadas; Roblox para seu ecossistema nativo; Phaser/Three.js/Babylon quando navegador é requisito. Verificar versões e licenças atuais.
- Separar simulação, apresentação, input lógico, física em timestep adequado, animação, áudio, UI, saves e rede. Configurar tunables com unidades, limites e defaults. Evitar depender de FPS para regras. Usar IDs estáveis, schema/versionamento de saves, rollback/migração e dados fora da pasta instalada.
- Arquitetar multijogador com servidor autoritativo para economia e ações críticas, validar eventos, rate limit, reconciliação e testes de desconexão/latência. Roblox: testar servidor/cliente e DataStores em ambiente apropriado, restringir credenciais ao universo autorizado; não acessar ou alterar outros jogos.
- Usar conteúdo original/licenciado e sistemas reais; evitar blocos genéricos como arte final. Coordenar pipeline de assets, origem, unidades, eixos, pivôs, colisores, LOD e materiais; ver `art-3d.md`.

## Jogabilidade e progressão
Criar controles responsivos, feedback sincronizado de áudio/visual/háptico quando aplicável, tutorial por ação e obstáculos legíveis. Definir comportamento de pausa, falha, reinício, bordas de mapa, troca de câmera, colisões, interações e saves. Testar sessão completa, não apenas câmera programada. Em jogos de corrida, testar aderência, frenagem, derrapagem, colisões, recuperação e controles. Em luta, testar hitboxes/hurtboxes, janela de comando, bloqueio, reação, transições, câmera, regras de dano e balanceamento. Em mundos abertos, testar transições interior/exterior, streaming rápido, tráfego, navegação, água, menus e persistência. Não representar efeitos cosméticos como simulação física validada.

## Orçamento de performance
Escolher resolução, FPS e hardware alvo com evidência. 60 FPS = 16,67 ms por quadro, não por subsistema. Medir CPU/GPU, memória, VRAM, streaming, stutter, p95 e 1% low sob percursos comparáveis; reportar frame generation separado da taxa nativa. Testar a frio e aquecido. Priorizar estabilidade e legibilidade sobre efeitos caros. Manter perfis gráficos com fallback.

## Gates de jogo
G1: loop jogável e controles; G2: arte e animação real em movimento; G3: sistemas integrados e saves; G4: testes em cena normal/pesada/streaming com métricas; G5: build de distribuição e teste de instalação/jogada completa. Marcar o que só existe em código. Não declarar jogo pronto se jogador precisa de IDE/engine não previstas. Não publicar sem autorização.

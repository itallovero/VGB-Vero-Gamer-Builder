# Unreal Engine e distribuição Windows

Especialista recuperado: https://github.com/itallovero/skill-vero-labs-unreal (unreal-game-studio). Se instalado, usar seus scripts revisados de diagnóstico, setup, ajuste, build e instalador; conferir parâmetros reais em `--help` e referências. Esta síntese não inclui nem substitui os scripts upstream. Ver `source-audit.md` para escopo de leitura. Exemplo de projeto: https://github.com/itallovero/vero-astra.

## Pré-voo local
- Confirmar se sessão é Windows local com acesso real, ou cloud/WSL. Se remoto, não atribuir a GPU do host ao jogador. Registrar caminho, ponto de retomada e testes portáveis.
- Medir CPU, RAM, GPU ativa, VRAM dedicada, driver, disco e filesystem. Usar CIM/DxDiag e ferramenta do fabricante quando disponível; não tratar AdapterRAM ou memória compartilhada como VRAM dedicada. Conferir RHI ativa no log. RTX 4060/16 GB é referência de uma máquina anterior, não garantia para outros PCs.
- Localizar .uproject, versão/Build.version, UnrealEditor(-Cmd), UBT, UAT, toolchain MSVC/SDK, plugins e PythonScriptPlugin. Preferir versão existente compatível. Caminhos como <disco>:\Epic Games\UE_5.x são apenas exemplo, não requisito universal. Reutilizar disco autorizado e avaliar espaço para cache/cook/build. Não mover arquivos massivos para outro disco por conta própria.
- Usar instaladores oficiais, licenças e autorização; login, termos e UAC ficam com usuário quando necessários. Separar Python auxiliar do Python do Editor. Não fingir engine instalada porque Launcher abriu.

## Produção
- C++ para regras e sistemas testáveis, Blueprints/Data Assets para variação, Enhanced Input e UMG conforme projeto. Criar mapas/uassets pelo Editor/APIs compatíveis; não escrever binários falsos. Salvar e reabrir assets; validar importação, eixos, escala, colisão, material e mapa inicial.
- Usar Nanite, Lumen, World Partition, HLOD, TSR ou alternativas só após checar suporte, custo e perfil de qualidade. Separar assets de origem, derivados e distribuição. Registrar dependências de Editor excluídas de Shipping.
- Compilar Development, validar conteúdo/cook/mapas/plugins, exercitar jogo. Ajustar perfis de gráficos por evidência real, não por tabela de GPU. Testar normal/pesado/streaming, execução fria e aquecida, idealmente 30 s úteis por cena, múltiplas repetições; registrar unidade e metodologia.
- Registrar média, p95 de frametime, 1% low (1000/média dos 1% maiores intervalos em ms), stutters e condições. Não comparar FPS de tick com apresentação de monitor sem distinguir. Separar passes de profiling das medições quando profiler interfere. Confirmar opções de vídeo, saves, mudança de resolução e restart.

## Distribuição
Gerar Shipping Win64 a partir de revisão aprovada via UAT/fluxo do projeto, conferir logs, mapa padrão, executável e redistribuíveis autorizados. Usar NSIS/Inno Setup ou outro empacotador adequado se pedido, após checar licença. Verificar instalação, atalho, execução, controles, saves, reinstalação e desinstalação em conta/máquina limpa; não desinstalar cópia pessoal. Separar código, editor, logs e símbolos privados da entrega do jogador. Gerar SHA-256 e registrar assinatura ou ausência dela. Publicação só autorizada; baixar novamente e testar o arquivo público. Não renomear Development como Shipping.

## Lição de VERO CITY 3.1.0-dev
A nota de 14/12/2026 relata build Shipping, oito cenas FHD, movimento de carro e instalação/atalhos/desinstalação na mesma máquina. Também declara partida manual completa e Windows limpo pendentes, faixa na água e ausência de medição de FPS sustentado. O GitHub contém revisão anterior da Unreal. Portanto: teste de cena não equivale a playtest, build local não equivale a distribuição limpa, render Blender não equivale a captura in-game e documentação não substitui execução. Não copiar código privado ou presumir acesso ao backup local.

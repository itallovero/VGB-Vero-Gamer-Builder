# Arte 3D, modelagem e animação

## Pipeline baseado em escala, câmera e licença
1. Referências de formas/estilo + matriz de assets: função, visibilidade, distâncias, orçamento, origem, licença e formato. Estabelecer unidades, eixos, pivôs, convenção de nomes, escala humana e destino antes de modelar.
2. Bloqueio volumétrico para composição e jogabilidade (rotular provisório). Para arte final, construir silhueta reconhecível, proporções, espessura, bevels coerentes, detalhes estruturais e variação de material; não chamar cubos esticados de fotorrealismo.
3. Modelar/reusar recursos licenciados. Inspecionar geometria, normais, topologia e suavização; separar malhas render/collision quando necessário. Retopologia, UVs, densidade de texel, padding, baking normal/AO, PBR com escala correta e mapas compatíveis.
4. Rig/skin: orientar esqueleto, pesos, IK, deformação, limites e poses de teste; confirmar pés apoiados, mãos/objetos, roupa sem clipping grave. Locomoção/ataques: antecipação, contato, follow-through, transições, retarget e root motion conforme engine. Medir animação em movimento, não só pose estática.
5. Lookdev: luz e exposição coerentes, materiais sob diferentes ângulos, sombra de contato e reflexão; usar HDRI/sol conforme licença e objetivo. Testar de perto/longe, dia/noite, interior/exterior quando relevante. Não compensar geometria ruim com blur ou excesso de bloom.
6. Exportar FBX/GLB conforme contrato do destino. Reimportar em cópia, conferir dimensões, orientation, bone hierarchy, materiais/texturas, animações e colisão. Comparar render real e vista no motor. Definir LOD/HLOD/instancing com medida de custo.

## Ferramentas
Blender headless + Python (`bpy`) para operações reproduzíveis; scripts do Editor ou bridge MCP autorizado para cena viva; trabalhar em cópia salva, revisar script e logs. Não usar API de versão presumida. `EL4CTEO/blender-skills` é especialista recomendado para operações específicas; conferir recursos instalados e licença antes de incorporar. Unreal/Unity/Godot/Roblox têm contratos de importação próprios; verificar no projeto.

## Critérios visuais
Capturar frente/lado/traseira/close-up ou ângulos relevantes, frame de contato, animação em movimento e cena real na engine. Registrar malhas, triângulos, texturas, materiais e custo conforme necessidade. Rejeitar deformação, escala errada, texturas ausentes, z-fighting, pés deslizando, clipping severo, sombras quebradas, pop-in ou modelo que só funciona num ângulo. Comparar com referência autorizada, não usar imagem de referência como se fosse resultado entregue.

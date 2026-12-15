# Motion design, animação e vídeo por código

## Escolha de motor
Escolher um motor principal por shot/composição. Remotion: timeline baseada em frames e componentes React, motion graphics e produto. HyperFrames: composição HTML/CSS/JS com render frame-accurate, quando adequado. Three.js: cena 3D programável, usar um compositor temporal explícito. GSAP: coreografia de timeline e interações; sincronizar com relógio do render (sem loops/autoplay indeterminados). Blender: geometria, rig, atuação, simulação, lookdev e plates. FFmpeg/FFprobe: composição técnica, áudio, metadados e validação. Manim/Motion Canvas: explicações matemáticas ou diagramas quando implementações reais estiverem disponíveis. Não ativar motores duplicados sem necessidade; plugins e recursos marcados stub não são capacidades prontas.

## Brief e direção
Definir objetivo, formato, resolução, duração, fps, público, beats, ritmo, voz/áudio, regras de marca, estilo e referências autorizadas. Para vídeos sociais, manter texto legível, safe areas e ritmo alinhado à mensagem; evitar respiros vazios quando usuário prefere energia. Não confundir animação de UI com rig de personagem. Se usar avatar/voz/imagem real, exigir autorização apropriada. Se a entrega é demonstração de produto, usar superfícies autênticas ou identificar mockups.

## Produção
- Storyboard por beats com propósito e tempo; bloquear câmera, composição, entrada/saída, ritmo, transições, texto e áudio. Validar um shot crítico antes do filme inteiro. Para atuação/combate, testar pose, contato, peso e silhueta antes de efeitos.
- Unificar timebase: frame absoluto -> estado; seed para aleatoriedade; carregar fontes/assets antes de render; conferir frame inicial/final, hold e continuidade. Usar plates intermediárias com resolução, alpha, color space, fps e duração explícitos se motores distintos.
- Capturar keyframes, strips de movimento e preview com áudio. Verificar legibilidade, contraste, ortografia, safe area, sinc A/V, ausência de frames pretos não intencionais, flicker, interpolação, vazamentos e cortes abruptos. Verificar vídeo final com ffprobe e reprodução, não apenas sucesso do comando.
- Para layout alternativo (9:16/16:9 etc.), recompor enquadramento e texto; não recortar cegamente. Guardar projeto editável e render final quando solicitado. Medir custo/licença/telemetria de motores e fontes; não executar scripts upstream sem revisão.

## Especialistas recuperados
Consultar `source-audit.md` e `sources.json`: Remotion Codex Plugin, claude-animated-shorts, HyperFrames, genjutsu (interação), gsap-choreography, blender-skills, motion-tools-and-skills, remotion-motion-graphics-skill e animation-skills. Avaliar cada versão e licenças, separar recursos de exemplo e implementação. Reaproveitar seus métodos de evidência, coreografia e render determinístico sem copiar conteúdo não auditado. Nunca confundir trailer, render offline e desempenho em jogo.

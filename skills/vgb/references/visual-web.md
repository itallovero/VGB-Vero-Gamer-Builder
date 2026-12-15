# Web e interfaces de qualidade visual

## Direção de arte e produto
Definir público, tarefa principal, hierarquia, linguagem visual e sistema de design (tipografia, espaçamento, cores, componentes e estados). Se há marca existente, preservar tokens e identidade. Para projeto novo, escolher direção específica em vez de acumular gradientes, glassmorphism, cards idênticos e ornamentos sem função. A referência visual orienta gramática, não autoriza copiar marca, site ou material protegido.

## Implementação
- Construir fluxo funcional primeiro, depois refinar layout, densidade, contraste, responsividade, foco de teclado, estados e animações. Garantir que botão, formulário, navegação e ações realmente funcionem.
- Usar conteúdo coerente com o produto; placeholders apenas se rotulados em demo. Imagens com resolução, proporção, licença e fallback corretos. Evitar falsa prova social, métricas fictícias ou screenshots inventados de produto real.
- Animação a serviço da compreensão: uma tese de interação, hierarquia temporal, feedback, transições coerentes, movimento reduzido para preferência do usuário. GSAP/Motion/CSS/Three.js conforme necessidade, sem duplicar orquestradores. Encerrar listeners/timelines quando componente desmonta; não usar loops infinitos em renderização offline.
- Usar WebGL/3D quando melhora o objetivo; prever fallback, memória, resolução adaptativa, acessibilidade e mobile. Evitar hero pesado bloqueando carregamento/CTA.

## Aceite visual
- Abrir app real em navegador. Capturar desktop, tablet e mobile relevantes (por exemplo 1440x900, 768x1024, 390x844); testar viewport e zoom, overflow, contraste, foco, navegação por teclado, leitura e estados assíncronos.
- Exercitar fluxos principais com Playwright ou ferramenta disponível; conferir console, falhas de rede e persistência. Não substituir execução por análise de JSX.
- Comparar capturas com referência e intenção: alinhamento, hierarquia, consistência, legibilidade, uso de espaço, conteúdo, movimento. Corrigir defeitos observados. Inspeção de imagem estática não prova qualidade das animações.
- Para design experimental, não exigir aprovação estética intermediária se usuário autorizou execução autônoma; registrar decisões e entregar preview. Para alteração irreversível, respeitar autorizações.

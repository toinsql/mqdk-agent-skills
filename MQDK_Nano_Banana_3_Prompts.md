# MQDK Creative Quality Upgrade — Art Director Edition

**Versão:** 12/12/2026 · Minecraft Java 1.21.1 · NeoForge 21.1.x · Java 21 · Windows

Esta sequência substitui os prompts de atualização Creative Quality Upgrade anteriores. Não é necessário reconstruir o MQDK original. Execute cada prompt apenas quando a etapa correspondente ainda não estiver concluída; se já estiver, preserve o trabalho e valide somente a diferença.

## Roteiro de execução

Todos os prompts numerados de 0A a 8 são para o **Codex, na raiz do repositório local original do MQDK** (não na pasta global de skills, nem em Fighting Arts). Use a mesma pasta em todos os chats, em sequência, sem Goals paralelos. Os modelos indicados são os nomes que você vinha usando no Codex; se indisponíveis, escolha o modelo de programação equivalente mais capaz. Goal é recomendado para tarefas com iteração verificável, não como garantia de qualidade.

| Ordem | Chat | Modelo | Raciocínio | Modo | Resultado |
|---|---|---|---|---|---|
| 0A | 1, novo | 6.2 Sol | High | Plan | Auditoria e plano |
| 0B | 1, mesmo | 6.2 Sol | High | Normal | Persistir plano e baseline |
| 1 | 2, novo | 6.2 Sol | Extra High | Normal | Game design e game feel |
| 2 | 3, novo | 6.2 Sol | Extra High | Goal | Diretor artístico e pacotes Nano Banana 3 |
| 3 | 4, novo | 6.2 Sol | Extra High | Goal | Importação pixel-perfect e revisão |
| 4 | 5, novo | 6.2 Sol | Extra High | Goal | Modelos, UV, rigs e animação |
| 5 | 6, novo | 6.2 Sol | Extra High | Goal | VFX profissional |
| 6 | 7, novo | 6.1 Terra ou Sol | High | Normal | Áudio e UX |
| 7 | 8, novo | 6.2 Sol | High | Goal | Integração, QA, autonomia |
| 8 | 9, novo | 6.2 Sol | High | Goal | Benchmark e distribuição |

Total: **10 prompts em 9 chats**. 0A é o único Plan obrigatório. Depois do plano, aprove e execute 0B no mesmo chat em Normal. Nos demais chats, cole somente o prompt correspondente. Em Goals, use o modo/controle de Goal disponível na sua versão. Encerre cada sessão quando o marco terminar; não execute etapas em paralelo. Não copie este roteiro inteiro como um Goal.

Os prompts 2 e 3 são o núcleo da nova arquitetura. O 4 e 5 integram a mesma direção artística aos modelos e VFX. Os demais preservam e aprimoram os objetivos anteriores.

---

## PROMPT 0A — Auditoria e planejamento (Chat 1, Plan, Sol High)

````text
Atue como arquiteto de Agent Skills, diretor criativo de jogos, artista técnico de Minecraft e engenheiro de QA. Audite o repositório local original do MQDK (https://github.com/toinsql/mqdk-agent-skills) e planeje sua atualização Art Director Edition. Não altere arquivos nesta etapa.

Ambiente alvo: Minecraft Java 1.21.1, NeoForge 21.1.x, Java 21, Mojang mappings, Windows e Gradle Wrapper. Preserve o suporte e compatibilidade com Jahrome (https://github.com/Jahrome907/minecraft-agent-skills). Não considere Fighting Arts ou outro mod específico. Não atualize versões sem necessidade. Inspecione o estado local real, Git, alterações não commitadas, as sete skills, biblioteca, instalador, scripts, fixtures, laboratório, integrações e avaliações. Não repita marcos que já foram implementados e validados.

MUDANÇA CENTRAL: GPT/ChatGPT é o diretor artístico e crítico, não o pintor. Nano Banana 3 é o artista raster prioritário para todos os novos assets 2D autorais ou revisões artísticas solicitadas. O GPT interpreta a visão, seleciona referências, define o estilo e especificações técnicas, projeta as folhas e escreve briefings por asset, decide o que aprovar ou pedir que seja corrigido. O GPT/Codex executa composição determinística de folhas, recorte, validação, integração, construção de geometria/rigs/código, renderização e QA, mas não substitui a arte do Nano Banana 3 com pintura procedural, recolorações improvisadas ou outro gerador sem autorização. Preservar assets existentes aprovados e reutilizar recursos vanilla legítimos não constitui pintura nova. VFX procedurais, shaders e geometria 3D continuam sendo autoria técnica; texturas raster inéditas de VFX seguem a política Nano Banana. Vanilla+ é padrão, mas o estilo solicitado prevalece.

Planeje uma skill canônica mc-art-orchestrator (ou extensão com o mesmo papel se houver justificativa forte). Ela deve coordenar mc-art-direction (conhecimento visual), mc-asset-craft (processamento e integração), mc-game-feel, QA e mc-quality-orchestrator. Elimine conflitos entre instruções antigas que mandam GPT pintar e a nova política. Mantenha a biblioteca existente e as ferramentas úteis, sem duplicar SKILL.md.

Planeje 8 marcos: 1 game design/game feel; 2 direção artística, inventário de assets e pacotes de briefing/folhas; 3 validação, importação e revisão de retornos; 4 modelos, UV, rigs e animações; 5 VFX; 6 áudio e UX; 7 integração/QA; 8 benchmark/distribuição. Para 2 e 3, planeje dois caminhos: handoff manual em Gemini/Nano Banana 3 (sem chave, exportação e reimportação por arquivo) e adaptador API opcional (somente com configuração e autorização de gastos/transmissão). Não presuma que uma assinatura ChatGPT inclui acesso à API Google, que a interface Gemini expõe os mesmos controles da API, ou que uma skill local seja automaticamente acessível no ChatGPT comum. Ofereça pacote portátil para direção/revisão no ChatGPT quando fora do Codex.

Pesquise a documentação vigente do Nano Banana 3, incluindo dimensões, PNG, transparência, máscaras, referências e limites por interface: https://docs.cloud.google.com/gemini/platform/models/guides/gemini-nano-banana-3 e https://deepmind.google/models/nano-banana/nano-banana-3/. Separe garantia de dimensões externas de garantia de pixel art, alinhamento e conteúdo interno: o modelo pode falhar nas últimas. Planeje grades matemáticas, IDs estáveis, fontes nativas, mapas de UV, máscaras, manifestos e correções localizadas. O máximo de referências é o máximo útil e legível, não um número arbitrário. Não force todos os formatos a 16x16.

Para cada etapa, descreva arquivos e scripts reais a preservar/alterar, dependências, riscos, testes e critérios de saída, inclusive limites de iteração. Faça matriz de ferramentas (Jahrome, Blockbench, Photon, Effekseer, AAA Particles, GeckoLib/AzureLib/player animation, MCTest, MCDev MCP, GameTests, JUnit, Spark, Pillow, FFmpeg) e de responsabilidades. Considere evidência de qualidade, arte e jogo real, e orçamento de tokens e imagens. Planeje benchmark inicial curto e expansão somente se necessário. Não prometa one-shot sem distinguir o modo manual do modo API.

Apresente apenas o plano implementável, fundamentado em arquivos reais. Aponte bloqueios e decisões não verificadas. Não implemente ainda.
````

## PROMPT 0B — Persistir o plano (Chat 1, mesmo chat, Normal, Sol High)

````text
Execute exclusivamente a preparação do plano aprovado neste chat. Salve a missão, as restrições permanentes, a política de autoria Nano Banana 3, os contratos e os oito marcos em docs/CREATIVE_QUALITY_UPGRADE.md. Atualize ou crie docs/UPGRADE_PROGRESS.md com baseline Git exato, estado real de cada marco, arquivos pertinentes, dependências, riscos, critérios de saída e orçamento sugerido. Preserve a documentação e o histórico de upgrades já concluídos; marque o que deve apenas ser revalidado.

Prepare convenções de armazenamento de evidências e de pacotes de arte por projeto, excluindo do Git chaves, credenciais, material restrito e caches pesados. Registre a versão exata do baseline ou as limitações para reproduzi-la se houver alterações locais. Não descarte trabalho do usuário. Não implemente os marcos 1–8. Verifique que uma nova sessão pode continuar lendo apenas os documentos e a seção relevante. Faça commit local somente dos arquivos desta preparação se seguro. Não faça push nem instale globalmente. Finalize.
````

---

## PROMPT 1 — Game design e game feel (Chat 2, novo, Normal, Sol Extra High)

````text
Consulte docs/CREATIVE_QUALITY_UPGRADE.md e a seção pertinente de docs/UPGRADE_PROGRESS.md. Implemente exclusivamente o marco 1. Preserve as melhorias já concluídas e corrija apenas lacunas. Aprimore mc-game-design e mc-game-feel sem duplicar Jahrome ou criar uma engine universal.

Para mecânicas importantes, identifique fantasia, propósito, interação com sistemas vanilla, escolhas significativas, domínio, surpresa, exploração, profundidade emergente, repetição após 1/10/30 usos e progressão qualitativa. Compare internamente 2–3 abordagens quando a decisão justificar custo; não imponha progressão ou complexidade em mods utilitários/decorativos. Prototipe uma fatia jogável antes de investir em arte; permita ajustar parâmetros e simular probabilidades/economia quando pertinentes. Defina cenários de gameplay e critérios de aceitação antes de implementar. Não trate avaliação do próprio agente como comprovação de diversão.

Aprofunde responsividade, antecipação, ação, contato, impacto, recuperação, arcos, easing, aceleração, follow-through, sobreposição de movimentos, transições, peso, feedback, áudio/VFX e sincronização cliente-servidor. Use timelines, curvas e visualizadores determinísticos pequenos quando úteis. Separe perfis mecânicos, orgânicos, ambientais e mágicos. Evite poluição visual e atraso de input. Não pinte novos assets raster: use recursos existentes ou placeholders explicitamente provisórios até os marcos 2–3. Preserve a política Nano Banana.

Extraia padrões concretos de Create, Farmer's Delight, Supplementaries, Quark, Oreganized, Exposure, Spelunkery, Environmental, Upgrade Aquatic, Tetra, Alex's Caves, The Aether, Effective, Particular, Fresh Animations, Better Combat, A Good Place e Wakes; use a biblioteca existente primeiro. Não copie conteúdo protegido nem confunda referência com compatibilidade de código.

Valide exemplos pequenos de mecânica superficial vs. profunda, progressão numérica vs. transformação de experiência e interação robótica vs. polida, usando fixtures ou jogo quando viável. Registre limitações. Mantenha SKILL.md compacto e conhecimento seletivo; não reimplemente ferramentas existentes. Atualize UPGRADE_PROGRESS com arquivos, evidências e testes reais; commit local específico se seguro. Encerre o marco sem iniciar o seguinte.
````

---

## PROMPT 2 — Skill de direção artística e pacotes Nano Banana 3 (Chat 3, novo, Goal, Sol Extra High)

````text
GOAL: implementar o núcleo de direção artística profissional do MQDK, no qual GPT/ChatGPT decide, analisa, especifica e critica toda a arte, e Nano Banana 3 realiza a pintura raster. Consulte os documentos de planejamento/progresso e as skills reais. Entregue a skill e ferramentas de geração de pacotes de arte, não apenas conselhos.

1. PAPÉIS E ATIVAÇÃO
Crie mc-art-orchestrator como entrada canônica para criação, reforma ou auditoria artística de mods (se uma extensão da skill atual for tecnicamente superior, explique e preserve um único ponto de entrada). Integre mc-art-direction, mc-asset-craft, mc-quality-orchestrator, mc-game-feel e QA. Atualize descrições e referências antigas conflitantes para que nenhum agente seja instruído a pintar assets finais com Python ou outro modelo em silêncio. Python/Pillow é permitido para manipulação determinística, grades, máscaras, crops, comparação e validação; não para substituir o artista. O agente pode montar geometria, UV, rigs, código e UI funcional. Reutilização legítima de assets e recursos vanilla continua permitida.

2. DIAGNÓSTICO DO PROJETO E ART BIBLE
Antes de pedir imagens, leia código, recursos, modelos, blockstates, recipes, telas, animações, VFX, assets atuais, documentação, proposta, referências do usuário e contexto de gameplay. Para projeto novo, crie inventário a partir dos requisitos e protótipo. Identifique todos os assets visuais necessários, ausentes, placeholders, reutilizáveis, inconsistentes e já aprovados. Não redesenhe tudo por padrão; proponha preservar, editar, criar ou remover conforme escopo.
Crie uma direção de arte compacta e versionada por projeto: fantasia, estilo (Vanilla+ por padrão, estilo explícito do usuário prevalece), materiais, silhuetas, proporções, perspectiva de ícones, iluminação, contraste, paleta em HEX por material com rampas e exceções, regras de transparência, densidade de texels, escala, geometria, VFX, UI, padrões de família e critérios de revisão. Separe o que o usuário determinou das decisões reversíveis tomadas pelo diretor. Identifique o que deve parecer oficial do Minecraft e o que deve ser original. Estude exemplos bons e ruins, não só frases genéricas. Não force uma paleta global quando materiais necessitam rampas distintas.

3. REFERÊNCIAS VISUAIS REAIS E CURADORIA
Use os assets nativos legalmente acessíveis da instalação 1.21.1 e a biblioteca do MQDK; reutilize references.py e outras ferramentas existentes. Priorize mod original, referências do usuário, Minecraft vanilla e amostras pertinentes dos mods Oreganized, Caverns & Chasms, Galosphere, Atmospheric, Autumnity, Environmental, Upgrade Aquatic, Neapolitan, Windswept, Endergetic Expansion, Enderscape, Spelunkery, Farmer's Delight, Supplementaries, Amendments, Another Furniture, Twigs, Create, Ribbits, Snuffles, Naturalist, Friends&Foes, Fresh Animations, Effective, Particular, Exposure, EMI, JEI, Jade, AppleSkin, Create Ponder e outros da biblioteca. Escolha referências por aspecto (material, silhueta, UI, UV, animação, VFX, contexto), não por fama. Consulte fontes oficiais e imagens/arquivos reais; não declare que viu uma imagem se só leu texto.
Recupere o máximo de referências úteis e diferentes que couberem com legibilidade, sem reduzir a escala dos pixels ou sobrecarregar o modelo. Organize em uma folha master com seções de itens/blocos, modelos/texturas de modelos e UI, mais páginas técnicas por categoria e família quando necessário. Inclua uma folha de índice se o master exceder o limite. Diferencie referências de produção (apenas originais nativos, dimensões verificadas, pixels reais) de screenshots e renders (referências de aparência, não recortáveis como texturas). Não misture screenshots reamostradas com pixels nativos como se tivessem a mesma densidade. Preserve fonte, versão, licença, autoria, hash e o princípio que cada referência ensina. Não redistribua assets de terceiros sem permissão nem envie arquivos a provedores externos sem direito e autorização; substitua referências restritas por links/análise ou exemplos legítimos. Não peça ao Nano Banana para clonar os assets de referência.

4. IDENTIDADE E INVENTÁRIO TÉCNICO
Crie manifesto machine-readable versionado, com IDs estáveis e únicos independentes da posição na folha, e schema validável. Sugestão de convenção: F01 família; I001 item; B001 bloco; M001 modelo; T001 textura UV; U001 componente UI; V001 sprite de VFX; R001 referência. Cada entidade lógica tem family_id e relações explícitas. Um item I001 pode referenciar M001 e T001; modelo M001 pode usar várias texturas, e T001 pode ser compartilhada por vários modelos. Não deduza relações por nome ou proximidade visual. Use caminhos reais de registry, model JSON, textura, layer, UV, atlas, screen/elemento, variantes e estados; marque propostas para novos arquivos. Inclua por asset função, ação criar/editar/preservar, versão, dimensão nativa W/H, densidade e unidades, projeção, transparência, material/paleta, dependências, IDs de referência, requisitos visuais, restrições, destino, retângulo de produção e evidências. Preserve muitos-para-muitos. Crie mapa visual e textual de correspondências item ↔ modelo ↔ UV ↔ UI/ícone ↔ estados relacionados. Ex.: I001 (ícone do arpão) aponta para M001 (modelo) e T001 (textura UV); os três seguem a mesma identidade de metal, madeira e couro.

5. CONTRATO PIXEL-PERFECT E FOLHAS
Implemente um gerador determinístico de folhas com Python/Pillow ou ferramenta já existente, não peça ao modelo de imagem para montar a grade. Cada folha contém dimensão de canvas em pixels físicos W×H, fator inteiro S = pixels físicos por texel lógico, origem, padding/gutter, retângulos, máscaras, IDs e coordenadas (convenção x,y do canto superior esquerdo e retângulos semiabertos). Todos os assets raster de uma mesma página devem usar o mesmo S em ambos os eixos; 16×16 vira 128×128 se S=8, 32×32 vira 256×256; jamais esticar ambos até preencher o mesmo slot. Use nearest-neighbor para ampliar; preserve aspect ratio, origem alinhada à malha e transparência. Não force texturas de entidade ou UI a 16×16. Diferencie dimensão da textura, densidade de texels por unidade de geometria, pixels de GUI e resolução física da folha. Registre exceções justificadas e não esconda diferenças de densidade entre famílias. Uma textura 64×64 pode ocupar mais área da grade que uma 16×16 ou uma página própria. UI com dimensão 176×166 não deve ser quadrada por conveniência.
Exemplo inicial a testar: página 2048×2048, S=8, 8×8 slots de 256×256, para ícones 16×16: área editável 128×128, centrada com origem em múltiplos de 8, espaço restante reservado para separação e identificação. Para UV/GUI maiores, usar slots maiores, páginas separadas ou fator inteiro menor explicitamente registrado; nunca alterar S dentro da mesma página raster. Para UI 176×166 com S=4, a área é 704×664. Todos os elementos UI de uma família devem ter a mesma densidade lógica de GUI, salvo exceção declarada e testada. Use retângulos de várias células para assets grandes. A folha master deve agrupar seções, sem transformar renders em referência de pixel nativo; páginas de overflow são permitidas quando o máximo útil exceder o canvas.
Crie e mantenha separados: (a) contact sheet/REF anotada com códigos, fontes e âncoras; (b) folha TARGET/base editável na grade fixa com assets atuais ou slots de criação, sem referências copiáveis dentro da área de produção; (c) máscara de edição e máscaras por UV/slot quando disponíveis; (d) preview/legend anotado com IDs fora das regiões exportáveis; (e) manifesto com coordenadas e hashes. No caminho manual, envie base e guia/REF como arquivos distintos e peça preservar grade e regiões protegidas. No API, use máscaras quando compatíveis. Não deixe números, rótulos, fundo de guia ou linhas de grade entrarem no recorte. Transparência real PNG RGBA no output de produção; checkerboard somente no preview de inspeção. Preserve imagem mestre e fontes, não modifique o arquivo enviado originalmente.

6. PROMPT ENGINEERING POR CÉLULA
Crie gerador de prompt pronto para colar no Nano Banana 3, por lote coerente. O diretor deve inspecionar visualmente as referências selecionadas e escrever briefing específico, não apenas interpolar nome de item em um template genérico. Inclua objetivo global, estilo, materiais, paleta, perspectiva, direção de luz, níveis de detalhe, densidade, regras de pixel art, dimensões exatas do canvas, escala S, coordenadas/IDs, regiões protegidas, formato PNG, alpha, sem texto/antialias/gradientes inadequados/blur/subpixels, e instrução de não mover ou redimensionar slots. Para cada ID explique finalidade no jogo, forma, orientação, materiais, referência e o que aproveitar dela, diferenças originais, dimensão nativa, ação CREATE/EDIT/KEEP, defeitos a corrigir, relação com outros IDs e critérios de aceitação. Inclua instruções negativas específicas: não adicionar pixels fora da máscara, não desenhar molduras não pedidas, não mudar silhueta/UV onde travados, não inventar detalhes inconsistentes.
Para modelos: envie renders ortográficos com IDs, vistas frontal/lateral/traseira/topo quando úteis, layout UV real, faces e máscaras e relações com ícones; peça conceitos de forma quando necessário e pintura de texturas UV apenas nas ilhas corretas. Uma vista de modelo renderizado não é um atlas UV nem arquivo 3D. Para UI: especifique elementos separados, posições e tamanhos nativos, estados normal/hover/pressed/disabled, bordas, corners, margens de 9-slice, áreas de stretch/tile, slots e texto renderizado pelo jogo; não peça uma screenshot achatada como único asset de UI. Separe iconografia de painéis e preserve dimensões funcionais. Para VFX: informe frames, ordem, dimensões, alpha, centro, área útil e continuidade; não confunda spritesheet animado com animação temporal validada.
Gere prompt de revisão por ID/crop/máscara, usando a imagem retornada como base e descrevendo defeitos observados concretamente, preservando regiões aprovadas. Não regenere uma folha inteira por causa de um item. Prompts em inglês técnico por padrão (ou português se preferido), com relatório humano em português. Crie arquivos prompt.txt, brief.md e instruções de envio/retorno por lote.

7. HANDOFF E MODOS DE ACESSO
Manual obrigatório e gratuito em termos de integração: produza pasta/ZIP portátil com art bible, manifest, folhas, máscaras, prompts numerados, notas de upload e nomes de retorno. O usuário envia ao Nano Banana 3 na interface disponível, baixa os PNGs originais e entrega ao ChatGPT/Codex. O ChatGPT/Codex consegue retomar pelo manifesto, sem ler chats antigos. Prepare instruções portáteis para ChatGPT atuar como diretor/revisor em conversa comum a partir dos arquivos, sem presumir acesso local ou skill instalada. Não tente dirigir a interface web sem capacidade/autorização. Não exija chave no fluxo manual.
API opcional: pesquise a documentação Google vigente; o serviço Nano Banana 3 possui modalidades e limites diferentes por endpoint. Valide modelo ID, autenticação, formatos, presets, dimensões customizadas, máscaras e número/tamanho de inputs na interface utilizada. Não misture parâmetros de APIs distintas. Planeje adaptador configurável e dry-run para gerar request, com autorização explícita antes de enviar assets ou consumir créditos, limites de chamadas/custo, logs sem segredos, retry limitado e retorno de PNG original. Não faça chamadas pagas nesta etapa sem autorização. Não substitua Nano Banana por outro modelo silenciosamente.

8. IMPLEMENTAÇÃO E PROVA
Crie scripts reais para inventário/relacionamentos, schema, referências, pack de folhas, geração de legendas e pacotes de briefing, reutilizando o que existe. Inclua CLI, exemplos de saída, testes de determinismo, IDs duplicados, relações inválidas, dimensões, overflow, alinhamento e proteção das regiões de produção. Defina diretório por projeto e revisão, sem caminhos absolutos rígidos. Um exemplo integrado deve conter pelo menos família com 2 itens e um modelo com UV, uma textura com tamanho diferente, e UI com múltiplos elementos/estados; inclua pelo menos uma ação EDIT e uma CREATE. Use exemplos originais/legítimos. Não é necessário gerar imagens reais para validar a construção dos pacotes. Não considere o fluxo artístico ponta a ponta comprovado até receber e validar saída real.

Conclua quando o diretor gerar pacotes reproduzíveis a partir de dados reais, explicar por ID cada asset e relação, manter escala homogênea e fontes de referência legíveis, e os testes de montagem passarem. Limite o desenvolvimento ao núcleo e uma demonstração representativa; importação final pertence ao marco 3. Registre ferramentas e limitações, evidências, arquivos e testes em UPGRADE_PROGRESS. Commit local específico se seguro. Encerre este Goal.
````

---

## PROMPT 3 — Recepção, validação e revisão da arte (Chat 4, novo, Goal, Sol Extra High)

````text
GOAL: tornar a entrega Nano Banana 3 confiável e importável em NeoForge 1.21.1, sem GPT redesenhar os assets. Consulte os marcos 0–2, manifestos, pacotes e ferramentas existentes. Implemente um pipeline real de retorno e revisão, manual por padrão e API opcional sob autorização.

1. Ingestão: receba PNGs originais por lote/revisão, preserve os bytes, hashes e metadados, vincule ao manifest e base enviados. Valide nomes, revisões, dimensões externas reais, modo PNG/alpha, layout, coordenadas, IDs, masks, slots e regiões protegidas. Não confie no texto retornado pelo modelo, em OCR de códigos ou em reconhecimento semântico para decidir os crops: o manifest é fonte de verdade. Se resolução ou grid divergirem, rejeite ou solicite correção; só aplique transformação determinística, exata e comprovadamente sem perda/ambiguidade, nunca estique ou recorte por suposição.

2. Grade lógica: teste ocupação, limites, bleed, gutters, deslocamentos, uniformidade de blocos S×S, aliasing, alpha parcial, bordas, cores contaminadas, fundo não transparente, letras dentro de assets e coerência entre páginas. Detecte múltiplas escalas de pixels e inconsistência de UV/GUI. Um canvas 2048×2048 correto não demonstra que a arte respeitou a grade. Para imagem perfeita ampliada por fator inteiro, recupere o original por redução exata (valide uniformidade e round-trip nearest-neighbor). Se houver pequenos desvios, permita somente normalização determinística explicitamente configurada, com relatório de erro/alterações e revisão; não esconda defeitos via quantização agressiva, blur, interpolação bilinear/bicúbica, downscale cego ou desenho corretivo. Rejeite regiões ambíguas. Não forçar alpha binário quando o tipo de asset requer transparência gradual (partículas, GUI específica); política por asset. Guarde versões bruto, candidato, aprovado e integrado.

3. Correções por ID: gere contato comparativo em 1× lógico e ampliação inteira, incluindo antes, resultado, referências e visualização do candidato. Revise em cor, silhueta, material, contraste, direção de luz, perspectiva, coerência de família e adequação ao estilo escolhido. Defeitos subjetivos devem ter evidência e explicação específica, não apenas nota inventada. Para revisão, crie pacote pequeno com imagem base, crop/contexto, máscara, referências necessárias e prompt de alteração cirúrgica por ID. Preserve regiões/IDs aprovados pelo hash; recomponha localmente apenas a região válida, sem depender da promessa do gerador de preservar pixels. Limite inicial de duas tentativas de revisão por lote e uma tentativa focal por asset crítico, ajustável com orçamento explícito. Se não for possível, marque bloqueado/pendente e mantenha assets existentes. Não substitua por arte GPT.

4. Modelos e UI: valide relações I↔M↔T↔U, paletas/material, UV real (ilhas, faces, orientação, padding, clipping, overlays, mipmap quando aplicável), tamanho de textura e resolução declarada pelo modelo. Para item 2D e modelo 3D que representam o mesmo objeto, confira silhueta, partes, material, cores e escala de detalhes; não exija PNG idêntico em projeções diferentes. Para UI, confira tamanho lógico, bordas, 9-slice, hitboxes, alinhamento, estados e contraste/legibilidade; teste a várias escalas da GUI. Para animados, valide ordem de frames, dimensão e mcmeta aplicável. Faça revisão visual no modelo e na tela reais, não somente folha isolada.

5. Integração: produza plano de importação dry-run com caminhos exatos, novos arquivos e mudanças. Salve PNGs na resolução nativa correta; gere ou atualize apenas metadados/JSON/atlas/UV necessários, sem sobrescrever assets aprovados indevidamente. Proteja paths (sem traversal), preserve backup e permita rollback. Use validação de recursos existente, schemas, QA, datagen/build e MCTest para verificar no cliente (inventário, mão, chão, mundo, modelos, UI e VFX conforme o caso). Só marque aprovado após validar a versão efetivamente integrada por hash e evidência. Não confunda aprovação automatizada com estética aprovada. Não faça push.

6. Fluxos: manual deve importar sem nenhuma chave/API e retornar pacote de correção pronto para o próximo envio. Adaptador API, se viável, deve reutilizar o mesmo contrato; dry-run por padrão; use SDK/API oficialmente verificados, segredos em ambiente/credential store, modelo configurável sem fallback silencioso, consentimento para envio e gastos, limites de chamada e budget, erros recuperáveis. Não invente uma integração de geração de imagem quando indisponível. Não envie fontes restritas ou arquivos alheios ao briefing.

7. Testes: inclua retornos sintéticos determinísticos para grade exata, deslocamento de 1 pixel, dimensão errada, diferentes S, alpha/checkerboard indevido, bleed, IDs/manifest inconsistente, UV inválido, UI irregular, máscara parcial e corrupção de regiões aprovadas. Dados sintéticos servem só para testar o importador, não são arte Nano Banana nem evidência de qualidade estética. Se houver saída Nano Banana real autorizada, execute uma rodada fim a fim e avalie visualmente dentro do Minecraft. Se não houver, declare o estado WAITING_FOR_ART/real-provider-not-tested; prepare handoff manual reproduzível e finalize o marco de infraestrutura sem fingir prova real.

Critérios de saída: CLI validada para ingestão, crop, verificação, review, correção e importação segura; regressões passam; manifesto/hash/proveniência preservados; fluxo manual demonstrável; resultados reais quando disponíveis. Não prolongue o Goal aguardando acesso ou resposta externa. Atualize UPGRADE_PROGRESS e faça commit local específico se seguro. Encerre.
````

---

## PROMPT 4 — Modelagem, UV, rigging e animação (Chat 5, novo, Goal, Sol Extra High)

````text
GOAL: elevar a autoria técnica de modelos e animações NeoForge 1.21.1 e integrá-la à direção Nano Banana, sem tratar uma imagem gerada como modelo 3D pronto. Leia marcos anteriores e ferramentas reais do MQDK. Preserve o Blockbench e codecs existentes para itens/blocos; investigue APIs/plugins/automação de navegador já disponíveis para criação de modelos editáveis, cubos, grupos, pivôs, ossos, UV, materiais, keyframes, easing, loops e transições. Não recrie codecs ou imponha engines/bibliotecas desnecessárias.

Fluxo obrigatório: GPT analisa intenção, produz especificação de geometria e articulação; usa Nano Banana 3 para conceitos ortográficos se úteis e pintura final das texturas UV na grade real. Codex constrói ou ajusta geometria, rigs, pivôs, UV, animações e arquivos editáveis .bbmodel/formatos compatíveis. Renderize views consistentes do modelo e atlas UV, gere máscaras por ilha, marque orientação/nomes de faces, simetria intencional, materiais, densidade e relações com ícones e UI. Congelar UV antes de pintar quando possível; se mudar, invalide/revise dependências e reexporte o pacote. Não peça ao Nano Banana para inventar layout UV ou converter uma perspectiva em textura sem mapa. Não copiar modelos e animações protegidos.

Valide versões reais e formatos de GeckoLib, AzureLib, Player Animation Library e sistemas nativos ModelPart; escolha menor solução suficiente. Desenvolva timings, easing, antecipação, recuperação, locomoção, poses, follow-through e transições em primeira/terceira pessoa quando pertinentes. Preserve sincronização server-side, clipping, peso e continuidade. Estude Fresh Animations, Naturalist, Environmental, Alex's Mobs, Mowzie's Mobs, Snuffles, Ribbits, Creeper Overhaul, Enderman Overhaul, Create, Eating Animation e Better Combat.

Crie dois exemplos representativos originais: criatura articulada e objeto mecânico animado; se necessário item simples. Exporte modelos editáveis e dados válidos. Gere pacotes Nano Banana de texturas correspondentes; se retorno externo indisponível, use assets legitimamente existentes/placeholders rotulados para testes técnicos e não aprove a arte final. Valide pivôs, UV, hierarquia, poses, ciclos, clipping, transições e desempenho no laboratório e MCTest, com frames temporais. Até 3 rodadas técnicas por exemplo, mais apenas por falha crítica justificada. Critérios: autoria e exportação reproduzíveis, contratos de correspondência e UV validados, dois exemplos executáveis quando viáveis, evidências e limitações explícitas. Atualize progresso e commit local específico se seguro. Encerre.
````

---

## PROMPT 5 — VFX profissional (Chat 6, novo, Goal, Sol Extra High)

````text
GOAL: melhorar autoria técnica e composição artística de efeitos para NeoForge 1.21.1, preservando integrações já comprovadas e a política de pintura raster Nano Banana. Consulte marcos 1–4, mc-game-feel, mc-asset-craft, QA e ferramentas existentes. Audite Photon, LowDragLib, Effekseer, AAA Particles, renderização nativa e laboratório. Diferencie instalação, autoria editável, exportação, execução, revisão artística e performance. Use versões verificadas, não repita pesquisas concluídas nem invente suporte.

Ensine e operacionalize composição em camadas, hierarquia, silhueta, contraste, espaço negativo, direção, cor, ritmo, antecipação, impacto, dissipação, materialidade, legibilidade e integração com gameplay. VFX Vanilla+ sutil e cinematográfico sob direção solicitada. Investigue emissores, curvas, alpha, trails, ribbons, beams, ondas de choque, geometria procedural, shaders, ruído, turbulência, orbitais, decals, emissão, dissolve e distorção, classificando o suporte real de cada tecnologia. Não use efeitos em todas as ações por obrigação. Use partículas vanilla quando suficientes.

Photon/LDLib: preserve serialização existente e crie autoria parametrizável de emissores, curvas, materiais e sistemas compostos conforme APIs reais. Effekseer/AAA Particles: preserve exportação compatível; investigue edição de projetos fontes, templates e parametrização confiável. Não manipule binários desconhecidos. Se autoria programática inviável, forneça fontes editáveis e limite documentado. Renderização/shaders e geometria continuam trabalho técnico do Codex. Nano Banana 3 é artista das novas texturas raster, sprites, flipbooks, máscaras artísticas e decals: use mc-art-orchestrator para criar folhas por técnica, ID, frame, dimensão, alpha, pivô, direção, continuidade e paleta; valide ordem e alinhamento, peça correção pontual. Não espere que a imagem por si só implemente movimento temporal ou shader.

Crie 4–6 efeitos originais editáveis e distintos (impacto/poeira, magia/energia, fogo/gelo, trail/beam, água/vento/ambiente, onda geométrica). Prefira cobertura de técnicas, não dezenas de recolorações. Se arte externa não disponível, mantenha placeholders identificados ou recursos existentes permitidos e separe prova técnica de acabamento artístico pendente. Teste MCTest/laboratório, sequências temporais, transparência, câmera, depth, clipping, limpeza, múltiplos emissores, desempenho e sincronização. Escolha stack por qualidade necessária, dependência, performance e manutenção. Limite refinamento inicial a 3 rodadas por efeito, sem loop esperando serviço externo. Critérios: fontes editáveis/parametrizáveis quando viáveis, runtime e evidências reais, seleção correta da tecnologia e bloqueios registrados. Atualize progresso e commit local específico se seguro. Encerre.
````

---

## PROMPT 6 — Áudio e UX (Chat 7, novo, Normal, Terra ou Sol High)

````text
Consulte os documentos de progresso. Implemente o marco 6. Aprimore skills existentes sem duplicar conteúdo.
Áudio: seleção, composição em camadas, envelope, pitch, variação, espacialização, sensação de peso, sincronização com eventos/animações, mixagem e prevenção de clipping/repetição irritante. Aproveite FFmpeg e processamento/síntese programática quando pertinente, sons vanilla/originais/licenciados quando suficientes. Nano Banana é artista de imagens, não gerador de áudio. Verifique no contexto do jogo, não só waveform.
UX: analise jornadas e estados, hierarquia, espaçamento, leitura, contraste, hover, pressed, disabled, foco, tooltips, navegação, acessibilidade, teclas, descoberta e diferentes GUI scales. Estude vanilla, Create Ponder, EMI, JEI, Jade, AppleSkin e Farmer's Delight. Preferir GuiGraphics para simples e LowDragLib se justificar. GPT define wireframe funcional, dimensões lógicas, hitboxes, âncoras, margens e estados; Nano Banana pinta componentes UI separados via manifest/folhas; Codex integra e renderiza textos e valores dinâmicos no código. Não gere screenshots achatadas como UI nem misture densidades sem justificativa. Teste 9-slice/tiling quando aplicável, clipping, contraste, navegação e input em diferentes resoluções/escalas. Se faltar arte externa, teste com recurso provisório explicitamente identificado. Crie exemplos pequenos, reutilizáveis e testes de runtime quando viáveis. Atualize progresso, evidências e limitações e faça commit local específico se seguro. Encerre.
````

---

## PROMPT 7 — Integração, QA e autonomia (Chat 8, novo, Goal, Sol High)

````text
GOAL: integrar os marcos anteriores ao pipeline de mods reais NeoForge 1.21.1. Instale em um projeto consumidor independente (não mod real do usuário). Valide descoberta da nova skill, referências, caminhos Windows com espaços, scripts, instalador, atualização/removal, tarefas Gradle, fixtures e laboratório sem dependências rígidas indevidas. Preserve Jahrome e skills de terceiros. Não modifique instalação global ou outros projetos sem autorização.

Atualize mc-quality-orchestrator com seleção inteligente de skills, modos econômico e qualidade máxima, estado persistido e contratos de aceite. Fluxo: intenção → fatia jogável → inventário e direção artística → geometria/layout/UV técnicos quando necessários → pacotes Nano Banana → retorno → validação/revisão → integração → gameplay/QA → JAR. Paralelize trabalho reversível independente da arte sem perder rastreabilidade. Se houver handoff manual, faça o máximo de trabalho possível e emita estado WAITING_FOR_ART com instrução única, sem fingir entrega final ou gastar Goal aguardando; retome automaticamente após o usuário devolver arquivos e fornecer uma instrução de continuação. Se houver API autorizada, automatize dentro do orçamento explícito; pare com relatório ao atingir limite. Não envie projeto inteiro, informações privadas ou referências sem direito. Não substitua gerador por outro sem consentimento. A ausência de arte é um bloqueio real, não um motivo para gerar textura inferior em silêncio.

Valide MCTest (scripts determinísticos antes de chamadas MCP exploratórias), MCDev MCP (consulta de código/API quando apropriado), GameTests/JUnit, Spark, Gradle Wrapper, runClient/runServer/runData e tarefas reais disponíveis. Teste lógica, assets, registro, cliente/servidor, persistência, inventários, interfaces, modelos/UV, animações, VFX, performance, JAR limpo e regressões. Verifique APIs da versão usando classpath/fontes locais. Mantenha instrumentos de QA fora de produção. Valide bibliotecas opcionais Blockbench, Photon/LDLib, Effekseer/AAA, GeckoLib/AzureLib/player animation, Pillow e FFmpeg conforme pertinência, não instalar tudo para todo mod.

Crie crítica independente proporcional à complexidade, com evidência e defeitos concretos. Para arte raster, corrija via briefing/máscara Nano Banana e preserve hashes de assets aprovados. Para integração técnica, corrija com código e testes. Não declare gameplay divertida ou arte aprovada apenas por autorrelato. Faça knowledge-evolution transformar falhas reproduzíveis em testes/validadores/templates; separar conhecimento universal de projeto. Relatórios compactos, busca seletiva, cache por hash, não repetir capturas/pesquisas.

Demonstre uma fatia pequena em consumidor independente, inclusive pacote de arte e retorno. Se provedor real não estiver acessível, valide round-trip do contrato com fixtures sintéticos e explicite o que não foi testado no Nano Banana. Não marque todos os gates como aprovados artificialmente. Critérios: instalação independente, fluxo reproduzível, regressões essenciais passam, retomada manual comprovável, arte importada e runtime se houver retorno real, evidências e bloqueios registrados. Atualize progresso e commit local específico se seguro. Encerre.
````

---

## PROMPT 8 — Benchmark, otimização e distribuição (Chat 9, novo, Goal, Sol High)

````text
GOAL: validar os benefícios da Art Director Edition, corrigir regressões e preparar atualização distribuível. Consulte todos os marcos relevantes, baseline Git e evidências. Audite skills, instalador, scripts, schemas, relações, distribuição, ferramentas e documentação, sem reescrever o projeto. Corrija bloqueios básicos antes de benchmarks caros.

Compare A: Jahrome sem MQDK; B: Jahrome + MQDK baseline antes desta atualização; C: Jahrome + MQDK atualizado + Nano Banana 3 (manual/API declarada). Preserve modelo de código, esforço, escopo, versões, ferramentas equivalentes onde aplicável, condições de captura e orçamento. C muda também o artista; não atribua todo ganho à skill. Quando viável e útil, faça ablação pequena com Nano Banana + briefing genérico versus Nano Banana + briefing MQDK, mantendo imagens de entrada e modelo equivalentes para isolar a direção artística. Não invente acesso ao provedor ou sessão independente; registre quando não for possível.

Comece com dois desafios inéditos pequenos: uma família item↔modelo↔UI com texturas em dimensões diferentes e uma mecânica com game feel/QA. Se houver orçamento e hipótese concreta, amplie com criatura/rig ou VFX. Limite comparações iniciais a B/C, acrescente A e ablação quando úteis. Não execute dezenas de mods completos. Use critérios prévios, ambientes/sessões independentes e imagens em condições equivalentes. Arte avaliada por comparação cega quando possível: coerência, pixel grid, densidade, materialidade, originalidade, UV, UI, transições e acabamento. Gameplay por execução real, clareza, repetição e decisões; não confundir funcionamento com diversão. Preferir revisão humana para estética quando disponível; declarar limitações de avaliação por IA.

Métricas separadas: tokens do Codex/GPT quando disponíveis, chamadas de ferramenta, tempo, compilações, regressões, iterações, intervenções humanas, número de imagens Nano Banana, imagens rejeitadas por grid, taxa de importação, correções por ID, custo do provedor medido/autorizado e qualidade observada. Não invente preços/tokens. Relate manual vs. API, custo total e bloqueios. Registre diferenças de capacidades e condições. Evite tuning para vencer apenas os exemplos conhecidos; valide correções em tarefa inédita. Mantenha o limite de orçamento e finalize se não houver retorno adicional.

Revise docs/README, guia manual, adaptador opcional, schemas, fixtures, skills, instalador e instruções de migração, incluindo como ativar a skill em projeto consumidor e pacote portátil para ChatGPT. Documente claramente autoria, exportação, validação, integração e limites; não anuncie capacidade artística comprovada se só houver fixtures sintéticos. Preserve fontes/licenças, evidências essenciais e privacidade. Remova redundâncias e conflitos antigos, mantenha SKILL.md compacto. Atualize UPGRADE_PROGRESS com situação de cada etapa e relatório comparativo. Commit local específico se seguro. Não faça push, instalação global ou publicação sem autorização. Encerre após o conjunto inicial de avaliações e correções justificadas.
````

---

## Uso futuro — depois de instalar/atualizar o MQDK no projeto consumidor

Este não é um marco de implementação do kit. É um modelo curto para um novo mod, depois de validar a atualização. Use no chat do Codex aberto na raiz do mod consumidor. Em projetos ambiciosos, use Plan para escopo e Goal com critérios limitados, conforme necessário.

```text
Use o MQDK Art Director Edition em qualidade máxima. Desenvolva [IDEIA DO MOD] para NeoForge 1.21.1. Preserve minha visão criativa. A direção é [Vanilla+ ou outra]. GPT é o diretor artístico: analise o projeto, selecione referências, planeje famílias de assets, gere as folhas pixel-perfect com IDs e prompts por componente para Nano Banana 3. Nano Banana deve produzir toda nova pintura raster; não desenhe substitutos em silêncio. Modele, programe, teste e integre tecnicamente os assets aprovados. Utilize handoff manual agrupado por padrão; só use API se eu configurar e autorizar. Avance na implementação independente da arte, preserve o progresso e entregue o pacote completo se precisar de meus retornos. Valide dentro do Minecraft e gere o JAR final quando todos os gates essenciais forem atendidos.
```

Se estiver no ChatGPT comum para dirigir/revisar a arte, envie o pacote portátil produzido pelo Codex. A skill local não deve ser presumida instalada nesse ambiente. Depois de obter a saída do Nano Banana, preserve o PNG original, mantenha os nomes por lote e retorne ao Codex no projeto do mod:

```text
Receba os PNGs do lote artístico [ID/revisão]. Use o manifesto original e mc-art-orchestrator para analisar cada ID, verificar grade, dimensões, alpha, correspondências item/modelo/UI e estilo. Importe somente o que passar; gere pacotes de correção focalizados para o restante, preservando as regiões aprovadas. Continue os testes in-game e reporte bloqueios reais.
```

## Fontes técnicas para conferir durante a implementação

- Repositório MQDK: https://github.com/toinsql/mqdk-agent-skills
- Skill art-direction: https://github.com/toinsql/mqdk-agent-skills/blob/main/.agents/skills/mc-art-direction/SKILL.md
- Skill asset-craft: https://github.com/toinsql/mqdk-agent-skills/blob/main/.agents/skills/mc-asset-craft/SKILL.md
- Skill quality-orchestrator: https://github.com/toinsql/mqdk-agent-skills/blob/main/.agents/skills/mc-quality-orchestrator/SKILL.md
- Jahrome: https://github.com/Jahrome907/minecraft-agent-skills
- Nano Banana 3: https://docs.cloud.google.com/gemini/platform/models/guides/gemini-nano-banana-3
- NeoForge 1.21.1: https://docs.neoforged.net/docs/1.21.1/
- Avaliações de skills: https://developers.openai.com/blog/eval-skills

**Limite desta especificação:** os prompts foram escritos a partir da conversa, da versão pública do MQDK e da documentação do provedor. Não foram executados no seu PC, não instalam nenhuma skill e não demonstram a precisão interna do Nano Banana 3. O objetivo é testar essas capacidades e não presumir que funcionam. As dimensões e quantidades exemplificadas são defaults de projeto, ajustáveis sob o contrato técnico. O fluxo manual requer envio/retorno humano; o fluxo API exige acesso e orçamento próprios.


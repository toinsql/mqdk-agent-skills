# Changelog

## 0.3.0 · Art Director Edition (candidata local)

- A distribuição inclui os fixtures de rigs e VFX e restringe a seleção aos caminhos rastreados e às oito skills canônicas. O instalador aceita a migração de sete e atualiza a versão mesmo quando os bytes das skills coincidem.
- A validação do manifesto rejeita destinos raster concorrentes e estados ligados a outro controle antes da pintura. Recortes disjuntos no mesmo atlas EDIT continuam permitidos. [Avaliação e limites](docs/avaliacao-ade.md)

- A [prensa do marco 6](evals/marco-6/README.md) ganha variação de pitch na trava, previsão de rendimento, espera pelo servidor e prova posicional. As skills incluem jornada de UX e medição do pico decodificado.

- O [laboratório de VFX](fixtures/vfx/README.md) adiciona cinco efeitos editáveis, verificação do playback, comparação de frametime e uma folha de briefing para Nano Banana 3.

- O adaptador Blockbench cria rigs de cubos e reedita chaves de rotação. A [ave e o sinalizador](fixtures/rigs/README.md) ligam fontes editáveis, contratos UV, pacotes Nano Banana 3 e testes temporais no laboratório.

- O handoff manual de Nano Banana 3 inclui índice de prompts e folhas autorizadas por lote, nomes de devolução e mensagem para acompanhar o upload feito pelo usuário no ChatGPT. Os prompts pedem PNG RGBA com fundo transparente real na primeira geração e nas correções.
- `art_return.py` ingere PNGs por lote com proveniência e validação da grade, monta revisão e correção localizada, e aplica a importação NeoForge mediante dry-run por hash, backup e rollback. O fluxo de aprovação registra o JAR e a evidência da versão integrada. A CLI também prepara o envio opcional ao Google Cloud sob consentimento.

- `mc-art-orchestrator` centraliza direção e crítica artística. A CLI monta inventários por ID, folhas alinhadas, máscaras, prompts e ZIP reproduzível para Nano Banana 3, com revisão localizada e prévia de API.
- As skills de design e game feel passaram a exigir cenários prévios, comparação proporcional de alternativas e evidência temporal do feedback. O marco 1 inclui uma fixture determinística da prensa de junco.
- O exportador público inclui `VERSION`, e o CI exercita instalação real, atualização e remoção fora do checkout.
- A direção visual explícita prevalece sobre o padrão Vanilla+. A ficha conserva as âncoras, capturas em jogo e hashes da arte final.
- O piloto ganhou estados textuais e ativação da prensa pelo teclado, sinais sonoros distintos para início e conclusão, e um cenário de rejeição, repetição e reabertura.
- Cenários MCTest podem agir em widgets por ID e exigir arquivos novos específicos para comprovar playback.
- Autoria e playback de duas variantes em Photon e Effekseer. O laboratório usa um medidor de cobre original com rig GeckoLib, exportação de geometria e clipes pelo Blockbench e um gesto PAL carregado por recurso.
- O benchmark congela os insumos do avaliador e suporta a rodada B/C/D com Jahrome, MQDK de base e MQDK candidato. A grade verifica o JAR original separadamente do rebuild.

- Aprovação Vanilla+ obrigatória por família de textura, com duas âncoras instaladas, biblioteca, comparação em escala real e capturas em jogo. A conferência valida cobertura e hashes do JAR final. O comparador inclui atlas retangulares e percentis de cinza.
- Refiz a arte do piloto e do laboratório com revisão em cliente, incluindo lebre, junco, ferramentas, alvenaria, prensa, partículas e menus. Foram criadas versões revistas dos itens de navegação e da ração em cópias dos mods avaliados.
- Adicionei as observações do PixelGPT e referências de pixel art, e conectei termos comuns como lebre, planta, GUI e lingote às especialidades do catálogo.

- Benchmark Windows para comparar configurações do Codex em sessões descartáveis, com MDK NeoForge 1.21.1, gates independentes e um mod de calibração jogável.
- Cenários MCTest reabrem seu próprio save, executam ações reais e localizam loot por item. A verificação do JAR detecta o cache de datagen empacotado.

- Biblioteca por especialidade com fichas, procedência, versões e evidências de implementações.
- Texturas Vanilla+ com Minecraft 1.21.1 como critério obrigatório. Consulta de assets locais, comparador e verificação de packs, receitas e áudio da versão.
- Revisão Vanilla+ a 1× com fundos claro e escuro, cinza e mosaico 3×3. A família de liga do laboratório usa mapas editáveis de texels.
- Comparação de silhuetas de itens por máscara de alfa na grade nativa. O lingote do laboratório segue a projeção comum dos lingotes vanilla, com chanfros próprios e planos redesenhados.
- Laboratório visual NeoForge independente com captura de cenas, comparação de escalas GUI, recarga de recursos e ensaios de arte e produção de itens.

- A consulta de compatibilidade 1.21.1 da skill de QA passou a verificar classes e sobrecargas exatas, barramentos de eventos, recursos instalados e dependências resolvidas. A implementação reutiliza um índice local sob demanda.
- O fixture compila exemplos de payload C2S e key mapping no cliente físico durante a verificação Gradle.

## 0.2.0

- Autoria automatizável com codecs do Blockbench, exportação Effekseer, mídia FFmpeg e prévia com texturas locais.
- Pins e sondas de execução NeoForge para Photon, LDLib2, AAA Particles, GeckoLib, AzureLib e PAL.
- Laboratório de cliente com cenários MCTest, perfil spark salvo e resumido offline e consulta MCDev MCP real.
- Sete casos JUnit complementam os GameTests. A documentação reúne provas, custos e limites por ferramenta.

## 0.1.0

- Sete skills e um perfil NeoForge 1.21.1 com consulta ao Gradle, API local e referências de implementação e renderização.
- Scripts de processamento de assets, validação estática e do JAR, integração opcional e provas em instâncias descartáveis.
- Processo de instalação reversível, rubricas de avaliação e fixture NeoForge com GameTests.

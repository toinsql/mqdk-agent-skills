# Evidência do marco 4 em 14/12/2026

Comandos completos no [roteiro](README.md). Área de execução local em .mqdk-work/e04. Java 21, NeoForge 21.1.268, Mojang Official Mappings, cliente de desenvolvimento, MCTest 1.21.1.1, seed 617 e janela 960×540. As fontes, testes e referências novos formam um commit isolado. A reprodução completa requer também o estado local dos marcos anteriores, em especial o adaptador blockbench.mjs com suporte a mqdkRig e --pose, art_pack e visual-lab.

| Verificação | Resultado |
| --- | --- |
| Blockbench via Chromium | 6 e 5 cubos com um ciclo por projeto. Comparação de pais, pivôs, retângulos orientados, chaves lineares e tempos entre especificação, editável e exportações. Os dois projetos abrem sem plugin. |
| bake.py e sweep.py | 36 e 30 faces exclusivas em 64×64. 161 amostras por rig a cada 0,25 tick, sem cruzamento do chão ou interseção volumétrica entre peças independentes. O teste usa eixos separadores no plano de movimento e intervalos no eixo fixo. Ignora pares pai e filho e não cobre todas as poses de blend. |
| Primeira rodada | O primeiro controlador expirou antes de o cliente ficar pronto, sem executar etapas. Reconexão à mesma sessão passou em shots/report.json. Notificações sobre o braço e superfície coincidente na pata. A captura de cancelamento já mostrava peso zero. |
| Segunda rodada | Pivô e altura de ambas as patas passaram de 5 para 4. Nova câmera, controle de mensagens, pico fixo antes de cancelar. O comando handoff.py .mqdk-work/e04/send --verify rejeitou o lote antigo. Reexportação e verificação em nano passaram. |
| Gradle e MCTest | build runClient passou nas duas rodadas. second.log e final/report.json registram a última com 19 passos. Oito capturas em final e folha local sequence.png. Repouso, antecipação, pico e recuperação nos ticks 0, 4, 12, 24. Capturas ao vivo em 13 e 22 separadas por mais de dois ciclos. Cancelamento com peso de 15% e retorno a 0%. ImageChops.difference em RGB com recortes [30,60,450,460] e [500,60,900,460] encontrou mudança nas seis capturas intermediárias e nenhuma no retorno. |
| Custo da dupla | Cinco janelas de 120 frames com 195523, 106730, 111500, 85131 e 70130 ns por frame no trecho de amostragem, submissão e flush da GUI. FPS instantâneo registrado entre 59 e 60. Não isola GPU, servidor ou carga com muitas entidades. |
| Verificação do kit | uv run --no-project --with-requirements requirements-test.txt python -m unittest discover -s tests -v passou 70 testes em 118,2 s. uv run --no-project python evals/run.py cobriu 9 casos e 8 entradas. validate_assets.py sobre o JAR com --external apontando para client-extra-aka-minecraft-resources da versão retornou zero erros e avisos. |
| Seleção de runtime | javap sobre GuiGraphics e ModelPart, leitura das faces no ModelPart.java resolvido e conferência dos descritores e classes nos JARs locais GeckoLib, AzureLib e PAL. Os testes de cache e playback de Orbit e PlayerBrace são do marco anterior. Nenhuma dessas bibliotecas foi adicionada ao laboratório. |

## Revisão visual provisória

A cunha do bico e a cauda mudam de direção sem mover os pés. Na máquina, placa e braço mantêm leitura separada até o pico. A luz da GUI diferencia faces, com sombra forte no lado do poste. Os pontos brancos são marcas técnicas de orientação. Material e encaixe em cena vanilla aguardam pintura e iluminação do mundo. Os exemplos são modelos nativos executáveis na bancada de GUI. Não há registro de mob, bloco funcional, marcha, ação do jogador ou teste de rede entre dois clientes. O servidor controla a seleção do estado e o cliente mede a fase a partir da recepção.

## Identificação local

- JAR do laboratório com placeholders, SHA-256 598B90A99EC4B202F01CC38027E78C4DCBCAEB9BF0CCE7542E9A89A3D1D83899.
- nano/reedling/reedling.zip, SHA-256 6A0EF5076F956BC04ED0D7483C1E9B525A1370D7F7549AF6D857137319D97ED5.
- nano/semaphore/semaphore.zip, SHA-256 5052C30D5F1F8E0A2BBA8143E38CF5F002A58F818AB433FC9260991ACE099755.

Nenhuma transmissão ao provedor. Pintura e aprovação artística pendentes.

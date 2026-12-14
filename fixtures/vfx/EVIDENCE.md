# Verificação do marco 5 · 14/12/2026

Dois passes locais, seed 617, mundo plano integrado, 960×540, Java Temurin 21.0.12.1, Minecraft 1.21.1, NeoForge 21.1.268, ModDevGradle 2.0.149. Usamos o [roteiro](README.md) em .mqdk-work/e05/r1 e r2. A primeira rodada usou timeout 130 e o cenário anterior ao refinamento. Os comandos do README reproduzem a segunda rodada. A instalação local já continha o replay externo e o fluxo de arte dos marcos anteriores. São pré-requisitos da bancada. Nenhum JAR externo, binário de efeito ou pixel vanilla integra o commit.

## Auditoria

- **Instalação.** Os perfis em verified-mctest-mods carregaram no cliente. MCTest 1.21.1.1 criou e encerrou mundos descartáveis. O relatório do cliente não registrou sondas falhas. O laboratório visual de resource packs continua útil para texturas e reenquadramento. A prova abaixo usa externalTools para ter o classpath completo e comparar os três caminhos no mesmo processo.
- **Autoria.** Inspeção local por `jar tf` e `javap -classpath` no Photon 2.2.9 com LDLib2 2.2.43, leitura dos exemplos XML distribuídos com o editor 1.70e e confronto com os exportadores existentes. [Matriz por técnica](../../.agents/skills/mc-quality-assurance/references/neoforge-1.21.1/vfx.md). A skill instalada minecraft-neoforge-vfx cobre âncoras, receitas e profundidade. O complemento trata da releitura de curvas e materiais, dos dois formatos e da prova comum. Prevalece o pintor Nano Banana 3 do repositório.
- **Exportação.** Os dois orbit originais mantiveram a verificação. Prism gravou e releu três emissores incluindo os parâmetros de curva, material, cor, atraso, taxa e duração. SHA-256 do último prism.fx local `8f82fa9dcba59959e9aa9cdc9b223a2e8d7644df05120651d256eb677b160a0e`. O editor gerou contêineres EFKE de 2374 e 2382 bytes na segunda rodada. AAA Particles 2.0.0 leu o curto diretamente sem texturas externas e tocou ambos pelo registro. Não foi testada reedição visual no editor.
- **Execução.** MCTest passou 48 passos em r1 e 55 em r2. A prova final está em r2/review, com scenario/report.json, scenario/stage.csv, scenario/*.playback, game/mqdk-external/report.json e client.log. A rejeição simulada no tick 106 não gerou sucesso. O Photon emitiu nos ticks 427, 683, 748 e 803, iguais aos quatro marcadores. Houve destruição confirmada em 515, 695, 759 e 885. A interrupção próxima ocorreu após 12 ticks. As duas variantes AAA começaram nos ticks 515 e 604, alinhadas ao respectivo bloco. Isto mede o cliente após replicação. Não há prova de reconciliação multiplayer, descarte ao trocar dimensão ou ausência de vazamento em sessão longa.
- **Diagnóstico.** Em ambas as cargas AAA o log registrou GL_INVALID_ENUM de glGetIntegerv, severidade alta. O mesmo diagnóstico acompanha as cargas em .mqdk-work/creative-upgrade/effect-review-v3/client.log, anterior a este trabalho. Há também avisos de uniforms no reload. O playback visível não resolve o erro. Isole a carga AAA com instrumentação GL antes de recomendar produção.
- **Desempenho.** r2/review/frames.json contém intervalos de RenderFrameEvent.Post, sem screenshots dentro das janelas. Em 106 ticks desligado houve 528 amostras, mediana 9,933 ms e p95 12,1945 ms. Com oito emissões nativas por tick em 105 ticks houve 517 amostras, mediana 9,7859 ms e p95 13,2322 ms. Uma comparação em ordem fixa, sem estimativa causal. O custo de GPU, carga de muitos jogadores e comparação isolada Photon versus AAA permanecem sem medição.

## Crítica da sequência

Abra r2/review/sequence.png e os originais em scenario. Rise e fall nomeiam tentativas de captura com esperas de 80 e 300 ms. Cada RPC acrescenta latência. Não são amostras com idade travada.

| Família | Forma, luz, material e encaixe observados |
| --- | --- |
| Torrão | A massa escura se divide acima do bloco. A fumaça clara sobe e as lascas caem. O contraste com o céu é forte. Falta fundo escuro. |
| Geada | O arco frio fecha no alto. A centelha final ainda aparece em frost-clear. A janela não comprova o desaparecimento completo naquele instante. |
| Fio solar | A cabeça quente avança e deixa lacunas na curva. A silhueta se desfaz sem linha permanente. Não equivale a um feixe sólido. |
| Prisma | Na primeira rodada o branco se fundia em faixa. De quatro para uma emissão de faceta por tick, escala 0,27 para 0,16. Os vazios agora separam violeta, branco e ciano. De perto ainda cruza a mira. A parede ocultou o efeito. O perfil mostra a elevação e o chat invade a base. Sem nuvem visível em cancelled e clean após recarga. |
| Pulso | Havia corte da base pelo bloco. Elevar 0,65 no XML separou os dois contornos e expôs o centro transparente. A versão longa sustenta o eco maior. O cobre perde contraste no céu durante o fade. |

**Arte pendente.** V001 usa spark_2 provisório. A grade privada mostrou generic_3 fragmentado e spark_2 com núcleo claro. TARGET, MASK e PREVIEW conferidos em .mqdk-work/e05/send/prism/r01. O pacote só solicita a faceta. Sem PNG devolvido, aprovação visual final, revisão de paleta em fundos alternados ou prova de continuidade da pintura. Câmera próxima e parede cobrem a cena Photon, sem varredura do plano próximo ou matriz de transparência entre backends.

## Regressão

- `uv run --no-project --with-requirements requirements-test.txt python -m unittest discover -s tests -v` passou 73 testes, incluindo três testes de VFX. Log local em .mqdk-work/e05/tests.log.
- `uv run --no-project python evals/run.py` cobriu 9 casos e 8 entradas de skills. Log local em .mqdk-work/e05/eval.log. Essa contagem não mede qualidade artística.
- `uv run --no-project --with pillow python fixtures/vfx/review.py .mqdk-work/e05/r2/review` verificou os traços e montou a sequência com 26 capturas.

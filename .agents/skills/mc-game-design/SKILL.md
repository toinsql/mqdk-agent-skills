---
name: mc-game-design
description: Projete ou refine loops, progressão, economia, balanceamento e descoberta em mods Minecraft. Use para decidir o papel de uma mecânica no survival, seu custo e como medir sua diversão e clareza.
---

# Design de jogo

Comece pelo que o jogador deseja fazer e pelo contexto vanilla em que encontrará a novidade. Descreva uma situação concreta com estado inicial, decisão, custo, resposta e consequência. Prefira fazer o sistema interagir com blocos, inventário, movimento e recursos que já tenham significado para o jogador.

- Faça o loop caber numa frase com verbo, resultado e motivo para repetir. Em seguida descreva o que muda entre a primeira e a décima execução. Se a mudança for apenas duração, examine o custo de repetição.
- Introduza uma pista antes de exigir a ação. Estabeleça a recompensa inicial, a expansão do loop e uma escolha que permaneça interessante depois de dominada. Examine se a recompensa cai antes de o jogador precisar dela ou invalida um recurso já valioso.
- Compare estratégias em contexto. Uma opção segura pode custar tempo e uma arriscada pode poupar material. Se uma opção sempre dominar no mesmo contexto, ajuste o benefício ou a condição de uso.
- Defina o orçamento a partir de uma referência vanilla: tempo para primeira utilização, materiais consumidos por ciclo, esforço para recuperar de falha, taxa de recursos e efeito sobre a progressão. Calcule extremos de sorte, eficiência e escala multiplayer.
- Revise pistas em diferentes distâncias, leitura sem áudio, distinção sem depender apenas de cor, controle com teclado e recuperação de interrupções. Preserve a direção criativa do usuário.

Documente as hipóteses e use [a ficha de cenário](templates/cenario.md) para reproduzir um caso inicial, um de domínio e um caso de abuso ou frustração. Compare as medidas de execução antes de ajustar valores. Registre diferenças entre intenção, observação e revisão.

Para a prova inicial, preserve recursos existentes ou use placeholders provisórios. Encaminhe raster autoral a [mc-art-orchestrator](../mc-art-orchestrator/SKILL.md) com o cenário e o papel de cada peça.

Recupere um caso de [sobrevivência, interação ou exploração](../mc-art-direction/references/biblioteca/README.md) quando precisar de um comparador. Use `references.py search progressao sobrevivencia --view gameplay` na skill de arte e extraia uma hipótese mensurável.

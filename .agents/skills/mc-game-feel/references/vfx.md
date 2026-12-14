# Composição de efeitos

Antes de desenhar, complete “quem observa precisa perceber ___ para decidir ___”. Se a pose, o som e a mudança de estado já resolvem a leitura visual, omita o passe. Comece com uma partícula existente junto da causa. Justifique cada camada extra por uma informação diferente.

## Partitura por ação

Registre ID, público, sinal autoritativo, âncora e orientação local, fase, atraso, vida, quantidade máxima, curva, dimensão em blocos, material, alpha, profundidade e saída. Exemplo para confirmação de um cristal, com idade em ticks a partir da confirmação local do estado:

| Camada | Início e janela de emissão | Vida individual | Decisão visual |
| --- | --- | --- | --- |
| Semente | 0 a 5 | 6 | Violeta baixo, 18 cm de escala nominal, prepara a abertura abaixo do pivô. |
| Faceta | 4 a 11 | 8 | Uma ponta clara por tick, vazios laterais. Pico óptico da abertura. |
| Lascas | 7 a 19 | 13 | Ciano menos opaco, acima do contato, encolhe cedo. |

A abertura acima é uma consequência estética. Se o evento exigir resposta imediata, coloque o pico no contato e antecipe apenas com uma pista reversível. Registre a escolha na [timeline](timing.md). Um emissor pode parar enquanto as últimas partículas ainda vivem. Orce até o último nascimento mais a vida, com margem para o frame de coleta. Ao cancelar, interrompa a fonte e destrua apenas instâncias próprias. Na reentrada, deduplique por execução e batida. Evite disparar de novo ao reconstruir o mundo ou o renderer. Contabilize jogadores simultâneos e aplique limite por distância antes de alocar.

## Desenhar a leitura

1. Faça primeiro a silhueta em cinza. Desloque o acento na direção da força. Deixe um corredor até a mira, o alvo e a borda perigosa. Confira a câmera do emissor e a do observador. Uma onda de dano precisa corresponder ao raio real durante a janela ativa.
2. Reserve o maior contraste a uma batida. Para Vanilla+ preserve escala de texel próxima ao bloco, grupos pequenos, degraus de valor e luz do ambiente. Separe o chão pesado com fragmentos e queda, gelo com convergência angular, energia com arcos rápidos. Evite usar troca de matiz como único código.
3. Ajuste a curva no tempo normalizado. Comece com ataque curto, sustente só pela janela útil e retire primeiro o brilho, depois a massa. Desloque a cauda em relação ao núcleo. Ruído lateral deve ser menor que a largura da forma principal. Se perder direção, retire turbulência antes de aumentar brilho.
4. Quando houver direção cinematográfica, aumente primeiro o alcance do arco e a separação temporal de primeiro plano, foco e fundo. Experimente um passe emissivo ou refração localizada com opção de reduzir intensidade. Confira leitura sem flash, tremor, áudio ou cor. Evite cobrir HUD e esconder o próximo aviso.
5. Siga o pivô do rig após interpolação, uma única vez por espaço de coordenadas. Para trilhas, amostre por distância, limite segmentos, descarte saltos de teleporte e afine a cauda por idade. Para feixes, fixe origem e término no contato validado, teste profundidade e encerre quando perder a origem. Para marcas de superfície, alinhe à normal e teste conflito de profundidade e arestas.

## Pintura e prova

Use [mc-art-orchestrator](../../mc-art-orchestrator/SKILL.md) para novas folhas por técnica. Dê ID próprio a sprite, flipbook, máscara artística ou decal. Registre dimensão, margens, direção, alpha, pivô local e retângulo por quadro, ordem, duração e rampa. Nano Banana 3 pinta. O código dirige idade, recorte, malha, mistura, ruído e shader. Preserve os pixels aprovados e restrinja correções ao ID e quadro com defeito. Verifique em 1×, cinza, claro e escuro com [mc-asset-craft](../../mc-asset-craft/SKILL.md).

Compare desligado, isolado e combinado com câmera e carga fixas. Observe entrada, pico e saída em sequência. Fotografe também obstrução, ângulo rasante, corte pelo plano próximo, interrupção e retorno ao controle. Teste sobreposição de transparências, incluindo a ordem inversa, e confira a restauração do estado de render. Separe custo de preparação e reprodução, amostre p50 e p95, repita janelas alternadas e marque GPU ausente quando não instrumentada. Limite a três rodadas iniciais por efeito. Registre o que ficou pendente.

[Escolha de tecnologia e evidência NeoForge 1.21.1](../../mc-quality-assurance/references/neoforge-1.21.1/vfx.md)

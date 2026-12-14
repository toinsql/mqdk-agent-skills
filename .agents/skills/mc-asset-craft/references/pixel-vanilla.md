# Pixel art Vanilla+ na grade nativa

Use os critérios abaixo para orientar o Nano Banana 3 e criticar suas imagens. Leia as instruções de desenho como requisitos do briefing por ID. GPT/ChatGPT especifica as correções na grade. Comparação, recorte e ampliação ficam no pipeline determinístico. [Fluxo de arte](../../mc-art-orchestrator/SKILL.md)

Comece com dois assets vanilla 1.21.1 de mesma função. Abra os PNGs do JAR local. Um lingote de ferro informa como os três planos aparecem no inventário. Cobre e ouro informam o intervalo de cor e brilho entre metais. Um bloco de ferro ou de cobre informa como a superfície se repete. Leia textura e modelo juntos quando o ângulo vier do modelo.

## Silhueta sem cor

1. Compare primeiro as âncoras entre si com `compare --review shape`. Se a família compartilha a mesma máscara, use a projeção e as proporções comuns como convenção. Se as máscaras variam, separe o que identifica o uso do item do que diferencia seus tipos. Um lingote, uma pepita e um metal bruto pedem âncoras diferentes.
2. Esboce os cantos, o eixo longo, a extremidade curta e a espessura na grade nativa. Desenhe o topo e a base como arestas da mesma projeção. Agrupe seus degraus para manter o ângulo aparente e corte os cantos no ponto em que a face muda. Confira as margens nos quatro lados do slot.
3. Sobreponha o esboço à âncora sem recentrar ou redimensionar. Azul mostra onde a âncora ocupa mais espaço. Âmbar mostra onde o esboço cresceu. Um pixel num chanfro pode caracterizar a fundição. Uma faixa inteira numa aresta indica mudança de inclinação, espessura ou enquadramento. Caixas e áreas iguais podem esconder diferenças nessas três dimensões.
4. Julgue a máscara a 1×. Quando a forma estiver legível, marque os encontros entre faces com massas distintas de cinza. Confira se a linha interna acompanha a aresta externa correspondente. Se os volumes parecem arredondados apesar de um contorno convincente, ajuste a divisão dos planos antes de retocar a paleta.

No Minecraft 1.21.1, ferro, cobre, ouro e netherita ocupam os mesmos 135 texels do slot de 16 × 16. O dorso forma grupos de três texels por linha na subida para a direita. A extremidade esquerda abre para a face curta, e a base recua em degraus sob a face longa. A liga do laboratório segue essa construção. Um rascunho mais grosso estendeu a base e aproximou a leitura de um bloco. Outro adiantou o ombro e deixou a ponta inclinada demais. A versão escolhida mudou dois texels nos chanfros da direita em relação à máscara de referência. Seu material é definido pela paleta, pelo bisel e pela separação dos planos. Use essas medidas para investigar esse molde e consulte as âncoras locais para cada nova família.

Nas pepitas da mesma versão, a de ferro é mais larga que alta e a de ouro é mais alta que larga. Ambas usam bem menos do slot que um lingote. Para uma nova pepita, preserve a escala reduzida e escolha a inclinação mais coerente com o fragmento.

## Requisitos de desenho no briefing

1. Transfira a silhueta aprovada para o sprite editável com as massas de cinza de cada face. Faça um primeiro passe em cinza. Se o item parecer plano, separe a luz dos planos e a oclusão dos encontros antes de refinar a paleta.
2. Coloque uma massa de valor por plano. Use a maior área de luz dentro da face iluminada e concentre a cor mais clara no encontro de duas faces ou no ponto que comunica a função. A sombra de contato fica nas arestas oclusas. Nos materiais difusos, deixe os realces mais largos e menos intensos.
3. Use grupos de dois ou mais texels para formar luz, relevo e desgaste. Desenhe degraus que acompanham a aresta e mude o passo quando a superfície muda. Reveja qualquer pixel isolado em zoom. Reserve os isolados para detalhes que leem a 1×, como uma ponta brilhante ou um olho. Compare a distribuição de pontos na própria família vanilla.
4. Use uma rampa por material com sombra, meio-tom, luz e transições onde a geometria pedir. Mude o matiz com intenção. Para bronze quente, compare sombras castanhas e violáceas com luz de mel. Distribua os tons em áreas de tamanhos variados. Compare a rampa e a ocupação das cores com as da família vanilla. Conte cores para investigar valores comprimidos, chapas de cor ou ruído. Avalie na imagem o que cada cor faz. Em blocos, teste mosaico 3×3 e os encontros das juntas. Em animação, leve a variação ao componente móvel ou luminoso.
5. Compare conceitos pela leitura e pelo material. Se o retorno falhar, peça ao Nano Banana 3 uma correção localizada nas bordas, planos, grupos de texels ou área transparente. Conserve o PNG original e a revisão derivada com o manifesto.

| Se a revisão mostrar | Corrija na fonte |
| --- | --- |
| Contorno com a mesma força em toda a volta | Varie a força da borda conforme o plano e a fonte de luz. |
| Faixa diagonal perfeitamente reta, brilho espelhado ou degradê em todo o volume | Refaça os grupos de luz na grade. Conserve planos grandes e ordene as interrupções pela geometria. |
| Parede que vira um xadrez de molduras ou uma única diagonal de alto contraste | Reduza o contraste da junta e distribua manchas internas de tamanhos diferentes. Confira ao lado de duas superfícies vanilla. |
| Forma legível só ampliada ou só pela cor | Mude a silhueta ou a separação de valores. Confira em tamanho real, em cinza e nos fundos claro e escuro. |
| Face de pelo com um único preenchimento | Agrupe tom do dorso, ventre e bochecha. Atravesse a costura de UV, compare em perfil e confirme olhos e focinho na frente. |
| Cultivo com hastes repetidas e altura como única diferença | Varie massa, inclinação, pontas e espaços vazios. Mostre folha dobrada antes da espiga madura. Revise lado a lado com a cultura vanilla e sobre terra. |
| Menu parece um painel genérico | Refaça o chanfro de um texel e a profundidade dos slots. Use a direção entrada → processo → saída e movimento só para o progresso. Confira texto, estados e controles em escala de GUI 1 e 2. |

## Comparação

Abra as folhas a 100% para que 1× corresponda a um pixel de tela por texel. Os comandos partem da raiz do repositório.

~~~powershell
$v = '.agents/skills/mc-asset-craft/scripts/vanilla.py'
$r = 'fixtures/visual-lab-1.21.1/src/main/resources/assets/mqdkart/textures'
uv run --no-project --with pillow python $v compare --review shape --out .mqdk-work/forma-lingote.png assets/minecraft/textures/item/iron_ingot.png assets/minecraft/textures/item/copper_ingot.png "$r/item/alloy.png"
uv run --no-project --with pillow python $v compare --review item --out .mqdk-work/lingote.png assets/minecraft/textures/item/iron_ingot.png assets/minecraft/textures/item/copper_ingot.png "$r/item/alloy.png"
uv run --no-project --with pillow python $v compare --review tile --out .mqdk-work/painel.png assets/minecraft/textures/block/copper_block.png assets/minecraft/textures/block/iron_block.png "$r/block/alloy_panel.png"
~~~

Primeiro julgue a leitura em tamanho real e no contexto. Use o zoom por vizinho mais próximo para explicar o que corrigir. Em `--review shape` a primeira imagem é a âncora e todo texel com alfa acima de zero participa. No JSON, `bounds` usa os limites direito e inferior exclusivos. `--review layout` mantém texels de atlas retangulares, UV, GUI e partículas pequenas. `gray_10_50_90` informa percentis de cinza da área visível e orienta o diagnóstico de sombras e luz. Para uma faixa de animação, use um recorte do frame a comparar. A aceitação do estilo vem do exame das referências juntas e da captura dentro do jogo.

No [laboratório visual](../../../../fixtures/visual-lab-1.21.1/README.md), o [desenho editável](../../../../fixtures/visual-lab-1.21.1/pixel_art.py) coloca o brilho do metal na borda entre planos, combina manchas internas de diferentes tamanhos no painel e move os valores da lente durante o pulso. Compare inventário, mão, item caído e blocos de perto e à distância usual. Registre a aprovação com a [ficha](../templates/revisao-vanilla.md).


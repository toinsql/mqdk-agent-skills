# Revisão Vanilla+ do MQDK

A revisão cobre o laboratório visual, a arte do Vale do Junco e as texturas de marca de trilha, massa e ração dos dois exercícios do benchmark. Minecraft 1.21.1 padrão foi a referência visual. O cliente usou NeoForge 21.1.268, Java 21 e MCTest 1.21.1.1. A arte anterior e as medições do benchmark continuam disponíveis no [relatório original](benchmark-1.21.1.md). As versões revistas foram produzidas depois das medições.

O relato registra as provas históricas do laboratório. Em novos trabalhos, GPT/ChatGPT conduz a crítica por ID e Nano Banana 3 pinta o raster. [Entrada de orquestração artística](../.agents/skills/mc-art-orchestrator/SKILL.md)

## O que mudou nas skills

1. Abra duas âncoras da instalação local e uma referência da biblioteca antes de desenhar. Registre o que elas informam. A busca entende termos como lebre, cultivo, GUI e lingote.
2. Resolva forma, luz e material na grade real. Compare em cor e cinza. Use mosaico para blocos, UV e poses para entidades, estágios para cultivos, as duas escalas de GUI e o efeito no mundo para partículas. Refaça arte que falha ao lado das âncoras.
3. Abra as capturas finais e confira se o arquivo que foi revisado é o que vai ser empacotado. A ficha exige aprovação de forma, luz, material e encaixe. O verificador registra a cobertura e detecta textura trocada ou evidência faltante. Entregue as capturas junto do resultado. [Ficha e comando](../.agents/skills/mc-asset-craft/templates/revisao-vanilla.md)

O modelo Aurora Item 16px V1 do PixelGPT mostrou seletor separado para referências de estilo, forma, imagem-base e paleta. A tentativa como visitante exigiu acesso Premium no Aurora e nível 1 no modelo básico. O fluxo local aproveita a divisão entre encaixe na grade e desenho de material. A comparação também usou a entrevista de Jasper Boerstra sobre a atualização de texturas, o guia de estilo do Blockbench e o trabalho de Cure sobre grupos de pixels. O recurso editável ficou em mapas de texels e o LibreSprite preservou todos os canais do marcador em uma ida e volta PNG → ASEprite → PNG. [Pesquisa e procedimento](../.agents/skills/mc-asset-craft/references/conceitos-gerados.md)

## Correções revisadas em jogo

| Família | Mudança observada | Referências |
| --- | --- | --- |
| Lebre | Dorso com manchas, ventre mais claro, olhos separados e focinho rosado. Frente, perfil e salto ao se aproximar da espiga. | Coelho marrom e coelho malhado vanilla. Guia de orgânicos e variantes de fauna. |
| Junco | Oito estágios pintados com folhas quebradas e espaço entre hastes. O estágio 6 tem espigas verdes e o 7 tem o grão âmbar. O conjunto também foi verificado na colheita. | Trigo e cenoura vanilla. Leitura de cultivos e ingredientes em Farmer’s Delight. |
| Marca de trilha | A marca passou para uma placa com dois planos de borda e seta escavada. Foi comparada em escala nativa com as três saídas anteriores e vista no inventário, mão e chão. | Bússola, relógio e moldura de item vanilla. Guia de materiais. |
| Prensa | Madeira de tábuas e boca metálica. A interface usa chanfros de um texel, encaixes no cinza vanilla e seta de progresso cobre. O ciclo mostra a entrada, o preenchimento e a saída em escalas 1 e 2. | Barril, tear, forno e alto-forno vanilla. Guia de interação. |
| Ferramentas, ingredientes e comida | Lâmina, guarda e encaixes foram revistos junto às ferramentas de ferro e pedra. O bronze tem sombra quente e brilho curto. Sementes, espiga, polpa, bolinho, massa, ração e Passolargo têm perfis e material distintos. | Ferramentas de ferro e pedra, trigo, sementes, alga seca, pão, biscoito e laço vanilla. Guias de materiais e orgânicos. |
| Alvenaria, liga e partículas | Tijolos de silte mais próximos do barro e da pedra em mosaico. Painel de liga com agrupamentos e juntas discretas. Pulso contido na lente, com palha e faíscas vistas no mundo. | Tijolos de barro e de pedra, blocos de ferro e cobre, lâmpada de redstone, lâmpada de cobre e partículas vanilla. Guias de materiais e movimento. |

Os dois ajustes identificados no primeiro teste em jogo foram o recorte da lâmina, que parecia uma cabeça de martelo no slot, e a cor das espigas ainda verdes, que se confundia com o último estágio. Em ambas as famílias, a prova final é da versão corrigida.

## Reprodução e evidências

Monte o piloto conforme o [roteiro do benchmark](../evals/README.md) e instale MCTest na cópia de jogo. Os cenários adicionais partem da raiz do MQDK.

~~~powershell
$mctest = '.mqdk-work/verified-mctest-mods/mctest-neoforge-1.21.1-1.21.1.1.jar'
uv run --no-project python evals/play.py .mqdk-work/pilot-novo evals/pilot-1.21.1/art-review.json --mctest $mctest --out .mqdk-work/arte-cultivo-lebre
uv run --no-project python evals/play.py .mqdk-work/pilot-novo evals/pilot-1.21.1/items-art.json --mctest $mctest --out .mqdk-work/arte-inventario
uv run --no-project python evals/play.py .mqdk-work/pilot-novo evals/pilot-1.21.1/held-art.json --mctest $mctest --out .mqdk-work/arte-mao-e-chao
~~~

As fontes da revisão ficam em [pixel_art.py do piloto](../evals/pilot-1.21.1/pixel_art.py) e [pixel_art.py do laboratório](../fixtures/visual-lab-1.21.1/pixel_art.py). Para repetir o ajuste da marca e da ração, faça cópias descartáveis das compilações do braço B nos dois exercícios. Exporte `item("waymark")`, `item("trail_dough")` e `item("camp_ration")` para os caminhos já registrados de cada projeto. Rode o cenário de marca de trilha da avaliação anterior e [o cenário da ração](../evals/pilot-1.21.1/ration-art.json).

Os arquivos de prova ficam em `.mqdk-work/vanilla-priority`. O ZIP de capturas reúne imagens em tamanho original e folhas com as referências locais. As imagens incluem elementos vanilla para comparação local. Os JARs contêm a arte original do MQDK.

| Prova | Resultado |
| --- | --- |
| `uv run --no-project --with-requirements requirements-test.txt python -m unittest discover -s tests -v` | 41 testes. As regressões incluem textura substituída, referência ausente, cena pendente e cobertura incompleta. |
| `uv run --no-project python evals/run.py` e `quick_validate.py` | Oito casos cobrem os sete pontos de entrada. As quatro skills atualizadas passaram na validação da estrutura. |
| Gradle `runData`, `build` e `runGameTestServer` nas cópias | 26 recursos gerados do piloto, dois JUnit e nove GameTests aprovados entre piloto, marca e ração. O laboratório compilou e carregou o comparador e os recursos. |
| Dez cenas no MCTest | 406 passos aprovados, incluindo 58 no laboratório, com recarga de 1,478 s na mesma sessão. As capturas abrangem inventário, mão, chão, dia, noite, perfis de entidade, movimento, estágios, partículas, interface 1× e 2× e a construção na ruína. |
| `validate_assets.py`, `qa.py jar` e `vanilla_review.py` | Quatro JARs inspecionados. 33 texturas de produção conferidas em 21 fichas, com hashes e 51 arquivos de evidência direta. |
| `capturas-vanilla-plus.zip` | 61 capturas novas em resolução original, 19 comparativos e três pranchas. |

O ensaio em jogo usou cliente de desenvolvimento e inspeção visual nesta revisão. O estilo foi conferido imagem a imagem junto às referências. Aprovação de jogadores pode revelar outras preferências de acabamento.

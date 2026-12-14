# Evidências da biblioteca artística

Verificação de 8 de dezembro de 2026 em Windows, Java 21, Minecraft 1.21.1, NeoForge 21.1.268, ModDevGradle 2.0.149 e MCTest 1.21.1.1. Os dados brutos ficam em `.mqdk-work`. As capturas são evidências locais e incluem arte vanilla.

| Prova | Resultado |
| --- | --- |
| Matriz e curadoria | 184 identidades, com os 17 candidatos Team Abnormals, os cinco do grupo Galena, os 30 adicionais, os resource packs e quatro pesquisas complementares. Há observação visual registrada em 52 fichas. Todos os 22 projetos prioritários têm amostras de texturas observadas em revisões fixas. Oito fichas saíram da busca principal por sobreposição. |
| Recuperação | A consulta por metais e paleta devolveu três fichas em 2,1 kB, incluindo fontes e caminhos de guias. Mediana de 4,77 ms em 12 chamadas no mesmo Python, contando leitura e seleção no catálogo local de 229 kB. A medição exclui o início do processo Python e dispensa índice persistente neste tamanho. |
| Minecraft vanilla instalado | O índice Mojang local resolveu um passo no cobre em Vorbis mono, 48 kHz. O módulo de Trial Chambers `c1_breeze` tinha 5 × 16 × 5 e 400 entradas de bloco no NBT. O mapa de partes de `FoxModel` e quatro durações em `BreezeAnimation` vieram da JAR resolvida de fontes. |
| Build e formatos | `gradlew.bat build` passou no laboratório. O validador aceitou JAR, resource pack 34 e datapack 48 com zero erros e avisos. A inspeção do JAR confirmou ausência de namespaces vanilla empacotados e de classes MCTest. |
| Cenas e captura | O ensaio MCTest percorreu 54 passos, verificou item no inventário e na mão, drop e raposa, renderizou partículas e mudou a escala da GUI de 2 para 1. O pacote foi recarregado em 3,618 s na mesma sessão e o cliente encerrou normalmente. Sete capturas foram geradas com seed 617. |
| Datapack avulso | O servidor integrado incluiu `file/mqdk-sample` após `/reload`. A função do pack rodou e deixou duas tochas no inventário pela loot table. |
| QA por unidade | 32 testes passaram, incluindo edição histórica local, recuperação por especialidade, formato de som, animação, receita e metadados. Os sete casos de roteamento cobrem as sete skills. |

## Comparação com referências

**Evolução oficial.** O ferro em Programmer Art usou 132 pixels visíveis e 10 cores na amostra 16 × 16. No ferro padrão de 1.21.1 foram 135 pixels e 8 cores. A sequência de pequenos degraus internos do ferro anterior dá lugar a uma face clara maior, que se separa da lateral no slot. Cobre e ouro atuais também têm 135 pixels visíveis e 8 cores. A liga revisada usa 112 pixels e dez cores, com um topo mais largo e três planos com sombreamento próprio. [Texture Update de 1.14](https://feedback.minecraft.net/hc/en-us/articles/360027306551-Minecraft-Village-Pillage-1-14-0-Java) · [Tricky Trials](https://feedback.minecraft.net/hc/en-us/articles/27547857163917-Minecraft-Java-Edition-1-21-Tricky-Trials)

**Arte.** A primeira liga era rosada, tinha 92 pixels visíveis e perdeu presença no slot junto a ferro e cobre. A revisão após o retorno visual adotou bronze fosco, definiu os três planos do lingote e refez a luz do painel e da lâmpada. No ensaio de contraste, o controle experimental conserva a máscara e o layout da revisão. Entre as capturas 960 × 540, mudaram 448 pixels do sprite da liga nos três slots. Os comparadores de ferro e cobre tiveram diferença zero. A faixa de cinza do recorte da liga cresceu de 87–158 para 69–239 numa escala de 0 a 255. A medição explica a separação dos planos neste teste.

**Gameplay.** O experimento manteve entradas de três unidades de ferro e três de cobre e a mesma saída por fabricação. O tratamento de controle exige três cobres por receita. O caso guiado, inspirado no reaproveitamento de ingredientes e nas funções de materiais em Farmer’s Delight e Oreganized, usa um ferro e um cobre. O servidor encontrou uma liga no inventário após a primeira sequência de fabricação e três após a segunda. As duas passaram pelo inventário de survival e clicaram slots reais. A observação mede rendimento e custo desse loop simples. Divertimento, equilíbrio de longa duração e uso por vários jogadores pedem cenários próprios.

O ferro e o cobre vanilla foram os comparadores mais úteis para esta textura de metal. Copperative ajudou na consistência da família de blocos e Oreganized, no papel distinto das formas do material. Banners foram úteis apenas para composição. O áudio foi disparado e os assets Vorbis carregaram. Qualidade percebida do áudio, avaliação de jogadores e integração de todos os mods catalogados seguem fora desta amostra.

| Evidência local | Caminho |
| --- | --- |
| Log Gradle e cliente | `.mqdk-work/art-final-client.log` |
| Sete screenshots e asserções MCTest | `.mqdk-work/art-final-captures/report.json` |
| Paletas de duas épocas e da amostra revisada | `.mqdk-work/art-final-palette.json` |
| Diferença de pixels e custo da consulta | `.mqdk-work/art-metrics.json` |
| Prova de reload e loot do datapack | `.mqdk-work/art-data-proof/report.json` |
| Testes das ferramentas | `.mqdk-work/art-tests-final.log` |

## Revisão da liga na grade nativa

A avaliação anterior perdeu um traço que apareceu na comparação em tamanho real. O brilho do lingote anterior desenhava uma faixa comprida e a inclinação deixava o objeto mais estreito que os outros metais no inventário. Os rebites em quatro cantos e a mesma diagonal forte tornavam repetitivo o painel.

O [novo desenho](../fixtures/visual-lab-1.21.1/pixel_art.py) usa uma silhueta própria mais larga, sombra sob a peça e realces curtos na transição para a face frontal. A área visível passou de 112 para 130 texels. A rampa revisada usa oito cores, comparada com oito nos lingotes vanilla de cobre, ferro e ouro observados. Os números ajudam a investigar peso e contraste. A revisão visual considerou onde as cores aparecem. No painel, as manchas têm espessuras diferentes e a junta é discreta em mosaico 3×3. Na lâmpada, a lente pulsa dentro da mesma carcaça de metal.

| Prova da revisão | Caminho |
| --- | --- |
| Lingotes a 1× em cor e cinza, ampliados para diagnóstico | `.mqdk-work/art-compare/forged-item-review.png` |
| Painel e lente em mosaico, com a versão anterior e as referências locais | `.mqdk-work/art-compare/forged-panel-review.png` e `.mqdk-work/art-compare/forged-lamp-review.png` |
| Liga e comparadores no inventário, na mão e no chão | `.mqdk-work/forged-proof-captures/report.json` |
| Build NeoForge 1.21.1 e recarga de textura durante o cenário | `.mqdk-work/forged-proof-client.log` |
| Testes das ferramentas e da folha nativa | `.mqdk-work/forged-tests.log` |

Os 54 passos da cena MCTest passaram com NeoForge 21.1.268. O sprite trocou durante a recarga de 1,391 s, a GUI foi capturada nas escalas 1 e 2 e a cena mostrou a textura do painel e os estados da lente ao lado do cobre vanilla. As 33 verificações automatizadas passaram. O validador aceitou os recursos e o JAR final com zero erros e avisos.

O [guia de pixel art](../.agents/skills/mc-asset-craft/references/pixel-vanilla.md) leva a revisão de escala, grupos de texels, direção da luz e repetição para o fluxo padrão de produção.

## Revisão da forma do lingote

Ferro, cobre, ouro e netherita da instalação 1.21.1 têm os mesmos 135 texels ocupados em uma caixa de 16 × 12. O alloy anterior tinha 130. Apesar da área próxima, nove posições da âncora estavam vazias e quatro posições novas engrossavam outras partes do contorno.

Foram comparados três esboços de projeção sem cor. O mais alto acrescentava 13 texels à base e o mais inclinado deslocava o dorso. A opção escolhida preservou o eixo, a espessura e a posição no slot, com um texel saindo do canto inferior direito e outro entrando no chanfro de cima. Duas variações de sombreamento separaram melhor o topo, a lateral longa e a extremidade. O teste com as pepitas de ferro e ouro confirmou que essa outra família aceita proporções diferentes.

| Prova | Resultado |
| --- | --- |
| `vanilla.py compare --review shape` | Comparação das âncoras, esboços e máscara final em `.mqdk-work/ingot-shape/estudo-mascaras.png` e `.mqdk-work/ingot-shape/silhueta-lingote.json`. O sprite final compartilha 134 texels com a âncora e tem 1 exclusivo de cada lado. |
| `vanilla.py compare --review item` | Revisão em tamanho nativo, fundos claro e escuro e cinza em `.mqdk-work/ingot-shape/lingote-antes-depois.png`. |
| `gradlew.bat --offline build runClient` e `node fixtures/visual-lab-1.21.1/review.mjs` | Build concluído. Os 54 passos do MCTest passaram, com recarga em 2,043 s. O par de capturas em `.mqdk-work/ingot-shape/no-jogo-antes-depois.png` conserva os slots de ferro e cobre pixel a pixel. Inventário, GUI 1× e 2×, item no mundo e na mão em `.mqdk-work/shape-proof-captures/report.json`. |
| `uv run --no-project --with-requirements requirements-test.txt python -m unittest discover -s tests -v` | 34 testes passaram, incluindo o caso com mesma caixa e mesma área, porém texels ocupados em posições distintas. Log em `.mqdk-work/shape-tests.log`. |
| `uv run --no-project python evals/run.py` | Sete entradas de skill cobertas. As duas skills de arte passaram em `quick_validate.py`. |


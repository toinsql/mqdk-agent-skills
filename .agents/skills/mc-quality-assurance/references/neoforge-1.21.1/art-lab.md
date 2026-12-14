# Revisão de assets Minecraft 1.21.1

Use o runtime resolvido para conferir formatos e a [biblioteca por especialidade](../../../mc-art-direction/references/biblioteca/README.md) para escolher comparadores. A aprovação visual de toda textura de produção segue o repertório Vanilla+ de Minecraft 1.21.1.

## Vanilla instalado

Os comandos abaixo partem da raiz do MQDK. `vanilla.py` procura a JAR oficial do cliente na instalação do launcher e no cache de NeoForm. Confere `version.json`, carrega recursos por demanda e resolve sons e outros objetos já instalados pelo índice de assets 17. Quando houver outra instalação, passe `--jar`, `--asset-index` e eventualmente `--objects`. Suplemente com `--extra` se a distribuição do projeto separar dados em outra JAR. Use `--sources` com o JAR de fontes Mojang no classpath exato para nomes de peças e clipes vanilla.

```powershell
$v = '.agents/skills/mc-asset-craft/scripts/vanilla.py'
uv run --no-project --with pillow python $v find texture copper
uv run --no-project --with pillow python $v find sound 'block/copper'
uv run --no-project --with pillow python $v find structure trial
uv run --no-project --with pillow python $v --sources 'CAMINHO-DO-JAR-DE-FONTES' find entity FoxModel
uv run --no-project --with pillow python $v inspect 'assets/minecraft/models/item/iron_ingot.json' 'data/minecraft/recipe/stick.json'
uv run --no-project --with pillow --with nbtlib python $v inspect 'data/minecraft/structure/trial_chambers/chamber/addon/c1_breeze.nbt'
uv run --no-project --with pillow python $v --builtin programmer_art compare --out .mqdk-work/ferro.png programmer_art/assets/minecraft/textures/item/iron_ingot.png assets/minecraft/textures/item/iron_ingot.png assets/minecraft/textures/item/copper_ingot.png
```

`compare` aceita caminhos da instalação e PNGs próprios, mantém vizinho mais próximo e inclui número de pixels visíveis e cores predominantes em JSON. Para comparar o formato dos itens 16 × 16, use `--review shape` com a âncora vanilla primeiro. O modo mostra as máscaras em posição original e conta texels comuns e exclusivos. Use folhas com vanilla para trabalho local. `inspect` inclui dimensões e valores de textura, chaves de JSON, canal e taxa de amostragem Vorbis. `nbtlib` é opcional para dimensões, paletas e contagem da estrutura. O comando `find` também cobre `material`, `model`, `blockstate`, `interface`, `particle`, `animation`, `recipe`, `loot`, `tag`, `biome` e `atlas`.

| Estudo | Alvos a localizar |
| --- | --- |
| Minério, arma e armadura | `copper_ore`, `deepslate_copper_ore`, `mace`, `iron_sword`, `iron_chestplate` e texturas de armadura da época. |
| Madeira, pedra, alimento e planta | `oak_log`, `oak_planks`, `tuff_bricks`, `bread`, `wheat_stage`, `poppy`. |
| Passivos, hostis e chefes | `FoxModel`, `BreezeAnimation`, `RavagerModel` e `EnderDragonRenderer` na JAR exata. O renderizador do dragão fica no pacote de render. |
| Interfaces, inventários e redstone | `textures/gui/container` para fornalha e mesa de ferraria, `textures/gui/sprites`, `copper_bulb`, `crafter`. |
| Exploração e progressão | `data/minecraft/worldgen/biome`, pools e NBT de Trial Chambers, receita do Crafter e loot de Vault. |

Em caso de navegação pelo JSON inteiro, use a [consulta local de recursos](api.md) e abra só o caminho exato. Para protótipos de entidade Java em estilo vanilla, use um rig simples com `LayerDefinition`, partes cúbicas, pivôs e o renderer previsto para a entidade em 1.21.1. A [sonda externa](external-runtime.md) faz o carregamento real de `.geo.json` e `.animation.json` originais com GeckoLib 4.8.4 e AzureLib 3.1.10. Preserve a biblioteca específica escolhida e não trate EMF/CEM como formato nativo de entidade.

## Formatos, teste e recarga

| Recurso | Exemplo e prova |
| --- | --- |
| Pack de recursos e dados | `pack_format` 34 e 48 respectivamente em pacotes avulsos. NeoForge 21.1 gera metadados para o pack integrado do mod. |
| Modelo e estado | `assets/<modid>/models/item`, `models/block` e `blockstates`. Use o modelo e as referências do laboratório. |
| PNG e animação | Use textura em `textures` e `.png.mcmeta` ao lado, com tamanho de tiles e duração em ticks. |
| Atlas e partículas | JSON de fontes em `atlases`, definições em `particles`, sprite registrado no cliente. Um atlas auxiliar precisa de um consumidor. |
| Áudio e traduções | `sounds.json` mapeia eventos para Vorbis OGG. `lang/en_us.json` e `lang/pt_br.json` mostram tradução e subtítulo. |
| Dados | Pastas singulares `recipe`, `loot_table`, `structure`, `function` e registries como `tags/item`. |

Valide recursos e JAR com `validate_assets.py`, passando a JAR local vanilla e raízes de dependências. Para packs avulsos acrescente `--pack resource` ou `--pack data`. O validador aponta caminhos de versões diferentes, modelo ou textura faltante, PNG e duração de frame inválidos, áudio incompatível e alguns contratos de dados. O cliente e o servidor confirmam atlases, serializers e registros em execução. [Mojang 1.21](https://feedback.minecraft.net/hc/en-us/articles/27547857163917-Minecraft-Java-Edition-1-21-Tricky-Trials) · [Formatos NeoForge 1.21.1](https://docs.neoforged.net/docs/1.21.1/resources/) · [Modelos](https://docs.neoforged.net/docs/1.21.1/resources/client/models/) · [Partículas](https://docs.neoforged.net/docs/1.21.1/resources/client/particles/)

O [laboratório independente](../../../../../fixtures/visual-lab-1.21.1/README.md) prepara um overlay de revisão, uma cena com luz e câmera controladas e um teste MCTest. Para outro modelo de entidade, carregue o JAR do projeto na instância descartável e invoque a entidade com `/summon <id>` nas coordenadas da amostra. Use os controles do próprio mod para disparar clipes mais complexos. A recarga MCTest usa `reloadResourcePacks()` e espera a saída da tela de loading. `F3 + T` executa a recarga manual do cliente. Para receita, funções e loot, use `/reload`. Mudanças em Java ou registro precisam de nova compilação e processo.

O [datapack avulso](../../../mc-asset-craft/templates/neoforge-1.21.1/datapack) usa só IDs vanilla. Copie a raiz do pack para `datapacks` de um mundo de teste, use `/reload` e rode `/function mqdkdemo:verify` como jogador para verificar a receita e a loot table. Faça uma receita manual para conferir o resultado. Para um pack de arte, use `make_samples.py pack DIRETORIO guided` no laboratório e ajuste a prioridade acima de **Mod Resources**.


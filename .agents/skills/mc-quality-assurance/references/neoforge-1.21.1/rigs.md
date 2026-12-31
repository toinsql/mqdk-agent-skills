# Escolha de animação em 1.21.1

Use Java 21 e Mojang Official Mappings. A skill instalada minecraft-neoforge-animation cobre seleção, poses e controllers. O complemento local liga a edição no Blockbench à verificação do atlas e à prova temporal. Preserve as versões do consumidor.

| Rota | Contrato verificado no laboratório e limite |
| --- | --- |
| Nativa, 21.1.268 | ModelPart com MeshDefinition, PartPose.offset, CubeListBuilder.texOffs, LayerDefinition.bakeRoot e render. Cubos e curvas simples podem usar código gerado em build. O jogo não lê bbmodel diretamente. Aplique a pose a partir do repouso por frame. |
| GeckoLib 4.8.4 | geo/*.geo.json e animations/*.animation.json. Confira GeckoLibCache, nomes e controller. Para recursos próprios do formato use o [plugin do editor](https://github.com/Tslat/Geckolib-Wiki/blob/main/docs/setup/blockbench/the-plugin.mdx) compatível com a versão. |
| AzureLib 3.1.10 | O fixture Orbit verifica AzBakedModelCache e AzBakedAnimationCache com a geometria e o clipe de exemplo. Preserve o exportador Azure do projeto e confira os dois caches. Cache não comprova playback. |
| Player Animation Library 1.1.6+mc.1.21.1 | PlayerAnimResources e player_animations/brace.animation.json, formato 1.8.0 e rightArm. Use os nomes do esqueleto do jogador e teste prioridade, blend, cancelamento e as duas vistas com PlayerBrace. |

Confira [provas anteriores](external-runtime.md). Os JARs locais e os exemplos existentes sustentam a escolha. Os dois rigs do marco 4 usam apenas a rota nativa. Plugins externos não foram executados. Não presuma equivalência de curvas ou controladores entre bibliotecas.

No Blockbench 5.2.4 preserve java_block para itens e blocos. Para cubos articulados, o adaptador CDP abre um perfil Chromium isolado, usa newProject, Group, Cube, AnimationCodec.codecs.bedrock, animators e os codecs project e bedrock. O comando --pose usa graus no referencial do editor. No caso testado, X do clipe tem sinal oposto e Z mantém o sinal. A posição X do projeto inverte no arquivo de geometria. O laboratório converte Y para baixo e subtrai o pivô parental na criação de cada filho. A transformação das faces usa box UV com correspondência entre leste do editor e oeste local nativo.

Para alterar assinatura, abra o ModelPart.java no artefato resolvido com fontes e confirme o bytecode com javap. Para código de produto, derive o tempo de um tick de início replicado e use partial tick só na apresentação. O controle por blocos da bancada é exclusivo do mundo descartável.

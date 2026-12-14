
# Produção de assets

Use Python 3.11+ com Pillow. Os comandos abaixo partem da pasta da skill. `uv run --no-project --with pillow python` pode substituir `python` para uma execução isolada quando Pillow não estiver disponível.

Use estas operações em insumos existentes ou aprovados e registre fonte, transformação e hash. Para nova pintura ou alteração visual, abra [mc-art-orchestrator](../../mc-art-orchestrator/SKILL.md) e envie a especificação ao Nano Banana 3.

| Peça | Operação repetível | Prova visual |
| --- | --- | --- |
| Item e ícone | `python scripts/asset_tool.py crop arte.png --rect 4 4 16 16 --output item.png`. Para modelo gerado, use `model item demo:item/semente`. Se houver pixels isolados indevidos, peça uma correção ao artista. | Inventário, mão e item no chão, a 1× antes de ampliar. |
| Bloco e família | `palette pedra.png --replace "#626971=#6c7461" --output limo.png`. Pode repetir `--replace`. Use `model block demo:block/pedra` para cubo uniforme e [blockstate](../templates/blockstate.json) para bloco sem propriedades. | Teste mosaico 3×3, arestas, luz e continuidade entre blocos. |
| Java entidade nativa | Use formato Modded Entity no Blockbench ou derive `LayerDefinition` de cubo e pivôs efetivamente usados. Use um `ResourceLocation` da família para a textura. | Pivôs, UV, alturas, caixa de colisão e silhuetas em pose e movimento. |
| Entidade GeckoLib 4 | `gecko-geometry demo:guard --output guard.geo.json` gera um cubo com UV em caixa. Abra o formato GeckoLib correspondente no Blockbench para rig, geometria e animação. Configure os localizadores no runtime validado. | Importe na versão fixada e verifique transformações e keyframes. |
| Interface | Comece da [ficha de interface](../templates/interface.json). Corte ícones ou fundos na grade nativa. Registre escala da GUI, foco e estado desabilitado. | Teste fonte, recorte, navegação e inventário com janelas de diferentes proporções. |
| Atlas próprio | `atlas a.png b.png --output atlas.png --map uvs.json` empacota imagens por célula e emite UV em pixels. Para atlas vanilla use a definição [single](../templates/atlas.json). | Use padding compatível com a filtragem. Confira vazamento de pixels entre regiões. |
| Textura animada | `animation frame0.png frame1.png --ticks 3 --output textures/block/pulso.png` empilha os frames e cria `.png.mcmeta`. | Confirme tempo, repetição e transição no jogo. |
| Folha de revisão | `sheet referencia.png proposta.png --output comparacao.png` mantém ordem, transparência e zoom por vizinho mais próximo. Para tempo, passe frames em ordem cronológica. | Abra originais e veja no jogo as diferenças que dependem da iluminação. |

A validação de [políticas de textura](../templates/texture-rules.json) é por caminho exato. Defina as dimensões por uso e por família. O validador lê PNGs, modelos e dados empacotados. UV de rigs, malhas, animação temporal em jogo, schemas de loaders externos e referências geradas por código requerem teste no pipeline correspondente.

Mantenha `.bbmodel` e outros arquivos fonte fora de `src/main/resources` ou exclua-os explicitamente no build.

# Aprovação de texturas em jogo

Preencha durante o trabalho e atualize após a última edição. Cada PNG novo ou modificado entra em uma família com duas âncoras locais do Minecraft 1.21.1 e uma referência da [biblioteca](../../mc-art-direction/references/biblioteca/README.md). Uma família pode compartilhar capturas quando elas mostram os seus membros em escala suficiente para julgá-los.

Use Vanilla+ por padrão. Quando o usuário indicar outra direção, preencha `direction` com a intenção do briefing. Use as âncoras da instalação para escala, leitura e contexto e julgue `fit` pela direção escolhida.

Reabra a revisão quando o resultado em jogo mudar por UV, modelo, tint, animação ou composição de interface. Aplique a mesma rubrica à apresentação e confira também quais PNGs a mudança afeta.

| Critério | O que conferir na imagem |
| --- | --- |
| `form` | Forma reconhecível a 1×. Projeção, largura, espessura e enquadramento no slot ou no modelo. Densidade dos texels coerente com objetos adjacentes. |
| `light` | Faces ou partes distinguíveis em cinza. Luz e sombra respeitam a geometria. Realces intensos restritos a onde a forma ou a função os explica. |
| `material` | A rampa e os grupos de texels distinguem metal, pelo, planta, alimento e superfície de UI. Compare a distribuição das cores e o tamanho das manchas. Corrija áreas lisas sem intenção, excesso de ruído e degraus que apagarem o volume. |
| `fit` | Ao lado das âncoras em uso, acabamento, contraste e proporções compõem a cena. A textura mantém seu papel no fundo escuro e no claro, na distância esperada e nos estados usados. |

Abra a comparação a 100%. Faça um passe sem títulos se as propostas disputam a mesma família. Em bloco repetível, use mosaico 3×3 e compare as juntas. Em cultivo, confira do broto à colheita com terra arada e duas culturas adjacentes. No mob, confirme olhos, manchas, juntas e continuidade entre faces em frente, perfil e movimento. Na UI, confirme posição do texto e dos slots e os estados acionáveis em escala 1 e 2. Em partículas, observe o tamanho e a duração no efeito real.

Registre `pass`, `fail` ou `pending` por critério, com observação específica. A imagem deve sustentar a observação. Em caso de dúvida compare outra proposta no mesmo cenário. Corrija uma reprovação e capture o PNG final de novo.

O manifesto JSON usa estes campos por revisão. Os valores abaixo são exemplos.

```json
{
  "minecraft": "1.21.1",
  "reviews": [
    {
      "name": "Lingotes",
      "kind": "item",
      "textures": {"assets/exemplo/textures/item/alloy.png": "SHA-256 DO PNG FINAL"},
      "vanilla": {
        "assets/minecraft/textures/item/iron_ingot.png": "Eixo e espessura da face longa",
        "assets/minecraft/textures/item/copper_ingot.png": "Bisel quente e sombra inferior"
      },
      "library": {"materiais.md": "Realce termina antes da aresta inferior"},
      "comparison": "folhas/lingotes.png",
      "in_game": {"inventory": "slots.png", "hand": "mao.png", "drop": "chao.png"},
      "criteria": {
        "form": {"decision": "pass", "observation": "O dorso do lingote ocupa a mesma altura dos vizinhos no slot"},
        "light": {"decision": "pass", "observation": "A face longa é intermediária em cinza e o lado curto dá espessura"},
        "material": {"decision": "pass", "observation": "Dois grupos descontínuos marcam o bisel fundido"},
        "fit": {"decision": "pass", "observation": "As três faces aparecem no slot escuro e o âmbar continua distinto do cobre no chão"}
      }
    }
  ]
}
```

| Tipo `kind` | Chaves obrigatórias em `in_game` |
| --- | --- |
| `item` | `inventory`, `hand`, `drop` |
| `block` | `near`, `typical` |
| `crop` | `early`, `middle`, `ripe` |
| `entity` | `front`, `profile`, `action` |
| `gui` | `scale-1`, `scale-2`, `states` |
| `particle` | `effect` |

Da raiz do MQDK, conferindo o JAR do produto e todos os PNGs de um namespace.

```powershell
uv run --no-project --with pillow python .agents/skills/mc-asset-craft/scripts/vanilla_review.py .mqdk-work/revisao.json --resources caminho/mod.jar --cover assets/exemplo/textures
```

Use `--resources` com o JAR ou a pasta de recursos e repita para incluir origens adicionais. `--cover` aceita diretórios do recurso e pode ser repetido para cobrir o escopo. Em alteração pontual, registre todos os PNGs modificados. Os caminhos das capturas são relativos ao manifesto. Faça a avaliação por imagem, pois o programa verifica hashes, referências, evidências e decisões registradas.

---
name: mc-asset-craft
description: Prepare, integre e valide recursos Minecraft, incluindo atlas, máscaras, animação de textura, JSON de item e bloco, geometria, rigs e exportações Blockbench.
---

# Produção de assets

Para modelos articulados, siga o [contrato de rig, movimento e pintura UV](references/rigs.md) antes de preparar o lote.

**Siga a direção artística indicada pelo usuário ou use Vanilla+ por padrão.** Para todo item, bloco, cultivo, entidade, interface ou efeito com textura nova ou alterada, abra duas referências próximas da instalação Minecraft 1.21.1 e um guia ou ficha da [biblioteca artística](../mc-art-direction/references/biblioteca/README.md) antes da pintura. Registre como cada referência orientou o desenho. Abra `minecraft-resource-pack` para formatos vanilla e a skill de animação da versão para exportações de entidades.

- Encaminhe pintura raster inédita ou revisão artística a [mc-art-orchestrator](../mc-art-orchestrator/SKILL.md). GPT/ChatGPT especifica e critica a [grade nativa](references/pixel-vanilla.md) e Nano Banana 3 pinta. Use Pillow e ferramentas de edição para operações determinísticas e inspeção. Confira a 1× em cor, em cinza e, para blocos, em mosaico. Para UV, veja cada face no modelo.
- Comece com [receitas de produção](references/receitas.md) quando precisar de variações, atlas, interfaces ou modelos. Preserve autoria e fontes. Confirme o formato no projeto antes de usar modelos, templates ou exporters.
- Para executar Blockbench, Effekseer ou FFmpeg de forma autônoma, use [autoria externa](references/external-authoring.md). Abra só a seção da ferramenta escolhida.
- Rode [asset_tool.py](scripts/asset_tool.py) para recolorir, gerar modelos simples, compor atlas e folhas ou recortar sprites. Inspecione colorimetria e silhueta de cada família e compare em escala real com referências escolhidas.
- Para consultar a instalação, comparar paletas e rodar o laboratório, use a [revisão vanilla 1.21.1](../mc-quality-assurance/references/neoforge-1.21.1/art-lab.md). Consulte a [biblioteca por especialidade](../mc-art-direction/references/biblioteca/README.md) quando precisar de princípios adicionais.
- Rode [validate_assets.py](scripts/validate_assets.py) com recursos manuais e gerados juntos. Passe a JAR de assets exata da versão quando precisar verificar caminhos vanilla, e raízes adicionais para namespaces de dependências. Use as políticas do projeto para dimensões, alpha e enquadramento.
- Abra a exportação num cenário real. Inspecione UVs fora da folha, importador, visibilidade, filtragem, juntas, escala e distância de leitura. Para entidades use o formato da biblioteca ou o pipeline nativo. Valide os pivôs e a hierarquia dos ossos no runtime.
- Encaminhe famílias que pareçam chapadas, genéricas ou deslocadas à crítica por ID. Finalize com a [ficha Vanilla+ e a conferência executável](templates/revisao-vanilla.md). Faça a revisão visual do PNG final dentro do cliente e apresente as capturas de todas as famílias, reunidas em uma folha ou pasta quando forem muitas. Uma captura ausente deixa a aprovação pendente.

---
name: mc-asset-craft
description: Produza, processe e valide assets Minecraft utilizáveis, incluindo PNG, atlas, animação de textura, JSON de item e bloco e exportações Blockbench. Use para geração, comparações e checagem técnica de assets.
---

# Produção de assets

**Vanilla+ é a prioridade visual e condição de entrega.** Para todo item, bloco, cultivo, entidade, interface ou efeito com textura nova ou alterada, abra duas referências próximas da instalação Minecraft 1.21.1 e um guia ou ficha da [biblioteca artística](../mc-art-direction/references/biblioteca/README.md) antes da pintura. Registre como cada referência orientou o desenho. Abra `minecraft-resource-pack` para formatos vanilla e a skill de animação da versão para exportações de entidades.

- Pinte na [grade nativa](references/pixel-vanilla.md). Resolva forma, planos em cinza, rampa por material, luz, sombra e grupos de texels. Use cores intermediárias onde elas descrevem volume, tecido, grão ou transição. Confira a 1× em cor, em cinza e, para blocos, em mosaico. Para UV, veja cada face no modelo. O [fluxo de conceitos gerados](references/conceitos-gerados.md) traz as lições do PixelGPT e opções de edição local.
- Comece com [receitas de produção](references/receitas.md) quando precisar de variações, atlas, interfaces ou modelos. Preserve autoria e fontes. Confirme o formato no projeto antes de usar modelos, templates ou exporters.
- Para executar Blockbench, Effekseer ou FFmpeg de forma autônoma, use [autoria externa](references/external-authoring.md). Abra só a seção da ferramenta escolhida.
- Rode [asset_tool.py](scripts/asset_tool.py) para recolorir, gerar modelos simples, compor atlas e folhas ou recortar sprites. Inspecione colorimetria e silhueta de cada família e compare em escala real com referências escolhidas.
- Para consultar a instalação, comparar paletas e rodar o laboratório, use a [revisão vanilla 1.21.1](../mc-quality-assurance/references/neoforge-1.21.1/art-lab.md). Consulte a [biblioteca por especialidade](../mc-art-direction/references/biblioteca/README.md) quando precisar de princípios adicionais.
- Rode [validate_assets.py](scripts/validate_assets.py) com recursos manuais e gerados juntos. Passe a JAR de assets exata da versão quando precisar verificar caminhos vanilla, e raízes adicionais para namespaces de dependências. Use as políticas do projeto para dimensões, alpha e enquadramento.
- Abra a exportação num cenário real. Inspecione UVs fora da folha, importador, visibilidade, filtragem, juntas, escala e distância de leitura. Para entidades use o formato da biblioteca ou o pipeline nativo. Valide os pivôs e a hierarquia dos ossos no runtime.
- Refaça famílias que pareçam chapadas, genéricas ou deslocadas ao lado das âncoras. Finalize com a [ficha Vanilla+ e a conferência executável](templates/revisao-vanilla.md). Faça a revisão visual do PNG final dentro do cliente e apresente as capturas de todas as famílias, reunidas em uma folha ou pasta quando forem muitas. Uma captura ausente deixa a aprovação pendente.

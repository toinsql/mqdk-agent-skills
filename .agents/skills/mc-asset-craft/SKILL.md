---
name: mc-asset-craft
description: Produza, processe e valide assets Minecraft utilizáveis, incluindo PNG, atlas, animação de textura, JSON de item e bloco e exportações Blockbench. Use para geração, comparações e checagem técnica de assets.
---

# Produção de assets

Escolha a menor técnica que conserva a identidade pedida. Faça pixel art quando a grade pede controle preciso, use geração de imagens como estudo ou matéria-prima quando beneficiar o resultado, e use Blockbench para UV, pivô e rig que precisem de edição 3D. Abra `minecraft-resource-pack` para formatos vanilla e a skill de animação da versão para exportações de entidades.

- Comece com [receitas de produção](references/receitas.md) quando precisar de variações, atlas, interfaces ou modelos. Preserve autoria e fontes. Confirme o formato no projeto antes de usar modelos, templates ou exporters.
- Para executar Blockbench, Effekseer ou FFmpeg de forma autônoma, use [autoria externa](references/external-authoring.md). Abra só a seção da ferramenta escolhida.
- Rode [asset_tool.py](scripts/asset_tool.py) para recolorir, gerar modelos simples, compor atlas e folhas ou recortar sprites. Inspecione colorimetria e silhueta de cada família e compare em escala real com referências escolhidas.
- Rode [validate_assets.py](scripts/validate_assets.py) com recursos manuais e gerados juntos. Passe a JAR de assets exata da versão quando precisar verificar caminhos vanilla, e raízes adicionais para namespaces de dependências. Use as políticas do projeto para dimensões, alpha e enquadramento.
- Abra a exportação num cenário real. Inspecione UVs fora da folha, importador, visibilidade, filtragem, juntas, escala e distância de leitura. Para entidades use o formato da biblioteca ou o pipeline nativo. Valide os pivôs e a hierarquia dos ossos no runtime.

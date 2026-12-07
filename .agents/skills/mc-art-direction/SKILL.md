---
name: mc-art-direction
description: Defina e revise identidade visual de mods Minecraft, incluindo leitura Vanilla+, paletas, famílias de materiais, silhuetas, UI e intenção de efeitos. Use para referências e crítica visual.
---

# Direção artística

Escolha de duas a quatro referências pelo tipo de asset, uso e distância. Busque no [índice visual](references/visual.json) por categoria ou material com `rg -i 'metal|vegetação' references/visual.json` a partir da pasta da skill. Extraia referências da instalação ou do jogo do usuário para revisão local. Descreva quais propriedades servem ao projeto e crie recursos originais.

- Estabeleça densidade efetiva de texels por superfície, silhueta, direção de luz aparente e separação de tons por material. Compare tamanho de manchas e contraste nas faces adjacentes. Resolução varia com área de UV, escala e função.
- Revise em inventário, mão, mundo de perto e na distância típica. Faça um passe em escala de cinza para avaliar a hierarquia e outro no bioma, luz e fundo reais. Verifique ícones e interfaces em mais de uma escala de GUI.
- Para biomas e estruturas, preserve marcos longe e ritmo de formas e materiais perto. Para mobs, confirme pose identificável em repouso, movimento e ação. Para VFX, reserve o maior contraste ao evento relevante e cheque sobreposição de vários emissores.
- Para material gerado por IA, corrija primeiro proporção e silhueta. Reduza gradientes ou detalhe que se converta em ruído, alinhe os pixels, repare contornos e iguale luz, densidade e saturação às demais peças. O conceito vira asset após exportação e inspeção em jogo.

Registre restrições editoriais por família de asset. Use `mc-asset-craft` para produzir e compor comparações.

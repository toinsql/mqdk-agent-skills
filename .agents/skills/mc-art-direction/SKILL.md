---
name: mc-art-direction
description: Defina e revise identidade visual de mods Minecraft, incluindo leitura Vanilla+, paletas, famílias de materiais, silhuetas, UI e intenção de efeitos. Use para referências e crítica visual.
---

# Direção artística

**Vanilla+ tem prioridade em toda entrega visual.** Antes de desenhar cada família, abra duas âncoras pertinentes do Minecraft 1.21.1 instalado e consulte a [biblioteca](references/biblioteca/README.md). Por exemplo, use `python scripts/references.py search metais paleta --reviewed` na pasta da skill. Anote em cada âncora o que vai guiar uma decisão de forma, luz ou material. Escolha a âncora pela função visual. Um marcador de trilha pede um instrumento de navegação e uma placa ou botão que informe como representar o objeto físico.

- Estabeleça densidade efetiva de texels por superfície, silhueta, direção de luz aparente e separação de tons por material. Para ícones, confira se a família compartilha uma projeção ou máscara e julgue ângulo, espessura e posição no slot sem cor. Compare tamanho de manchas e contraste nas faces adjacentes. Resolução varia com área de UV, escala e função.
- Revise em inventário, mão, mundo de perto e na distância típica. Faça um passe em escala de cinza para avaliar a hierarquia e outro no bioma, luz e fundo reais. Verifique ícones e interfaces em mais de uma escala de GUI.
- Para biomas e estruturas, preserve marcos longe e ritmo de formas e materiais perto. Para mobs, confirme pose identificável em repouso, movimento e ação. Para VFX, reserve o maior contraste ao evento relevante e cheque sobreposição de vários emissores.
- Examine textura em contexto antes de ampliar. Se o brilho, o contorno ou a repetição chamar mais atenção que a forma que deveria descrever, localize a causa e repita a revisão com as mesmas âncoras. A [rotina de pixel art na grade nativa](../mc-asset-craft/references/pixel-vanilla.md) também cobre o redesenho de conceitos gerados.

Registre restrições editoriais por família. Use `mc-asset-craft` para produzir. Trate superfícies lisas, sombras ausentes, cores comprimidas, ruído e formas genéricas como defeitos quando descaracterizam o material observado. Faça uma segunda proposta para a família que falhar e compare as duas sem ampliação. A [revisão de textura](../mc-asset-craft/templates/revisao-vanilla.md) exige prova na escala real e nos contextos de uso. Esse critério é obrigatório mesmo em tarefas pequenas, protótipos usados como referência e ativos gerados por IA.

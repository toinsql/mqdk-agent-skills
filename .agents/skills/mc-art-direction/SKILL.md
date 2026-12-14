---
name: mc-art-direction
description: Fundamente decisões visuais de mods Minecraft com referências, leitura Vanilla+, rampas por material, silhuetas, UI e intenção de efeitos. Especialidade consultada por mc-art-orchestrator.
---

# Direção artística

Use [mc-art-orchestrator](../mc-art-orchestrator/SKILL.md) para conduzir criação, reforma ou auditoria. Esta especialidade fundamenta as decisões do diretor para o briefing enviado ao Nano Banana 3.

**Use Vanilla+ por padrão e siga a direção explícita do usuário.** Antes de desenhar cada família, abra duas âncoras pertinentes do Minecraft 1.21.1 instalado e consulte a [biblioteca](references/biblioteca/README.md). Por exemplo, use `python scripts/references.py search metais paleta --reviewed` na pasta da skill. Anote em cada âncora o que vai guiar uma decisão de forma, luz ou material. Mesmo em outro estilo, compare escala, legibilidade e contexto de uso no Minecraft. Escolha a âncora pela função visual. Um marcador de trilha pede um instrumento de navegação e uma placa ou botão que informe como representar o objeto físico.

- Estabeleça densidade efetiva de texels por superfície, silhueta, direção de luz aparente e separação de tons por material. Para ícones, confira se a família compartilha uma projeção ou máscara e julgue ângulo, espessura e posição no slot sem cor. Compare tamanho de manchas e contraste nas faces adjacentes. Resolução varia com área de UV, escala e função.
- Revise em inventário, mão, mundo de perto e na distância típica. Faça um passe em escala de cinza para avaliar a hierarquia e outro no bioma, luz e fundo reais. Verifique ícones e interfaces em mais de uma escala de GUI.
- Para biomas e estruturas, preserve marcos longe e ritmo de formas e materiais perto. Para mobs, confirme pose identificável em repouso, movimento e ação. Para VFX, reserve o maior contraste ao evento relevante e cheque sobreposição de vários emissores.
- Examine textura em contexto antes de ampliar. Se o brilho, o contorno ou a repetição chamar mais atenção que a forma que deveria descrever, localize a causa e repita a revisão com as mesmas âncoras. A [rotina de pixel art na grade nativa](../mc-asset-craft/references/pixel-vanilla.md) também cobre o redesenho de conceitos gerados.

Registre restrições editoriais por família. Encaminhe revisão de pintura por ID ao Nano Banana 3 e use `mc-asset-craft` para preparação e integração técnica. Trate superfícies lisas, sombras ausentes, cores comprimidas, ruído e formas genéricas como defeitos quando descaracterizam o material observado. Compare propostas sem ampliação. A [revisão de textura](../mc-asset-craft/templates/revisao-vanilla.md) exige prova na escala real e nos contextos de uso.

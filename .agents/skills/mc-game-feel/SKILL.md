---
name: mc-game-feel
description: Refine responsividade, peso, timing, easing, composição e mixagem de áudio, sincronização de animação e VFX em ações Minecraft. Use para diagnosticar movimento, combate e feedback com evidência temporal.
---

# Game feel

Para escolher, compor e verificar sons posicionais, abra [áudio e escuta em jogo](references/audio.md).

Para efeitos, use a [partitura de VFX](references/vfx.md) para escolher camadas, curvas, custo, legibilidade e critérios de interrupção.

Escolha uma ação vanilla de peso semelhante e defina as janelas antes de implementar. Marque input, resposta local, aceitação, antecipação, ação, contato, consequência autoritativa, impacto e retorno ao controle. Use ticks para lógica e timestamps para captura. Separe as duas bases de tempo e associe-as por um evento observado. Consulte [timing e perfis de movimento](references/timing.md) para montar a prova.

Abra [movimento, VFX e áudio](../mc-art-direction/references/biblioteca/movimento.md) quando precisar de uma referência de antecipação, contato ou recuperação. Use `references.py search animacao game-feel --reviewed` na skill de arte para obter amostras. Um frame pode provar leitura da pose. Use vídeo ou sequência temporizada para frequência, duração e peso.

- Responda ao input com um sinal local reversível quando houver espera. Marque aceitação pela confirmação do servidor e alinhe consequência, contato, som e VFX. Faça a rejeição explicar o motivo com retorno discreto. Dimensione o compromisso e a recuperação a partir do controle exigido pelo loop.
- Escolha trajetória, easing e aceleração por fase. Examine arcos, peso, continuidade de posição e velocidade, follow-through e sobreposição de partes. Reuse um editor de curvas ou amostre uma timeline determinística pequena para investigar uma transição.
- Use uma ênfase principal e limite emissão, cauda e sobreposição por distância e simultaneidade. Preserve sinais críticos sem som, cor ou shake como único canal. Prototipe com recursos existentes ou placeholders provisórios. Entregue ordem de frames, centros, evento de disparo e critérios de continuidade a [mc-art-orchestrator](../mc-art-orchestrator/SKILL.md) para pintura pelo Nano Banana 3.
- Compare cenário e enquadramento fixos. Registre estado, tick disponível e frame ou timestamp de cada batida. Exercite rejeição, repetição rápida, cancelamento e reentrada quando pertinentes. Use uma folha ordenada com `mc-asset-craft` para pose e guarde a sequência temporizada para flicker, easing e percepção de peso. Teste as perspectivas relevantes e observe jogadores para julgar sensações.

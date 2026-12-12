---
name: mc-game-feel
description: Refine responsividade, peso, timing, easing e sincronização de áudio, animação e VFX em ações Minecraft. Use para diagnosticar movimento, combate e feedback com evidência temporal.
---

# Game feel

Marque na mesma linha do tempo input, início visível, compromisso, mudança de estado autoritativa, impacto, áudio e retorno ao controle. Use ticks para lógica e timestamps para a captura. Compare com uma ação vanilla de peso semelhante.

Abra [movimento, VFX e áudio](../mc-art-direction/references/biblioteca/movimento.md) quando precisar de uma referência de antecipação, contato ou recuperação. Use `references.py search animacao game-feel --reviewed` na skill de arte para obter amostras. Um frame pode provar leitura da pose. Use vídeo ou sequência temporizada para frequência, duração e peso.

- Dê resposta inicial assim que a ação é aceita. Preserve antecipação legível para oponente e alinhamento entre contato visível e consequência. Calibre recuperação contra o controle exigido pelo loop. Para ação rejeitada, feedback discreto pode explicar o motivo.
- Delimite janelas e curvas por fase. Preserve velocidade e posição nas transições que precisam ser contínuas. Teste viradas, cancelamento, queda, repetições, hits simultâneos e recuperação após interrupção.
- Use uma ênfase principal no impacto e detalhes secundários menores. Faça o efeito legível sem shake ou som quando a pista for crítica e limite partículas, cauda e sobreposição por distância e simultaneidade.
- Entregue ordem de frames, centros, evento de disparo e critérios de continuidade a [mc-art-orchestrator](../mc-art-orchestrator/SKILL.md) para pintura pelo Nano Banana 3.
- Capture uma sequência com instante inicial e taxa ou timestamps conhecidos. Colete o trace da consequência no servidor, especialmente com latência. Veja o frame de contato isolado e a sequência em tempo real. Compare média de variações com humanos e consulte casos extremos já definidos.
- Obtenha uma folha ordenada usando `mc-asset-craft` e mantenha o vídeo ou frames integrais quando a folha não revelar flicker, easing ou percepção real de peso. Teste em primeira e terceira pessoa quando ambas forem relevantes.

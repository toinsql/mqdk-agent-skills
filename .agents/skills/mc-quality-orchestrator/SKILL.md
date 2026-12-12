---
name: mc-quality-orchestrator
description: Conduza do briefing ao JAR projetos e entregas de mods Minecraft que combinem implementação, arte, gameplay e QA. Use para escopo amplo ou quando a entrega completa for pedida.
---

# Orquestração de qualidade

1. Fixe a intenção, o produto, os requisitos e o que será considerado pronto. Confirme a versão resolvida e os comandos reais do projeto se houver implementação. Se faltarem detalhes reversíveis, adote o menor escopo que satisfaz a visão do usuário. Para cada família visual criada ou alterada, siga a direção explícita do usuário ou use Vanilla+ por padrão. Selecione referências antes do briefing e reserve a cena de revisão.
2. Formule um cenário observável por requisito e priorize riscos. Registre dependências, observáveis, orçamento de iteração e decisões irreversíveis. Para projetos longos, atualize [estado de trabalho](templates/estado.md) no fim de cada marco e antes de uma compactação.
3. Faça a menor fatia jogável, colete evidências e corrija primeiro o problema com maior impacto no uso. Preserve a lista original de aceitação durante refinamentos. Encerre tentativas repetidas quando a mesma causa externa impedir progresso ou o orçamento acordado acabar. Registre o que falta e a evidência existente.

Use o modo **econômico** para uma mudança localizada. Comece pelo código e pelas suposições com maior risco e execute os testes que cobrem a alteração e o artefato. Use **qualidade máxima** para um mod completo ou mudanças entre sistemas. Inclua iterações de gameplay, revisão de arte no cliente e gates separados para salvar, sincronizar e empacotar conforme o risco. Abra as referências no momento da decisão. Os critérios de aceitação valem nos dois modos.

| Escopo | Processo |
| --- | --- |
| Simples, como item com receita | Critério, implementação, validação de dados e cenário no jogo. |
| Intermediário, como bloco com inventário | Fatia jogável, casos de persistência e sincronização, revisão visual e build. |
| Complexo, como worldgen e progressão | Marcos pequenos, seeds e saves isolados, matriz de cenários, orçamento de desempenho e passes de refinamento. |

Abra apenas as skills relevantes. Para loop e progressão use `mc-game-design`. Para criação, reforma ou auditoria de arte, acione [mc-art-orchestrator](../mc-art-orchestrator/SKILL.md). Ela organiza direção, pintura raster pelo Nano Banana 3, integração e crítica por família. Para resposta temporal use `mc-game-feel`. Para provas executáveis use `mc-quality-assurance`. Para transformar uma correção comprovadamente recorrente em capacidade do kit use `mc-knowledge-evolution`. Use as skills técnicas instaladas para implementação e a [consulta local do perfil 1.21.1](../mc-quality-assurance/references/neoforge-1.21.1/api.md) antes de escrever chamadas cujo contrato na versão esteja incerto.

## Definition of Done

Os comportamentos pedidos passam pelos cenários definidos e os defeitos críticos conhecidos foram tratados. O loop e o feedback são legíveis no contexto do jogo, quando aplicável. Assets originais estão completos, legíveis e integrados. Toda família visual alterada tem [revisão aprovada na direção escolhida](../mc-asset-craft/templates/revisao-vanilla.md) com duas âncoras locais, contribuição da biblioteca e capturas em uso. As texturas entregues correspondem às revisadas. Uma família reprovada volta para produção. A entrega visual permanece pendente até existir essa evidência. Desempenho foi dimensionado conforme o risco. O artefato abre no ambiente alvo, e a entrega contém as evidências e limitações.

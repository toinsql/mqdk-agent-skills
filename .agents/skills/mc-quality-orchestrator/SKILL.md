---
name: mc-quality-orchestrator
description: Entregue do briefing ao artefato uma alteração ou mod Minecraft com critérios de aceitação, decisões de design e evidências de teste. Use para pedidos amplos de criação, acabamento ou entrega de mods.
---

# Orquestração de qualidade

1. Fixe a intenção, o produto, os requisitos e o que será considerado pronto. Confirme a versão resolvida e os comandos reais do projeto se houver implementação. Se faltarem detalhes reversíveis, adote o menor escopo que satisfaz a visão do usuário. Vanilla+ é a direção padrão.
2. Formule um cenário observável por requisito e priorize riscos. Registre dependências, observáveis, orçamento de iteração e decisões irreversíveis. Para projetos longos, atualize [estado de trabalho](templates/estado.md) no fim de cada marco e antes de uma compactação.
3. Faça a menor fatia jogável, colete evidências e corrija primeiro o problema com maior impacto no uso. Preserve a lista original de aceitação durante refinamentos. Encerre tentativas repetidas quando a mesma causa externa impedir progresso ou o orçamento acordado acabar. Registre o que falta e a evidência existente.

| Escopo | Processo |
| --- | --- |
| Simples, como item com receita | Critério, implementação, validação de dados e cenário no jogo. |
| Intermediário, como bloco com inventário | Fatia jogável, casos de persistência e sincronização, revisão visual e build. |
| Complexo, como worldgen e progressão | Marcos pequenos, seeds e saves isolados, matriz de cenários, orçamento de desempenho e passes de refinamento. |

Abra apenas as skills relevantes. Para loop e progressão use `mc-game-design`. Para linguagem visual use `mc-art-direction` e para produzir assets use `mc-asset-craft`. Para resposta temporal use `mc-game-feel`. Para provas executáveis use `mc-quality-assurance`. Para transformar uma correção comprovadamente recorrente em capacidade do kit use `mc-knowledge-evolution`. Para APIs use as skills técnicas instaladas e o [perfil 1.21.1](../mc-quality-assurance/references/neoforge-1.21.1/index.md).

## Definition of Done

Os comportamentos pedidos passam pelos cenários definidos e os defeitos críticos conhecidos foram tratados. O loop e o feedback são legíveis no contexto do jogo, quando aplicável. Assets originais estão completos, legíveis, integrados e livres de placeholders. Desempenho foi dimensionado conforme o risco. O artefato abre no ambiente alvo, e a entrega contém o caminho e as evidências do que foi executado, incluindo limitações pendentes.

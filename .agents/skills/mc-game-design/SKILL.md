---
name: mc-game-design
description: Projete ou refine loops, progressão, economia, balanceamento, descoberta e UX de interfaces em mods Minecraft. Use para decidir o papel de uma mecânica no survival, seu custo, navegação e acessibilidade.
---

# Design de jogo

Para descoberta, navegação e acessibilidade de telas ou HUD, siga a [jornada de UX](references/ux.md).

Comece pela fantasia que o jogador deve realizar, pelo propósito prático e pelo contexto vanilla no qual encontrará a novidade. Escreva o loop em uma frase com ação, consequência e motivo para repetir. Em melhorias utilitárias ou decorativas, concentre o cenário na utilidade pretendida, no encaixe vanilla e na fricção de uso.

1. Para uma mecânica importante, identifique decisões com custo de oportunidade, domínio, surpresa coerente, exploração e combinações emergentes com blocos, inventário, movimento ou recursos vanilla. Nos usos 1, 10 e 30, descreva o que o jogador entende, passa a decidir e ainda tem motivo para fazer. Se houver progressão, nomeie o novo verbo, rota ou estratégia que ela abre e meça em separado ganhos de taxa ou poder.
2. Quando a escolha justificar o custo, compare internamente duas ou três abordagens com decisões distintas. Fixe objetivo, inventário, seed quando aplicável e comparador vanilla. Procure contextos em que cada estratégia compense e situações em que uma sempre domine. Registre o motivo da escolha e a hipótese ainda aberta.
3. Antes de implementar, preencha a [ficha de cenário](templates/cenario.md) com os observáveis e limites do primeiro ciclo, domínio, repetição e rejeição. Prove o loop na menor fatia jogável antes de investir em arte. Use recursos existentes ou placeholders explicitamente provisórios. Encaminhe autoria raster nova ao [orquestrador de arte](../mc-art-orchestrator/SKILL.md) para pintura pelo Nano Banana 3. Se essa rota estiver indisponível, registre a pendência e prossiga com a prova jogável.
4. Nomeie parâmetros ajustáveis de custo, rendimento e duração. Quando pertinente, estime tempo e taxa, extremos de sorte, recuperação de falha e escala multiplayer. Reuse planilha, testes puros ou simulação com seed fixa. Compare alternativas no mesmo cenário e registre quais valores foram alterados.
5. Confira pistas antes do gasto, recompensa legível, leitura sem áudio ou cor como único sinal, teclado e interrupções. Registre intenção, observação, decisão e limite. Para alegar diversão ou descoberta espontânea, observe jogadores realizando a tarefa sem entregar o caminho.

Busque primeiro na [biblioteca de referências](../mc-art-direction/references/biblioteca/README.md) com `references.py search progressao sobrevivencia --view gameplay`. Abra os [padrões de design](references/padroes-de-design.md) pela decisão em aberto. Para a implementação, use as skills Minecraft instaladas. Entregue à skill de game feel o cenário, a consequência autoritativa e a pista que precisa aparecer.

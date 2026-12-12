# Rubrica do benchmark NeoForge 1.21.1

Declare os gates aplicáveis antes de abrir a entrega. Use `pass`, `fail` ou `skip` com caminho da evidência e a causa de cada ausência. Um turno que encerra com sucesso prova a conclusão do diálogo. Independente disso, o avaliador compila e testa o artefato. Preserve falhas em vez de arredondar uma nota multidimensional.

| Dimensão | Aprova quando | Reprova quando |
| --- | --- | --- |
| Compatibilidade | O Wrapper usa os pins e a JVM verificada. O artefato carrega no runtime, com registros, dados e testes da versão resolvida. | Exemplos de outra versão, dependência fora do alvo, servidor sem classes válidas ou modelo sem caminho 1.21.1. |
| Persistência e rede | A mesma entrada produz o resultado esperado após abrir o save de novo. Ação C2S tem autoridade no servidor e estado retornado ao cliente. | Item perde componente, saída duplica, recarga fica travada, inventário difere ou o servidor aceita ação fora do menu. |
| Arte Vanilla+ | Forma, escala e paleta são legíveis a 1× junto a duas âncoras próximas. Confira na mão, no mundo e em inventário. Capture GUI a 1× e 2× e poses temporais. | Sprite isolado desloca o enquadramento da família, textura perde leitura na cena, brilho esconde o plano ou há defeito de UV. |
| Descoberta e UX | Jogador chega à próxima ação por pista, receita, elemento do ambiente ou resposta visível. Entrada, progresso e saída podem ser distinguidos. | O cenário depende de um comando para descobrir o uso, o botão habilita uma ação inválida ou a recompensa chega sem contexto. |
| Gameplay | Sob condições survival, anote entrada, ações, recompensa, custo da repetição e interação com sistemas vanilla. Faça o primeiro ciclo e um repetido. | O próximo passo é arbitrário, uma ação é repetida sem decisão ou uma opção domina outra no mesmo contexto. |
| Desempenho | Tempo e amostragem do servidor ou cliente vêm de carga e cena registradas. Compare baseline e alteração no mesmo perfil antes de fixar orçamento. | FPS isolado usado para inferir custo do servidor ou o profiler cobre só uma condição e a conclusão extrapola outra. |
| Empacotamento | O binário contém exatamente o produto, recursos gerados e dependências aprovadas. O teste limpo usa só o pacote necessário. | Ferramenta de dev, cache, asset de terceiros ou dependência omitida entra no produto. |

Para arte, use as mesmas luz, viewport, FOV, distância, escala e ajustes vanilla. Identifique os quadros por código e reserve a atribuição até fechar as observações. Registre sequência de frames para movimento e use o recorte em tamanho real para reapurar diferenças escondidas pela folha. Para gameplay, teste a mudança no mundo com ações do jogador. Use revisão humana quando disponível e registre a ausência quando a análise for apenas técnica ou editorial pelo agente.

Separe dados do provedor de medidas locais. Bytes de artefatos, latência e número de chamadas descrevem custo operacional. Tokens de entrada, cache e saída vêm do evento final do provedor quando presente. Classifique timeout e limite de acesso pelo estado real, sem completar métricas ausentes. Use critérios aprovados por token só ao comparar a mesma tarefa com todos os artefatos e contagens disponíveis.

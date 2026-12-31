# Interface, máquinas e redstone

Cruze os casos do [catálogo](catalogo.jsonl) com a [jornada de UX](../../../mc-game-design/references/ux.md). Em [JEI](https://github.com/mezz/JustEnoughItems), estude a volta de usos e receitas ao item de origem. Em [Jade](https://github.com/Snownee/Jade), separe a identificação imediata do detalhe contextual. Em [Farmer’s Delight](https://github.com/vectorwing/FarmersDelight), acompanhe o ingrediente até a refeição. Na prensa, mantenha entrada e produto reconhecíveis ao reabrir, explique o bloqueio na própria tela e deixe a previsão junto ao controle.

Compare com inventário, mesa de ferraria, forno e cobre vanilla 1.21.1. Fotografe a mesma composição em pelo menos duas escalas de GUI, sem depender da largura do texto em inglês. Para controles físicos, faça uma captura em repouso e outra no estado ativo.

- Reserve a primeira linha da interface para a decisão atual. Agrupe título, conteúdo, estado, ação e consequência. Quando houver custos interdependentes, a árvore de receitas do EMI dá um exemplo de agrupamento.
- Acople sinal e causa. Uma entrada, uma transformação e uma saída devem ter forma ou direção visível. Use Create para fluxo no mundo e Visual Workbench para estado que permanece observável com a interface fechada.
- Dê redundância a estado e raridade. Some ícone, posição, valor ou movimento à cor. Use AppleSkin para estudar previsão de efeito. Verifique contraste, foco do teclado e tooltip junto às bordas do viewport.
- Num objeto contextual, trate abrir, mover, cancelar e retomar como caminhos normais. Teste cortar energia, desligar fonte e tentar recuperar itens. A interface deve mostrar onde os itens estão após fechar e reabrir.
- Em redstone, compare a peça acionada, desligada e virada. Além de ler timbre e brilho, teste qual face recebe o sinal e se o bloco conserva o estado ao salvar e reentrar.

O padrão de aprovação é situacional. Num teste com jogador novo, peça para localizar a entrada e prever a saída antes de abrir o manual. Num sistema com vários passos, dê uma pista por cena e verifique se ela ainda funciona sem texto longo. Ponder é uma referência de demonstração em etapas com possibilidade de voltar.


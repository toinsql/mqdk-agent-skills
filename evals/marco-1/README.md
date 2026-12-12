# Prensa de junco

A fantasia é administrar uma pequena oficina de extrativismo. O jogador transforma espigas encontradas ou cultivadas em polpa e decide o que vale repor agora. A bancada, a fogueira, os cultivos e o inventário vanilla dão contexto à escolha. A fornalha é a âncora para entrada, produção e coleta. O pistão é a âncora para curso rígido e contato localizado. Os dois pertencem ao Minecraft 1.21.1. Use apenas a arte existente do piloto na execução em jogo.

## Decisão a testar

| Proposta | Mudança | Risco |
| --- | --- | --- |
| Rendimento | Toda polpa rende duas porções de comida. A melhoria aumenta rendimento com a mesma sequência de ações. | A prensa vira uma etapa fixa quando a comida deixa de importar. |
| Destinos | Uma polpa vira uma porção na fogueira ou dois bronzes na bancada com dois cobres e um ferro. | A liga pode consumir recursos úteis sem mudar o que o jogador faz. |

A primeira pista é o par entrada e saída da prensa. A fogueira e a bancada devem mostrar seus usos antes de o jogador gastar polpa. A surpresa proposta é descobrir que a colheita serve também à oficina. A exploração do piloto dá contexto com sementes em uma ruína. O domínio esperado é reservar polpa ou metais para outra tarefa. A pressão do inventário e os destinos concorrentes podem fazer o jogador estocar ao sair para minerar ou cozinhar antes de uma viagem. Esses são comportamentos a observar com jogadores.

No primeiro uso, compare uma recompensa fácil de entender. No décimo, confira se a tarefa atual muda a rota escolhida. No trigésimo, verifique se esperar e coletar pesam mais que a decisão e o que acontece quando o metal acaba. No piloto, a liga dá acesso a uma capacidade nova, o avanço terrestre do Passolargo, com custo de durabilidade. Para a comparação pura, dois bronzes cobrem apenas uma encomenda da oficina. O protótipo jogável é o piloto com dois desses destinos. A fixture representa somente as regras propostas e a curva provisória.

## Protocolo e critérios prévios

1. Dê a cada proposta 30 espigas, 10 cobres, 5 ferros, fogueira, bancada e prensa de 80 ticks. Mantenha a mesma sequência de necessidades, com comida e liga nos dois primeiros ciclos e o restante sorteado com seed 617. Amostre os prefixos de 1, 10 e 30 usos. Conte porções, encomendas atendidas, estoques, consumo e ticks de prensa. Exija ganho alimentar para rendimento e alguma encomenda satisfeita apenas por destinos. Quando faltar metal, a rota deve conservar a polpa e respeitar a disponibilidade. O custo da prensa por prefixo deve ser idêntico. O modelo exclui tempo da fogueira, caminhada, coleta e produção de metais. A seed ordena o caso de teste e as receitas são determinísticas.
2. Compare o mesmo curso de prensa em degrau e com antecipação, avanço acelerado, contato, rebote do manípulo e retorno. Teste confirmação após 0 e 3 ticks e rejeição sem insumo ou com saída cheia. Na tentativa, a versão polida deve indicar pendência no tick 0. Antes de aceitar, a peça repousa. Contato, transformação, som e VFX compartilham o instante confirmado nos dois perfis. Na versão polida o primeiro passo da curva de avanço deve percorrer até 10% do curso a cada tick, a peça deve alcançar o fim no contato e ambas as partes voltar ao repouso em até 12 ticks. Uma rejeição deve preservar inventário e só produzir retorno discreto. O retorno visual é independente da janela da regra. Os valores servem à fixture.
3. No piloto, use o cenário existente da prensa com seed 617 em uma cópia descartável e confira rejeição sem entrada, ativação pelo teclado, estado em processamento, produção e segunda unidade após reabrir. Rode JUnit e GameTest do piloto para revalidar regras e consequências já cobertas. Use o cenário de progressão para confirmar o bronze pela grade vanilla. Screenshots devem preservar estado e enquadramento dos checkpoints. Meça latência real in-game somente com marcas de input, servidor e frame no mesmo ensaio.

A avaliação com jogadores deve registrar descoberta espontânea e decisões sem antecipar as pistas. Uma comparação automatizada cobre regras, estados e diferenças observáveis. Para inferir peso, clareza percebida ou diversão, use sequência em tempo real e observação humana adequada à afirmação.

```powershell
uv run --no-project python evals/marco-1/prensa.py
```

[Cenários, preparação e comandos do piloto](../README.md)

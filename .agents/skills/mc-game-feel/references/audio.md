# Do gesto à escuta

Na [timeline](timing.md), anote para cada evento a causa, emissor, ouvinte, prioridade, categoria, legenda e alternativa visual. Compare com uma ação vanilla do mesmo porte em ambiente idêntico. Se um evento existente já comunica material e intenção, referencie-o. Para amostras próprias ou licenciadas, guarde origem, permissão de edição e redistribuição e créditos. Nano Banana 3 trabalha com imagens. Para um som novo, grave ou sintetize camadas editáveis.

## Exemplo de prensa

| Batida | Composição | Falha que procurar |
| --- | --- | --- |
| Tentativa | Clique local curto do controle. Pedido reversível. | Clique parece prêmio ou toca também no observador. |
| Trava aceita | Corpo de 136 Hz com decaimento exponencial de 30/s, ataque de 372 Hz e ressalto de 248 Hz após 42 ms. | Estalo duplica entre cliente e servidor ou encobre o corpo. |
| Soltura com saída | Grave de 110 Hz e par agudo após 52 ms. Termine junto à recuperação visual. | Rejeição ou cancelamento produz som de sucesso. |

Some em ponto flutuante. Para cada parcial use idade desde o início, ganho × seno × ataque × decaimento × fade final. Comece com 3 ms de ataque e 15 ms de saída. Ajuste pelo ouvido. Dê peso prolongando o corpo antes de subir volume. Encurte a cauda se borrar o próximo contato. Confira em falante pequeno se o ataque ainda identifica o material. Faça A/B retirando uma camada por vez com nível percebido semelhante.

Varie pouco o pitch no disparo confirmado (exemplo 0,97–1,03). Ele também muda a duração. Preserve o primeiro transiente sincronizado. Para rajadas, exclua a última variante, agrupe disparos da mesma fonte por janela e limite vozes distantes antes de sacrificar avisos. Uma alternância A/B pode virar metrônomo. Compare 1, 10 e 30 usos, em cadência normal e no limite, anotando o primeiro incômodo e a pista mascarada.

## Prova

1. Use [media.py](../../mc-asset-craft/scripts/media.py) com `sound fonte.wav destino.ogg` para uma fonte mono no mundo. Mantenha som de interface local. Confira os picos **após** a compressão e simule fontes alinhadas no pior ganho. Se faltar margem, reduza as camadas antes do encode. O [medidor](../scripts/mix.py) calcula pico amostral e limite conservador da soma, sem prever o mixer real ou picos entre amostras.
2. Grave a saída estéreo do cliente com ambiente controlado. Dispare o mesmo evento com pitch fixo à esquerda, à direita e mais longe. Compare canais, queda de nível, direção da legenda e silêncio fora do alcance. Repita em ambiente ocupado, com música, máquinas concorrentes e categoria desligada. Registre configuração e dispositivo. Verifique diálogo, fadiga, som cortado e distorção por escuta.
3. Volte à interação real. Correlacione log do servidor, contato da animação, primeiro transiente e consequência visível. Separe tentativa, aceite e conclusão. Verifique duplicatas após reentrada e sucesso indevido em falha. Sem saída audível ou vídeo temporizado, delimite a prova a sinais medidos.

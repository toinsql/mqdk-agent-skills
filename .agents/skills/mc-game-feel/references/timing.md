# Timing e perfis de movimento

## Timeline de uma ação

| Batida | Decisão e observável |
| --- | --- |
| Input e aceite | Dê ao clique ou tecla resposta local reversível no primeiro frame viável. Diferencie pressão, aguardando e aceito. Registre tentativa, confirmação e primeira resposta visível. |
| Antecipação e compromisso | Indique direção, alvo e intensidade pela pose. Delimite a janela de cancelamento ou de controle parcial. Verifique se o gesto cabe na cadência normal do loop. |
| Ação e contato | Trace o percurso do ponto de contato. Compare arco, alcance e colisão da regra com o movimento visto pelo jogador. Use reta para curso guiado e arco em pivôs. Confira inclinações, viradas e bordas do alcance. |
| Consequência e impacto | Registre o tick que transfere o item, aplica dano ou muda o bloco. Associe som e VFX à mesma consequência confirmada. Reserve a ênfase ao contato; dimensione envoltória, distância e acúmulo conforme a repetição. |
| Recuperação | Defase o retorno de partes secundárias quando material e peso justificarem. Teste retorno ao repouso, próxima ação, cancelamento em curso e transição para locomoção. Declare quando o controle volta, mesmo se um movimento decorativo continuar. |

Anote por batida posição ou pose, duração, curva, estado autoritativo, sinal visual e sonoro, e evidência. Amostre a curva nos dois lados de cada junção. Procure saltos de posição e velocidade onde ligações devem ser contínuas. Escolha aceleração e frenagem para comunicar massa e intenção. Um impacto pode introduzir uma quebra deliberada. Prefira uma curva por trecho e defasagens pequenas onde elas ajudam a leitura. Use o editor existente, CSV de poses ou um visualizador de uma cena com seed e timestep fixos.

## Perfis

| Perfil | Movimento e ênfase | Conferência |
| --- | --- | --- |
| Mecânico | Curso e pivôs restritos, folga curta na partida, aceleração sob carga e parada na batida. A peça secundária pode vibrar ou atrasar no retorno. | Compare o fim do curso com a posição real de entrada e saída. |
| Orgânico | Prepare com transferência de peso. Use arcos nos membros e defase tronco, cabeça e extremidades. Retome a locomoção preservando apoio e direção. | Confira contato do pé, mudança de direção e interrupção em perfil. |
| Ambiental | Faça emissão seguir contato ou fonte, respeitar a escala local e dissipar com tempo ou distância. | Observe zero, uma e várias fontes, movimento de câmera e contorno do cenário. |
| Mágico | Dê forma à preparação, direção à liberação, contato inequívoco e dissipação curta. Reserve a maior intensidade à consequência. | Sem brilho ou áudio, confirme alvo, alcance e instante de efeito. |

## Sincronização e repetição

Confirme regras no servidor. Faça o cliente reconciliar previsão reversível com aceitação ou rejeição e deduplicar som e VFX quando usar a própria previsão. Ignore confirmações obsoletas após cancelamento ou troca de ação. Para ações já em curso ao entrar na área, derive a fase do estado replicado e do tempo decorrido, preservando eventos únicos. Teste input rápido, confirmação atrasada, rejeição, interrupção e observação por outro cliente quando a mecânica depender disso. A captura de cliente e o trace autoritativo precisam compartilhar uma batida identificável. Registre resolução da medição e atraso introduzido pelo método.

## Referências por problema

Comece pelo [guia de movimento da biblioteca](../../mc-art-direction/references/biblioteca/movimento.md). Use os exemplos como referência de comportamento. Confira a implementação e as dependências no consumidor quando houver integração.

| Referência | Observação e prova a adaptar |
| --- | --- |
| Effective | Nuvens de cascata e respingo destacam a transição com a água. Coloque a ênfase no ponto de contato e verifique legibilidade contra fundo claro e escuro com o mesmo evento. [Effective](https://modrinth.com/mod/effective) |
| Particular | Cascatas variam com altura da queda e abertura da fonte. Compare duas quedas de escalas diferentes e limite a sobreposição em várias fontes próximas. [Particular](https://modrinth.com/mod/particular) |
| Fresh Animations | Poses de repouso e locomoção dão expressão sem mudar os volumes cúbicos reconhecíveis. Compare a silhueta em repouso, passo e transição com a câmera fixa. [Fresh Animations](https://freshanimations.com/) |
| Better Combat | A guia alinha o ponto de virada do golpe à janela de ataque; o perfil define ângulo e alcance. Verifique um alvo dentro e outro logo fora do arco, com trace do contato. [Guia de animação](https://github.com/ZsoltMolnarrr/BetterCombat/blob/26.2/animations/README.md) · [Perfil publicado](https://github.com/ZsoltMolnarrr/BetterCombat/blob/26.2/common/src/main/java/net/bettercombat/api/WeaponAttributes.java) |
| A Good Place | A colocação recebe animação ajustável por pontos de controle. Compare uma e dez colocações rápidas com o bloco já utilizável e a aresta de colisão legível. [A Good Place](https://modrinth.com/mod/a-good-place) |
| Wakes | As ondas partem da região dos remos e acompanham o deslocamento. Pare o barco e confira se o rastro deixa de nascer e dissipa sem cobrir outro barco próximo. [Wakes](https://modrinth.com/mod/wakes) |

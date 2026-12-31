# Da primeira pista à retomada

Desenhe a jornada antes do painel. Para cada parada, registre a pergunta do jogador, informação disponível, comando, dono do estado, tempo de resposta, saída e recuperação. Percorra o caminho inverso. Teste a primeira tentativa sem manual, o uso frequente por atalho, o erro e a volta depois de fechar a tela.

## Wireframe funcional de exemplo

GPT define uma grade lógica com origem no canto superior esquerdo do painel centralizado. Exemplo da prensa, em pixels lógicos e retângulos semiabertos (x, y, largura, altura).

| Região | Caixa ou âncora | Contrato |
| --- | --- | --- |
| Painel | 0,0,176,166 | Margem horizontal 8. Título em 8,6. Estado em 8,18 com largura útil 160. |
| Entrada e saída | 44,35 e 115,35 | Ícones 16×16. Preserve a tolerância de hit do slot nativo. |
| Transformação | 74,36,27,15 | Recorte o preenchimento entre zero e 27. Sem alvo de input. |
| Ação | 61,58,54,18 | Hitbox do botão. Centro local 88,67. Separe da primeira linha de slots em y=84. |

No viewport lógico 480×270 o centro da ação cai em (240,119). Recalcule a origem após resize. Converta coordenadas físicas uma vez. Teste o primeiro pixel dentro e o primeiro fora de cada borda, inclusive durante arrasto. Meça o texto traduzido com a fonte ativa. Se exceder, reserve outra linha ou reordene antes de cortar. Mantenha custo, causa de bloqueio e resultado fora de áreas cobertas pelo cursor.

| Estado | Resposta esperada | Prova |
| --- | --- | --- |
| Vazio ou saída cheia | Disabled, causa persistente e ação corretiva | Clique e Enter preservam estoque e silêncio de sucesso. |
| Disponível | Hover e foco com contorno. Tooltip de previsão nos dois caminhos. | Tab e Shift+Tab, setas quando houver grupo, Enter ou Espaço, tecla remapeada e narrador. |
| Pressed e espera | Retorno imediato, pedido único e reversível | Segure, repita e solte fora. Atraso ou recusa libera nova tentativa sem conceder saída. |
| Processando | Texto e progresso após confirmação | Feche por Esc ou inventário. Reabra sem reiniciar, perder itens ou repetir som. |
| Resultado | Saída legível e próxima decisão | Retire e volte à entrada. Confira foco após reconstrução, sem ativação automática. |

Faça o essencial funcionar com tooltip fechado. Preserve ordem de foco e saída sem mouse. Mostre atalhos configurados junto à ação, evite capturar teclas durante digitação. Teste em cinza, sem áudio, com movimento reduzido, fonte alternativa e localização longa. Meça contraste no fundo composto sob os glifos, inclusive no hover. Como meta de projeto use 4,5:1 para texto e 3:1 para limites funcionais. Inspecione também a leitura a 1×.

## Da grade à arte

Use a [biblioteca de interação](../../mc-art-direction/references/biblioteca/interacao.md) e encaminhe ao [manifesto e folhas](../../mc-art-orchestrator/references/workflow.md) IDs distintos para painel, moldura, ícone, trilho, preenchimento e estados customizados do botão. Marque zonas de texto, bordas fixas e áreas elásticas. Nano Banana 3 pinta componentes isolados. Uma captura achatada serve somente como referência. Codex integra recortes, desenha textos localizados, números e valores dinâmicos. Comece com um texel por unidade lógica e justifique exceções no manifesto. Identifique arte provisória na evidência.

Para 9-slice teste tamanho mínimo (soma das bordas), nominal e ímpar. Rejeite dimensão menor ou defina fallback. Confira cantos intactos, junções e último tile parcial recortado. Restaure o clipping antes de desenhar tooltip junto aos quatro limites. Compare em janela pequena, normal e larga, escalas manual e automática. Registre resolução física, viewport lógico e foco por captura.

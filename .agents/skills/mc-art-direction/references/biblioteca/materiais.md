# Materiais, pixel art e geometria

Use o material vanilla 1.21.1 que faz o papel mais próximo, mais um vizinho com que o novo asset normalmente se combina. Em metais, compare lingotes de ferro e cobre, minério de cobre em pedra e ardósia e os estados de oxidação de um bloco de cobre. Em madeira, compare casca, seção, tábua e degraus da mesma espécie. Em pedra, compare a textura de face, junta e transição em uma parede.

1. Trabalhe na densidade de pixels que o UV realmente mostra. Esboce com massas planas. Reserve o grupo de valor escuro para profundidade e o claro para faces expostas. No minério, faça inclusões identificáveis sem apagar a pedra hospedeira.
2. Monte a família na ordem de produção. A forma ajuda a distinguir minério, metal bruto, lingote, peça refinada e bloco. Faça uma folha lado a lado e verifique que cor e silhueta continuam distinguíveis em cinza.
3. Para móveis, prove o volume com o modelo sem textura. Alinhe apoios, encaixes e plano de assento à grade. Reuse faces de madeira com o veio coerente. Compare no interior de dois blocos de largura e confira colisão, face clicável e rotação.
4. Veja o sprite em tamanho normal no inventário, na mão e como drop. Veja o bloco isolado, de canto e em uma grade de 4×4. A cor de um único pixel vale pelo efeito na leitura do conjunto.

Oreganized orienta a passagem de metal para componente. Copperative permite conferir famílias de cobre em estados comparáveis. Another Furniture ajuda a avaliar proporção doméstica e espaço de passagem. Galosphere ajuda a posicionar a luz como exceção em superfícies minerais foscas.

| Aprovar | Revisar |
| --- | --- |
| Topo, face longa e extremidade do lingote são distinguíveis pela luz e pela silhueta mesmo sem cor. | Uma borda escura envolve toda a peça ou a paleta não separa os planos no slot. |
| A borda da placa tem relevo coerente de um lado ao outro de uma parede. | A face isolada funciona, mas juntas competem com o material. |
| A moldura e o painel de um móvel mantêm a relação de espessura em todas as madeiras. | A mesma paleta é aplicada com o veio em direções incompatíveis. |

A amostra da liga usa marrom quente nas faces sombreadas, um topo âmbar e dois grupos claros na borda entre os planos. O tratamento de controle conserva a máscara e aproxima os valores. Compare o painel em repetição ao lado dos blocos de cobre e a liga no slot ao lado dos lingotes. A [prova em grade nativa](../../../mc-asset-craft/references/pixel-vanilla.md) documenta o desenho e a repetição.


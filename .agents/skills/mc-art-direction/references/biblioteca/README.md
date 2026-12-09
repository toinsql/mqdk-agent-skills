# Biblioteca de referências Minecraft

Use Minecraft Java 1.21.1 como âncora de toda textura de produção. Uma textura pronta deve parecer Vanilla+ ao lado de blocos, itens e entidades vanilla, em sua resolução, distância e iluminação de uso. Uma referência externa pode ensinar comportamento, encenação ou geometria independentemente de seu estilo, versão e loader.

```powershell
$refs = '.agents/skills/mc-art-direction/scripts/references.py'
uv run --no-project python $refs search metais paleta --reviewed --limit 3
uv run --no-project python $refs search fauna comportamento --view gameplay --limit 3
uv run --no-project python $refs search redstone maquinas --view tecnica --target
uv run --no-project python $refs get oreganized
uv run --no-project python $refs topics
```

Abra o guia do problema e duas ou três fichas. Antes de implementar, formule uma decisão e um teste observável para cada referência usada. Exemplos têm os próprios limites de evidência. Use a [consulta de API NeoForge](../../../mc-quality-assurance/references/neoforge-1.21.1/api.md) no classpath do consumidor para decidir detalhes técnicos.

## Especialidades

| Pergunta | Guia |
| --- | --- |
| Como ler um minério, madeira, pedra, móvel ou cristal na grade do jogo? | [Materiais e geometria](materiais.md) |
| Como distinguir animais, flores, culturas e alimentos em situação real? | [Orgânicos e modelos de entidades](organicos.md) |
| Como perceber antecipação, impacto, peso, atmosfera e fontes de som? | [Movimento, VFX e áudio](movimento.md) |
| Como encontrar marcos, percursos, entradas e recompensas no mapa? | [Espaços e exploração](espacos.md) |
| Como descobrir controles, estados da máquina, inventário e redstone? | [Interação e interface](interacao.md) |
| Como medir rotas, custos, retornos e escolhas no survival? | [Sobrevivência e progressão](sobrevivencia.md) |

## Como ler e manter a matriz

O [catálogo JSONL](catalogo.jsonl) mantém uma linha por identidade. As listas do pedido original e do complemento estão registradas em `grupos`. Três nomes repetidos compartilham a ficha existente. Oito fichas arquivadas preservam a decisão editorial e ficam fora da busca normal. Quatro referências pesquisadas além das listas cobrem encaixe de textura, porta alta, bancada visível e HUD de diagnóstico.

- `arte` registra o que foi observado em material visual oficial. Separe banner, captura, render, sprites e frame de uma animação. `amostras` acrescenta uma leitura de sprites e texturas quando a ficha já tem uma imagem de apresentação. Os 22 projetos dos grupos prioritários foram inspecionados também pelos recursos em revisões fixas. `null` indica análise documental. Uma imagem sem build declarado mantém a versão de captura em aberto.
- `gameplay` é uma leitura das regras e objetivos públicos. `transferir` descreve um experimento original a executar. As fichas marcadas como especialidade servem a um problema particular de produção.
- `distribuicao` conserva formato, exemplo de versão, loader e release alvo. `publicado` significa artefato explicitamente marcado para NeoForge e Minecraft 1.21.1, ou documentação de integração Maven no caso de Ponder. Ainda é preciso validar as dependências da versão instalada. `sem_artefato_confirmado` indica ausência de prova nas fontes consultadas. `pack_sem_loader` indica que a aceitação depende do formato e, quando aplicável, do motor externo. `pack_1211` aponta um arquivo avulso marcado para a versão. `edicao_neoforge_1211` registra o port ou continuação como edição distinta, com autoria e arquivo próprios.
- `tecnica` aponta o trecho de código ou a seção de documentação conferida, com adaptação sugerida. Um checkout de upstream pode diferir da release alvo. Quando o campo está vazio, use apenas o princípio descrito em `transferir`.
- `fontes` e `licenca` registram autoria e procedência. A licença declarada pode distinguir código, arte e binário. Consulte o texto da edição antes de reutilizar qualquer material. A biblioteca guarda metadados, links e análise própria.

A coleta de lançamento e autoria consultou a listagem pública de versões do Modrinth, as páginas oficiais dos autores e arquivos no CurseForge em 7–8 de dezembro de 2026. O inventário de Team Abnormals usa o índice oficial e os projetos vinculados. Galosphere tem autoria registrada separadamente de Team Galena. Fontes de estruturas como Terralith, Tectonic, Explorify, Incendium e Nullscape distinguem datapack de distribuição empacotada como mod. [Team Abnormals](https://www.teamabnormals.com/mods) · [Team Galena](https://galena.wiki/) · [API Modrinth](https://docs.modrinth.com/api/operations/searchprojects/)

Para incorporar uma ficha, adicione uma linha com ID único, temas existentes, observação verificável, release e fonte da licença. Marque como arquivo se o estudo repetir um papel já coberto sem trazer um caso distinto. Execute `references.py stats` e compare o resultado de uma consulta representativa antes de aumentar o contexto.


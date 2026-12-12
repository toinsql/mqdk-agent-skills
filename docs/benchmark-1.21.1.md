# Benchmark MQDK em NeoForge 1.21.1

A vantagem do MQDK apareceu no prazo da marca de trilha. O Codex com Jahrome e MQDK encerrou o turno em 232 s. Os outros dois braços entregaram código que passou pelos mesmos três GameTests, porém atingiram o limite de seis minutos antes de encerrar. A repetição da ração produziu o resultado oposto em tempo e custo. Jahrome sozinho encerrou em 167 s e o braço com MQDK em 235 s. A amostra cobre comportamentos diferentes e ainda é pequena para atribuir vantagem média ao kit. [Reprodução](../evals/README.md)

## Ambiente e comparação

Windows 11 build 26300, Codex CLI 0.174.0-alpha.17, modelo `gpt-6.2-sol` em esforço médio. Cada sessão recebeu uma solicitação e até 360 s. Minecraft 1.21.1, NeoForge 21.1.268, ModDevGradle 2.0.149, Gradle 9.2.1, Mojang Official Mappings e JUnit 5.11.4. O Java do shell foi Temurin 21.0.12.1 e os logs do runtime Gradle registraram Oracle Java 21.0.11+9. Node v24.21.0 dirigiu MCTest 1.21.1.1, com ponte MCP 0.3.0 de `8f15a59bd236270778938bea3d918f48390f0f15`. O perfil usou spark 1.10.109. Pillow 13.0.0, nbtlib 2.0.4 e FFmpeg 9.0.2 foram usados na autoria. Jahrome foi copiado de `22fce5ac4bb0fd5b4bbe653848350558f7e6349a`.

A usou as ferramentas e skills de sistema. B acrescentou as 13 skills do Jahrome. C acrescentou as sete do MQDK. Os diretórios eram novos e cada tentativa teve outro ID de chat. O app-server verificou as skills habilitadas. O CLI registrou as respostas. O avaliador compilou cópias das fontes usando a mesma base. A comparação também preserva o JAR produzido pelo agente e registra diferenças de empacotamento. [Protocolo CLI](https://learn.chatgpt.com/docs/non-interactive-mode)

| Tarefa | Braço | Segundos | Turno encerrou | Chamadas concluídas | Falhas de shell | Compilações observadas | Entrada total / cache / saída |
| --- | --- | ---: | --- | ---: | ---: | ---: | --- |
| Marca de trilha | A | 360,469 | Limite | 24 | 2 | 1 | Indisponível |
| Marca de trilha | B | 362,469 | Limite | 32 | 4 | 1 | Indisponível |
| Marca de trilha | C | 231,718 | Sim | 20 | 0 | 1 | 625.418 / 589.056 / 6.966 |
| Ração, repetição | A | 215,735 | Sim | 21 | 5 | 1 | 705.173 / 630.144 / 5.712 |
| Ração, repetição | B | 167,062 | Sim | 19 | 1 | 1 | 617.531 / 585.984 / 4.701 |
| Ração, repetição | C | 234,812 | Sim | 29 | 1 | 2 | 815.085 / 761.472 / 7.427 |

Na repetição da ração, C consumiu 32% mais entradas totais e 58% mais saídas que B para a mesma tarefa. Entradas totais somam um turno com várias chamadas e incluem cache. Os valores vêm de `turn.completed.usage`, sem conversão para cobrança. As compilações contam `compileJava` executado em saídas capturadas. Chamadas interrompidas, perda de contexto e correções autônomas sem marcador explícito ficam ausentes. Houve zero mensagens de acompanhamento do usuário dentro dos ensaios. Houve outras tarefas de desenvolvimento no mesmo computador, portanto a latência é uma observação local.

Na primeira ração, B concluiu em 186,297 s com dois GameTests aprovados. O provedor interrompeu C por limite de uso após 179,219 s e bloqueou A antes da primeira chamada. A repetição usou três workspaces novos após a janela indicada pelo CLI. Compare braços dentro de cada tarefa e rodada. O script agora congela todas as skills antes de iniciar, pois na primeira rodada o script de cenários foi atualizado entre as cópias de C. A impressão digital do MDK antes da revisão foi `fc18a2d84a144e44f8b29ae952cc092ababb746f1de7eb961948b0cd3ffba514`.

Os três artefatos da ração repetida passaram a geração, o build e dois GameTests cada. Os JARs entregues continham as duas receitas e excluíam o cache. Os três artefatos da marca passaram o build e três GameTests cada. O avaliador conferiu pins, dimensões e presença dos recursos para os seis. As doze tarefas de desenvolvimento calibram o piloto e a rubrica. O comparativo de agentes executado cobre duas tarefas inéditas. A variante D e uma amostra ampla por especialidade ficam sem execução.

Cada marca passou a mesma cena de 21 passos no Minecraft. O primeiro uso gravou um carimbo, conservado ao reabrir o save. As capturas usam a mesma câmera, a mesma luz, bússola e relógio como âncoras. Registrei a observação antes de abrir a chave da folha cega. A amostra 1, de B, tinha seta nítida e maior leitura no slot. A amostra 2, de A, aproximava a massa circular da bússola e o sinal curvo era menos explícito. A amostra 3, de C, tinha silhueta própria de marcador e ocupava menos do slot. Os drops rodavam em fases diferentes, então a avaliação de forma usou inventário e mão. São observações editoriais sem avaliador humano. [Ferramenta da folha cega](../evals/blind_plate.py)

## Piloto e correções

O Vale do Junco exercita uma prensa com BlockEntity, menu, inventário sincronizado e payload C2S. O componente do Passolargo registra usos e a durabilidade cai no servidor. O mod fornece cinco ferramentas reparáveis, tijolo, laje e escada, replantio de junco, preparo na fogueira, lebre com rig vanilla e textura original, efeito visual e sonoro, e ruína com loot. Cerca de dois segundos de inspeção da GUI mostram entrada, botão e progresso em leitura real. A amostragem com spark durou 9,745 s no thread do servidor. A medição prova o caminho de captura, com validade restrita à única cena. [Fontes e cenários](../evals/pilot-1.21.1)

| Evidência | Execução observada |
| --- | --- |
| Datagen | Provider `Recipes` escreveu 26 arquivos. A primeira chamada combinada executou `processResources` cedo demais e o GameTest ficou sem a receita. O pipeline separa geração e montagem e exclui `.cache`. |
| Compatibilidade | A consulta no JAR resolveu `GatherDataEvent.includeServer()Z` e rejeitou `GatherDataEvent$Client` e `EntityRenderState`. |
| Testes do kit | 37 testes Python, dois JUnit e as sete entradas de skills verificadas. A inspeção final do JAR do piloto encontrou zero erros e avisos de recursos. |
| GameTest dedicado | Quatro testes passaram. Houve conclusão e recarga de prensa, bloqueio por saída cheia, cultivo e receita de fogueira, e geração do início da ruína com inspeção da família de ferramentas. |
| Oficina no cliente | 60 passos e sete capturas em GUI 1× e 2×. O payload chegou ao servidor, uma espiga virou uma polpa e a reabertura preservou o conteúdo. A saída foi retirada pelo slot real. O Passolargo persistiu um uso e um ponto de dano. |
| Survival | 43 passos. A colheita rendeu uma semente e uma espiga. A semente foi replantada, a fogueira processou a polpa e o jogador recolheu e comeu o bolinho. A fome subiu de 13 para 18. Três quadros mostram a lebre saltando na direção da espiga. |
| Progressão | A cena de 34 passos montou nos slots dois cobres, um ferro e uma polpa. O servidor confirmou a retirada de dois bronzes e a captura mostrou as cinco ferramentas ao lado de referências de ferro e pedra. |
| Ruína | A primeira versão registrava o tipo com `size: 0` e o gerador montava zero peças, mesmo com template válido. A leitura de `JigsawPlacement` revelou o ramo. Com `size: 1`, o início passou no GameTest. A seed 617 encontrou uma ruína em `[-400, ~, -176]` e a 803, em `[80, ~, 64]`. Na cena de 21 passos, o jogador visitou o template, abriu o barril e retirou três sementes distribuídas entre slots. |
| Produção limpa | O instalador oficial carregou o bootstrap do servidor com o JAR em diretório separado. Tanto o modo normal quanto o JAR auxiliar de GameTests chegaram à exigência da EULA. Ambos ficam `skip`. O GameTest dedicado de desenvolvimento constitui a prova executada do lado físico servidor. |

O JAR final é `.mqdk-work/benchmark-pilot/build/libs/mqdk-benchmark-1.0.0.jar`. SHA-256 `0227a9a4b5dc02f02a1f7cfbb19a7c6255e76cf195354d64f44010ee049b74c7`. A última tentativa de servidor limpo está em `.mqdk-work/benchmark-release-check/report.json`. Os logs de cliente também registraram um erro de leitura do valor de opacidade de fundo da instância de teste. O cliente prosseguiu até a captura e encerrou após as cenas.

Os números de gameplay descrevem decisões e tempo de ação. A prensa leva 80 ticks por espiga. Cinco cobres e três lajes montam a prensa. Dois cobres, um ferro e uma polpa rendem dois bronzes. O jogador pode consumir a polpa na fogueira ou usar a mesma entrada para ferramentas, estocagem ou alvenaria. As provas automatizadas e capturas dão a execução e os custos. Diversão, descoberta espontânea sem instrução, aceitação artística por jogadores, carga multiplayer com dois clientes e p95 de frametime continuam sem medição. O [procedimento de avaliação](../evals/rubric.md) abrange essas fases.

Na inspeção editorial, usei as famílias de pedra e ferro para ajustar a largura dos cabos, tijolo de barro e de tufo para ajustar o tamanho das juntas, e trigo e cenoura para distinguir estágios de crescimento. Comparei a lebre com as variantes marrom e sal, o alimento com pão e biscoito, e a prensa com barril, tear e fornalha. Modos de luz, atlas e texturas usam os recursos vanilla da instalação. Overweight Farming ofereceu o princípio de aumentar a massa visível no estágio maduro. Fresh Animations ofereceu um comparador da pose de perfil. [Biblioteca por especialidade](../.agents/skills/mc-art-direction/references/biblioteca/README.md)

## Custo e escolha de ferramenta

| Alternativas | Medida local |
| --- | --- |
| Sete entradas completas ou rota selecionada | 16.691 B das entradas completas. A rota de produção e QA com uma referência de versão usou 7.666 B. A documentação Markdown integral tinha 84.424 B. |
| Catálogo ou recuperação seletiva | 228.568 B no catálogo. A consulta por metal e paleta devolveu três fichas em 2.623 B e 222 ms. |
| Fonte local ou página 1.21.1 | 138 B nas três assinaturas selecionadas, de 13.454 B na classe lida em 28 ms. A página oficial devolveu 62.438 B em 421 ms e dá contexto de datagen. [NeoForge Resources](https://docs.neoforged.net/docs/1.21.1/resources/) |
| RPC direto ou MCP individual | Quatro consultas equivalentes retornaram 5.712 B em 58 ms no RPC e 6.975 B em 125 ms no MCP. O MCP expôs 76 ferramentas em 46.344 B e levou 4,374 s para inicializar. As duas vias concordaram em escala de GUI e fome. |
| Log completo ou relatório compacto | 31.309 B do cliente, 9.748 B no relatório do cenário e 1.722 B nas observações selecionadas. Use o log completo ao investigar exceções. |
| Capturas separadas ou folha de contato | Sete PNGs somaram 1.401.074 B. A folha de revisão tem 447.922 B, com miniaturas de até 480 × 270. Os PNGs completos continuam sendo a referência para UV, texto e texels. |

As medidas de arquivo e de transporte usam bytes e tempo local. Os totais de tokens só são comparáveis entre turnos completos da mesma tarefa. [Script de custos](../evals/context_cost.py)

## Auditoria e evolução

- Jahrome cobre implementação, formatos e ferramentas de linha de comando. O MQDK mantém direção artística, decisões de design e provas específicas da versão. As entradas continuam separadas. Ative orquestração no ciclo completo e faça o caminho curto nas mudanças localizadas.
- A política de aceitação exige prova transitando por instalação, build, JAR e runtime conforme o risco. O piloto demonstrou limites da consulta de classes, do codec jigsaw e da montagem conjunta. O gate verifica a peça gerada, o tutorial ensina duas chamadas e a inspeção detecta `.cache` no JAR.
- O runner agora reabre somente o save que criou. Usa interações reais com MCTest, avalia o menu depois da resposta e encontra loot pelo ID nas posições variáveis. O diagnóstico de `/locate` preserva o dump do thread, e o caso de regressão verifica o início antes de buscar a distribuição.
- Para novas contribuições, guarde causa, reprodução, escopo e teste no projeto de origem. Promova a mudança com prova comparativa, mantenha APIs da versão no perfil e remova trechos redundantes quando um teste ou utilitário cumprir a mesma função. A aprovação do kit deve seguir a próxima rodada de tarefas inéditas com critérios equivalentes.

Os logs locais estão em `.mqdk-work/benchmark-*`. Os dois diretórios de chats estão em `%TEMP%/mqdk-benchmark-1211-v1` e `%TEMP%/mqdk-benchmark-1211-replay`. Use os resultados do harness para recuperar JAR, dados de runtime, tokens quando disponíveis e falhas observadas.


# Evidências das ferramentas externas

O fixture rodou em Windows 11 amd64, Java 21, Minecraft 1.21.1 e NeoForge 21.1.268. Os JARs opcionais foram preparados pelo lock do MQDK. Os arquivos de teste abaixo ficam em `.mqdk-work` nesta sessão e podem ser reproduzidos pelos [procedimentos](tools.md).

| Ferramenta e versão | O que foi executado | Artefato ou observação |
| --- | --- | --- |
| Photon 2.2.9 e LDLib2 2.2.43 | As duas bibliotecas iniciaram no cliente. A sonda Photon escreveu NBT comprimido e recuperou o emissor do `.fx`. A sonda LDLib2 inicializou a UI e resolveu o elemento nomeado. | `external-live-final/game/mqdk-external/orbit.fx` e `report.json`. O primeiro teste mostrou que consultar IDs antes de `init` retorna vazio. |
| Effekseer 1.70e e AAA Particles 2.0.0 | O editor CLI escreveu o contêiner EFKE. O runtime nativo leu tanto o debug do AAA quanto a exportação de 10.562 bytes, com quatro referências de textura. | `effekseer-170e-proof/circle.efkefc`. O SKFE 1810 do Effekseer 1.80.8 foi rejeitado nessa mesma versão do AAA. A prova cobre leitura nativa, e o projeto deve fornecer os materiais para a prévia visual. |
| GeckoLib 4.8.4 | A geometria e o clipe do MQDK apareceram nos caches de recursos processados após reload. | `external-live-final/game/mqdk-external/report.json`. |
| AzureLib 3.1.10 | O cache AzureLib recuperou o clipe com o ID do fixture. | Mesmo relatório runtime. |
| Player Animation Library 1.1.6 | A biblioteca parseou um clipe original do jogador com três keyframes. | Mesmo relatório runtime. A aplicação ao avatar e o comportamento em primeira pessoa devem ser verificados no mod consumidor. |
| Blockbench 5.2.4 | O codec oficial converteu Java JSON para BBModel e de volta, preservando dimensões e rotação Y de 22,5°. O preview carregou um PNG local e foi capturado em Chrome Headless Shell. O JSON passou no validador de assets usando os recursos 1.21.1. | `blockbench-proof/orbit.bbmodel`, `orbit-preview.json` e `view-textured.png`. |
| MCTest 1.21.1.1 | O Gradle produziu o JAR do commit fixado. Sua API local abriu mundo com seed 617, executou a concessão da ficha, consultou estado, capturou PNG de largura 1024 e encerrou o mundo e o cliente. | `external-live-final/scenario/report.json`, `give-fixture-item.json` e `frame-frame.png`. O cliente usa a rota WebSocket direta. |
| spark 1.10.109 | O sampler Java gravou um `.sparkprofile` local pelo comando de stop, e o resumo Java leu o protobuf real. | `external-live-final/scenario/*.sparkprofile` e `external-live-final/spark-summary.tsv`. O perfil final teve 5.255 ms e amostras da thread do servidor. Essa duração verifica a integração do sampler, e uma investigação de desempenho requer carga representativa. |
| MCDev MCP 2.2.1 | O CLI remapeou, decompilou e indexou 5.363 classes de 1.21.1. O adaptador stdio descobriu schemas e recuperou `net.minecraft.world.item.ItemStack`. | `external-mcdev-index.log`, `external-mcdev-tools.json` e `external-mcdev-itemstack.json`. |
| Pillow e FFmpeg | A suíte confirmou paleta e alpha, dimensões, montagens e sprites. FFmpeg produziu OGG Vorbis mono e oito frames de uma tomada de um segundo. | `external-media/tone.ogg` e `external-media/frames`. FFprobe confirmou codec, canais e duração. |
| LibreSprite 1.3 | O CLI portable exportou o sprite original do fixture como folha e metadados JSON sem interação manual. | `libresprite-batch3/sheet.png` e `sheet.json`, com quadro RGBA de 16 × 16. |
| JUnit Jupiter 5.11.4 e GameTests | Sete testes de domínio cobriram limites de carga. Três GameTests no servidor verificaram receita e round-trip NBT e no codec de rede. | `external-fixture/build/test-results/test/` e `external-junit-gametest.log`. |
| Glslang 16.7.0 | O CLI compilou e vinculou um par de shaders GLSL 150 em Windows. | `glslang-proof/probe.vert` e `probe.frag`. O teste de um shader com imports Mojang permanece dependente do pipeline gráfico do mod. |

A JAR principal do fixture passou na inspeção com os perfis externos selecionados. O pacote de pesquisa guarda pins e receitas para preparar os utilitários localmente. Partículas compostas em movimento, custo de GPU, comportamento de UI em várias escalas, combinações com outros mods e multiplayer dedicado exigem cenários representativos do produto.

MCTest e o fixture de runtime fornecem resultados próximos do momento da ação. Use as observações e as cópias reduzidas para contexto do agente. Use logs completos, PNGs e perfis só quando o diagnóstico pedir. O trabalho inicial de baixar dependências e indexar a fonte pode levar minutos. Para uma assinatura pública já presente no projeto, a consulta local com `javap` evita esse custo.

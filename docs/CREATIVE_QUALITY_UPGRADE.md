# MQDK Art Director Edition

## Missão

Elevar a qualidade dos mods que o Codex ajuda a criar, da primeira hipótese jogável ao refinamento em jogo. O MQDK deve orientar decisões de design, direção de arte, modelagem, animação, efeitos, áudio e UX, com evidências que permitam a outra sessão revisar o resultado. A edição evolui as sete skills, o instalador, as ferramentas e os fixtures existentes e propõe uma oitava skill canônica de orquestração artística. [Baseline, estado e critérios por marco](UPGRADE_PROGRESS.md)

## Requisitos permanentes

- Windows, Minecraft Java 1.21.1, NeoForge 21.1.x, Java 21, Mojang Official Mappings e Gradle Wrapper. Preserve os pins do consumidor. Quando uma assinatura importar, confira o JAR e o código resolvidos. Concentre detalhes de plataforma no perfil NeoForge da skill de QA. [Perfil NeoForge 1.21.1](../.agents/skills/mc-quality-assurance/references/neoforge-1.21.1/index.md)
- Distribua as skills a partir de `.agents/skills`. Preserve a coexistência com as skills de Jahrome, originais e instaladas, e aproveite os complementos úteis. Empregue fixtures, o laboratório visual e consumidores sintéticos descartáveis. O escopo é o MQDK e dispensa qualquer mod particular. [Jahrome](https://github.com/Jahrome907/minecraft-agent-skills)
- Use Vanilla+ por padrão e siga o estilo explícito do usuário. Antes do briefing, abra duas âncoras do Minecraft 1.21.1 e a entrada aplicável da biblioteca. Registre forma, luz, material e encaixe e confira cada família em jogo. Preserve assets aprovados e o uso legítimo de recursos vanilla, respeitando direitos de transmissão e redistribuição. [Biblioteca](../.agents/skills/mc-art-direction/references/biblioteca/README.md) · [Ficha de revisão](../.agents/skills/mc-asset-craft/templates/revisao-vanilla.md)
- Reuse capacidades comprovadas e mantenha integrações externas opcionais. Adicione ferramenta ou dependência somente quando uma lacuna reproduzível justificar. Preserve a instalação, atualização e remoção públicas. [Instalação](install.md)

## Política de autoria raster

GPT/ChatGPT é o diretor artístico e o crítico. Interpreta visão e público, seleciona referências, especifica estilo e requisitos técnicos, planeja folhas, escreve um briefing por asset e decide por ID o que aprovar ou corrigir. **Nano Banana 3 é o artista raster prioritário** para todo novo asset 2D autoral e para revisões artísticas solicitadas, inclusive texturas inéditas de VFX. Quando a rota estiver indisponível, registre a pendência e avance nas tarefas técnicas independentes. Qualquer outro pintor ou gerador, pintura procedural ou recoloração como substituto de autoria exige autorização explícita.

Codex compõe folhas deterministicamente, recorta, normaliza e valida conforme o contrato aprovado, integra recursos, constrói geometria, UVs, rigs e código, renderiza e faz QA. Shaders e VFX procedurais pertencem à autoria técnica. Transformações mecânicas registram o insumo, a operação e o hash de saída. Uma mudança estética volta ao artista. Receitas e instruções antigas de pintura pelo agente devem ser reconciliadas no marco 2. Os geradores históricos dos fixtures continuam úteis para reproduzir suas provas.

| Responsável | Contrato |
| --- | --- |
| `mc-art-orchestrator` proposta | Ativa a política, coordena inventário, briefing, handoff, importação, decisão artística e evidência. Mantém um ponto de entrada canônico e delega o conhecimento especializado. |
| `mc-quality-orchestrator` | Coordena o ciclo completo e chama a orquestração artística por necessidade. |
| `mc-art-direction` | Fornece referências, critérios de estilo, forma, luz, material e leitura. |
| `mc-asset-craft` | Processa e integra recursos com operações determinísticas, ferramentas de geometria e validação. |
| `mc-game-design` e `mc-game-feel` | Fornecem intenção, papel de cada asset, cenário e linha do tempo de feedback. |
| `mc-quality-assurance` e `mc-knowledge-evolution` | Verificam o que chegou ao jogo, registram evidências e extraem aprendizados de falhas reproduzíveis. |

## Contrato de trabalho artístico

1. **Ordem e inventário.** Defina um ID estável por asset e uma revisão separada. Registre família, destino no pack, dimensões nativas, alpha, orientação, quadros, UVs, cena e critério artístico. Por referência, registre origem, função, hash e permissões de envio e redistribuição. Use tantas referências quanto o briefing conseguir explicar e o artista conseguir distinguir, respeitando o limite da interface.
2. **Duas folhas.** Prepare uma folha de direção, com referências, anotações e escala, e uma folha técnica, com fundo e máscara especificados, posições, áreas de recorte e ordem explícita. Use coordenadas inteiras, origem mais índice vezes passo, dimensões, gutters e escala inteira quando aplicável. Mantenha rótulos fora da pintura. Forneça fontes nativas, mapa de UV e máscara por ID quando pertinentes. Defina o tamanho por família, modelo, interface e animação. Preserve pixels nativos e use ampliação por vizinho mais próximo quando a visualização exigir.
3. **Retorno e revisão.** Preserve o original e a vinculação ao lote e à revisão. Registre os hashes do retorno, do derivado e do recurso integrado. Valide assinatura e decodificação PNG, dimensões, alpha, recorte, células, quadros e UV. Revise conteúdo, alinhamento, silhueta, luz, material e encaixe a 1× e na cena. Dimensões externas compatíveis permitem verificar o canvas. A inspeção da grade e da arte verifica a precisão de pixel, a posição e o conteúdo. Mantenha retornos ambíguos ou reprovados em revisão. Formule uma correção localizada por ID, preserve áreas aceitas quando possível e vincule a aprovação à mídia e ao hash testados em jogo.
4. **Promoção.** Importe somente a revisão aprovada e confirme seu hash no pack ou JAR. Registre a captura de cada família em uso e a decisão com sua cena. Um asset alterado precisa de nova conferência. [Armazenamento e evidências](UPGRADE_PROGRESS.md#evidências-e-pacotes-de-arte)

### Caminhos de execução nos marcos 2 e 3

- **Manual no Gemini.** Exporte o briefing, manifesto, folhas e insumos autorizados. O operador confirma o modelo disponível, envia o pacote, baixa o original em tamanho integral e devolve os arquivos pelos IDs. O caminho por arquivo funciona sem chave de API. Confirme na interface o modelo, anexos, formato e exportação disponíveis para a conta. A ajuda descreve download de 1K e de 2K em planos elegíveis, além de PNG transparente quando solicitado e disponível. Confira os bytes recebidos. Cada envio ou devolução que depende do operador conta como intervenção manual. [Ajuda do Gemini](https://support.google.com/gemini/answer/14286560?co=GENIE.Platform%3DDesktop&hl=en) · [Nano Banana 3](https://deepmind.google/models/nano-banana/nano-banana-3/)
- **Adaptador opcional Google Cloud.** Projete a rota `generateContent` para `gemini-nano-banana-3` em `locations/global`, com configuração de projeto, faturamento e credencial gerenciada em ADC/OAuth. A prévia local lista destino, escopo, hashes, arquivos e teto de gasto. Transmita e gaste somente sob autorização explícita no lote. Uma resposta ambígua exige conciliação antes de reenviar. Use a mesma importação local do caminho manual. O primeiro teste usa respostas simuladas. A chamada real depende da configuração e autorização. Uma assinatura ChatGPT e o acesso ao Gemini de consumo têm permissões próprias. [Guia Google Cloud](https://docs.cloud.google.com/gemini/platform/models/guides/gemini-nano-banana-3)
- **Controles de referência para a API.** O guia de Cloud documenta presets 1K, 2K, 4K e 8K e dimensões personalizadas na faixa aproximada de 0,26 a 4,2 MP e razão de 1:8 a 8:1. Use `imageSize` personalizado sem `aspectRatio` e peça PNG e transparência quando aplicáveis. Na edição por máscara, use base opaca e máscara binária PNG sem perdas com as mesmas dimensões, até 2K, com branco para editar e preto para preservar. Verifique o tamanho retornado e compare os pixels externos à máscara quando a preservação for necessária. A composição local pode restaurar áreas aceitas. O limite de referências depende do endpoint, interface e operação, incluindo upscale. Trate 14 como capacidade de referência documentada para a rota aplicável, sujeita a confirmação, e envie o conjunto útil e legível. Reconfirme os limites na implementação. [Limites Cloud](https://docs.cloud.google.com/gemini/platform/models/capabilities/gemini-image-generation-limitations) · [Edição por máscara](https://docs.cloud.google.com/gemini/platform/models/capabilities/mask-edit-images) · [Gemini Developer API](https://aistudio.google.com/docs/image-generation)
- **Pacote portátil para ChatGPT.** Exporte uma síntese da política canônica, briefing, manifesto, referências autorizadas e prévias. Instrua a sessão a responder por ID com aprovação, motivo ou correção localizada. O pacote permite direção e crítica fora do Codex. A execução, validação dos bytes e integração ocorrem localmente quando o retorno é importado. A skill local exige um host que a disponibilize.
- **Autonomia.** One-shot significa uma intervenção inicial e iterações autônomas dentro do escopo. Só cabe alegar esse modo em uma execução com adaptador configurado, insumos liberados, gastos previamente autorizados e ausência de handoff manual. Registre separadamente tokens de entrada e saída, imagens por resolução, transmissão, custo observado, tentativas e intervenções humanas.

## Princípios de qualidade

- Comece pela menor fatia que prove a hipótese mais arriscada. Prefira contexto seletivo, código, manifestos, fontes editáveis e evidências estruturadas. Registre condições, comandos e referências que explicam cada decisão. Conserve resultados anteriores e refaça somente o gate afetado.
- Classifique a maturidade por capacidade. **1** conhecimento documentado, **2** ferramenta disponível, **3** integração programática, **4** runtime validado, **5** autoria autônoma, **6** revisão e refinamento, **7** ganho experimental demonstrado. Uma captura visual, teste de carregamento e comparação controlada respondem a perguntas diferentes.
- Defina antes da prova a cena, o observável, os limites e o critério de decisão. Preserve falhas e saltos justificados. Use até dois refinamentos focados, salvo autorização para ampliar. Encerre o lote quando o critério for atendido ou registre o bloqueio com a última revisão preservada.

## Oito marcos

| Marco | Escopo |
| --- | --- |
| 1. Game design e game feel | Alternativas, profundidade, descoberta, protótipo, balanceamento e linha do tempo de feedback. |
| 2. Direção e pacotes de arte | Orquestração canônica, inventário, briefing, folhas, pacote manual, prévia do adaptador e pacote portátil. |
| 3. Validação, importação e revisão | Processamento comum aos dois caminhos, decisões por ID, correção localizada e promoção com prova em jogo. |
| 4. Modelos, UVs, rigs e animações | Fontes editáveis, geometria, UV, poses, curvas, keyframes, reexportação e captura. |
| 5. VFX | Efeitos nativos e externos, parâmetros, playback, legibilidade, ciclo de vida e desempenho. |
| 6. Áudio e UX | Composição, feedback sincronizado, descoberta, acessibilidade e consistência da interface. |
| 7. Integração e QA | Consumidores independentes, testes, automação in-game, interoperabilidade e economia de contexto. |
| 8. Benchmark e distribuição | Comparação progressiva, revisão cega, custos e distribuição compatível. |

## Conclusão e continuidade

Cada marco fecha pelo ponto de entrada normal e pelos critérios verificáveis da sua ficha. Registre comandos, versões, hashes, limites, evidências e bloqueios. Em mudanças de ferramentas, rode a suíte e o roteamento descritos no README. Atualize o changelog quando houver mudança de comportamento. Faça o smoke de dependências cedo e reserve a comparação cara para depois dos gates baratos. [Comandos do repositório](../README.md) · [Estado e retomada](UPGRADE_PROGRESS.md#retomada-em-outra-sessão)

Esta preparação congela a referência e documenta a execução futura. A primeira sessão de implementação recebe apenas o marco, o objetivo, o escopo autorizado e o orçamento. A ficha correspondente fornece o ponto de entrada e o próximo gate.

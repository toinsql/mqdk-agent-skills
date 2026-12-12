# Atualização de qualidade criativa do MQDK

## Missão

Elevar a qualidade dos mods Minecraft produzidos pelo Codex em criatividade, gameplay, game feel, pixel art, modelagem, animação, VFX, áudio e UX. Evoluir as sete skills e as ferramentas existentes para que o agente consiga conceber, produzir, testar em jogo, revisar e corrigir uma fatia até a entrega. One-shot significa uma intervenção inicial do usuário, com iterações autônomas dentro do mesmo trabalho.

## Requisitos permanentes

- Windows, Minecraft Java 1.21.1, NeoForge 21.1.x, Java 21 e Mojang Official Mappings. Preserve os pins resolvidos e o Gradle Wrapper do consumidor. Quando uma assinatura importar, confira o JAR e o código da versão resolvida.
- Preserve as sete skills canônicas em `.agents/skills` e a coexistência com as skills de [Jahrome](https://github.com/Jahrome907/minecraft-agent-skills). Reutilize as skills Minecraft instaladas e preserve as originais. Registre lacunas com reprodução antes de acrescentar uma ferramenta ou regra.
- Direção Vanilla+ por padrão. O estilo solicitado pelo usuário prevalece. Para cada família de textura, abra duas âncoras da instalação 1.21.1 e a biblioteca artística antes de desenhar. Revise forma, luz, material e encaixe, valide o PNG final e capture a família no contexto em jogo. [Ficha de revisão](../.agents/skills/mc-asset-craft/templates/revisao-vanilla.md)
- Use fixtures, o laboratório e consumidores sintéticos descartáveis. Mantenha o escopo fora de mods particulares. Ferramentas externas continuam opcionais e os dados locais ficam em `.mqdk-work` ou em diretórios temporários. Preserve os fluxos públicos de instalação, atualização e remoção.

## Princípios de qualidade

- Comece pela menor fatia jogável que responda à hipótese de maior risco. Conserve funcionalidades comprovadas e critérios de aceitação durante as correções. Use uma implementação inicial e até dois passes de refinamento por marco. Se a mesma dependência externa falhar duas vezes, prove o caminho disponível que atende ao briefing e registre o restante.
- Priorize qualidade por token. Abra o ponto de entrada da etapa e a referência que resolve a próxima decisão. Prefira consultas precisas, scripts, assets editáveis, cenários, fixtures e resultados estruturados. Use Markdown para decisões e procedimentos que uma sessão precisa ler.
- Distinga o que a evidência demonstra. Os níveis são **1** conhecimento documentado, **2** ferramenta disponível, **3** integração programática, **4** runtime verificado, **5** autoria autônoma, **6** revisão e refinamento e **7** ganho experimental demonstrado. Registre observáveis reais e preserve `fail` e `skip` com as razões. Declare o alcance de testes, avaliações editoriais e métricas.

## Etapas

| Etapa | Escopo |
| --- | --- |
| 1. Game design e game feel | Comparar alternativas de design, prototipar decisões no survival, medir custos e alinhar o input, a autoridade do servidor e a resposta audiovisual. |
| 2. VFX | Produzir e parametrizar efeitos com caminho nativo, Photon com LowDragLib e Effekseer com AAA Particles, conforme a cena. Provar playback, legibilidade, ciclo de vida e custo. |
| 3. Modelagem e animação | Criar modelos, rigs, UVs, poses, curvas e keyframes editáveis no Blockbench. Provar exportação, integração e revisão no runtime compatível. |
| 4. Arte | Produzir e refinar pixel art, texturas, materiais, modelos e iconografia. Validar cada família na direção solicitada, em escala real e em jogo. |
| 5. Áudio e UX | Compor sons, sincronizar feedback, melhorar descoberta, interface e acessibilidade, e provar o fluxo sob diferentes condições de uso. |
| 6. Integrações e QA | Verificar a distribuição e projetos independentes. Reusar MCTest, MCDev MCP, JUnit, GameTests e o QA de cliente e servidor. Manter a evidência compacta e os artefatos de teste fora do JAR do produto. |
| 7. Benchmark | Comparar Jahrome, Jahrome com o MQDK de base e Jahrome com o candidato. Verificar o harness antes das rodadas caras e avaliar tarefas inéditas com critérios e evidências definidos antes da execução. |

A preparação da etapa 6 antecede as provas que dependem da instalação. A etapa 1 fornece a ação e a linha do tempo às etapas 2, 3 e 5. A revisão de textura começa no primeiro asset e fecha na etapa 4. As etapas 2 e 3 podem usar âncoras provisórias até a integração. Complete a etapa 6 antes de promover resultados da etapa 7. [Estado e dependências por etapa](UPGRADE_PROGRESS.md)

## Conclusão e continuidade

Uma etapa fecha quando a entrega reproduzível passa pelos critérios da sua ficha, os assets e o artefato final correspondem ao que foi revisado, e os comandos, versões, resultados e limitações estão registrados. Verifique a alteração pelo ponto de entrada normal e preserve os gates anteriores. Em mudanças de ferramentas, rode a suíte e o roteamento descritos no [README](../README.md). Quando houver mudança de comportamento, atualize o changelog.

Um novo chat recebe **o número da etapa, o objetivo e a autorização de escopo**. Ele abre este documento, as seções comuns e somente a etapa designada em [UPGRADE_PROGRESS.md](UPGRADE_PROGRESS.md). Confere a base e a primeira evidência pendente, abre os arquivos daquela etapa conforme necessário e executa a menor prova que atende ao critério. Ao fechar o marco, registra resultado, caminho da evidência e próximo passo na ficha da etapa. A [estrutura local de evidências](UPGRADE_PROGRESS.md#evidências-e-resultados) concentra os dados brutos e permite retomar o trabalho com um resumo.

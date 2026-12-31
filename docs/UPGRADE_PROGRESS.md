# Baseline e progresso da Art Director Edition

## Fechamento da rodada inicial · 14/12/2026

Candidata local **0.3.0**, oito skills. Consulte a [avaliação com métricas e limitações](avaliacao-ade.md), o [guia de arte](arte.md) e a [migração](install.md#ativar-e-migrar). A tabela resume o estado atual. As fichas e calibrações abaixo preservam as condições originais.

| Marco | Evidência e limite atual |
| --- | --- |
| 1 · Design e game feel | Piloto da prensa revalidado no marco. Sino novo exercitado como lógica Java. Descoberta, prazer e resposta em cliente permanecem sem medição para o sino. |
| 2 · Direção | Inventário, montagem, exportação determinística e prévia local disponíveis. Prumo exercitado até o limite do briefing. |
| 3 · Retorno | Correção por ID, validação e aplicação sintéticas. WAITING_FOR_ART para retorno real, crítica e capturas integradas. |
| 4 · Rigs | [Bancada e round-trip](../fixtures/rigs/EVIDENCE.md) preservados na distribuição. Pintura e habitat pendentes. |
| 5 · VFX | [Fontes e ensaios](../fixtures/vfx/EVIDENCE.md) incluídos. Pintura de V001, medição de GPU e sincronização em servidor dedicado continuam pendentes. |
| 6 · Áudio e UX | [Cenários MCTest](../evals/marco-6/README.md) com e sem som. Escuta prolongada, narrador e sincronização por frame continuam abertos. |
| 7 · Integração | Dois consumidores locais, migração, coexistência, Wrapper, JAR e três GameTests. Sem instância limpa com EULA aceita para dois clientes e reentrada. |
| 8 · Distribuição | Rodada inicial B/C encerrada no escopo técnico. Sem comparação artística real, ablação, expansão, instalação global ou publicação. |

## Baseline e reprodução

| Referência | Identificador e alcance |
| --- | --- |
| Git imediatamente anterior à Art Director Edition | Commit `d4edf01f0f6e8ea382a1d37444b600ac52b1e51b`, árvore `4afbd83ba27dd15762a5ae9b06f2cc45184fbc2b`. Contém a preparação criativa anterior e seus dois documentos completos. |
| Base técnica publicada | Commit `0908dca0be3b9f34da365e57d68bc7aa1d635df7`, tag local `v0.2.0`, árvore `d1105d8ea7679e3ef04e7f9aa069122bebc8aaea`. |
| Cópia local de trabalho | `.mqdk-work/creative-quality-upgrade/baseline/source/`, com 227 arquivos selecionados, incluindo capacidades locais ainda fora do Git. SHA-256 de `.mqdk-work/creative-quality-upgrade/baseline/manifest.json` igual a `a2b2e39f2e1149f2e18c6a30c949c4772bf7e291cdbe81c85b80264a1d8e8d16`. |
| Calibração histórica | `.mqdk-work/creative-upgrade/baseline/`, com 214 arquivos congelados. SHA-256 de `.mqdk-work/creative-upgrade/baseline.json` igual a `c717104dbbea76a4ed6699c4531995d4aafbfac6af17b72de152f3a34b704688`. Use essa cópia para interpretar aquela comparação. |

Antes desta preparação, o índice estava vazio e havia 37 caminhos rastreados modificados e 125 arquivos não rastreados. Os 227 arquivos selecionados foram conferidos byte a byte com a árvore de trabalho antes da edição. O snapshot é um inventário selecionado de insumos técnicos. O manifesto não captura toda a árvore de trabalho, instalações globais, caches, credenciais, ferramentas externas ou estado de execução.

Para reproduzir a referência Git, extraia `git archive d4edf01f0f6e8ea382a1d37444b600ac52b1e51b` em uma pasta nova. Para reproduzir a referência de trabalho selecionada, valide o manifesto, copie `baseline/source/` para outra pasta vazia e acrescente os dois documentos anteriores extraídos do mesmo commit Git. Em outro host, transfira o snapshot somente por armazenamento privado autorizado. Sem o snapshot, registre o insumo local como indisponível e identifique a variante Git usada. Confira o perfil, os pins e o ambiente de cada prova. Preserve os arquivos originais e faça as execuções em uma cópia descartável.

Na raiz do repositório, verifique o manifesto e cada caminho antes de usar o snapshot.

```powershell
@'
import hashlib
import json
from pathlib import Path

base = Path(".mqdk-work/creative-quality-upgrade/baseline")
raw = (base / "manifest.json").read_bytes()
if hashlib.sha256(raw).hexdigest() != "a2b2e39f2e1149f2e18c6a30c949c4772bf7e291cdbe81c85b80264a1d8e8d16":
    raise SystemExit("Hash do manifesto divergente")
manifest = json.loads(raw)
source = base / "source"
expected = manifest["files"]
found = {file.relative_to(source).as_posix() for file in source.rglob("*") if file.is_file()}
different = [name for name in sorted(found & set(expected))
             if hashlib.sha256((source / name).read_bytes()).hexdigest() != expected[name]]
if different or found != set(expected) or len(found) != 227:
    raise SystemExit({"alterados": different, "ausentes": sorted(set(expected) - found),
                      "extras": sorted(found - set(expected))})
print(manifest["commit"], len(found), "arquivos conferidos")
'@ | uv run --no-project python -B -
```

## Estado inicial e histórico

Na baseline havia sete skills canônicas, instalador, validadores, templates, biblioteca pesquisável, laboratório visual, fixture NeoForge e harness. O perfil exercitado usa NeoForge `21.1.268`. As 13 skills Jahrome instaladas no ambiente auditado correspondiam a `22fce5ac4bb0fd5b4bbe653848350558f7e6349a` após normalização de fins de linha. Os complementos instalados de animação e VFX continuam opcionais. A biblioteca auditada tem 184 identidades e 52 visualmente observadas. Preserve seus índices, fontes e provas. [Índice](index.md) · [Verificação de arte](art-verification.md)

Use a documentação histórica para revalidar somente as capacidades afetadas. As execuções já registradas incluem 44 testes de ferramentas, 8 casos de roteamento, 3 GameTests de base e 4 do piloto, a distribuição em pasta local, e provas em cliente de prensa, efeitos e rig. A produção parou no gate de EULA. O benchmark de calibração obteve 3/3 GameTests em B, C e D com maior custo de entrada em D. A rota econômica posterior aguarda nova medição. O comparativo A/B/C anterior continua documentado com seu alcance original. A rodada inicial desta edição tem nomenclatura e escopo próprios, registrados na avaliação acima. [Histórico criativo](creative-upgrade.md) · [Provas externas](external-verification.md) · [Benchmark anterior](benchmark-1.21.1.md) · [Harness](../evals/README.md)

O conteúdo integral dos planos anteriores permanece acessível via `git show d4edf01f0f6e8ea382a1d37444b600ac52b1e51b:docs/UPGRADE_PROGRESS.md` e `git show d4edf01f0f6e8ea382a1d37444b600ac52b1e51b:docs/CREATIVE_QUALITY_UPGRADE.md`. O mapeamento das etapas antigas é 1 → 1, 2 → 5, 3 → 4, 4 → 2 e 3, 5 → 6, 6 → 7 e 7 → 8. Os marcos 4 e 5 também consomem os novos contratos de raster.

**Registro da edição.** A preparação está documentada. Cada ficha registra seu estado, evidências e limites. Para economizar tokens, carregue uma ficha e uma referência por decisão. Expanda o contexto somente se falhar um gate. Fixe o mesmo orçamento de tokens por braço quando o provedor oferecer esse controle e registre o consumo de entrada e saída. Qualquer chamada paga ou transmissão via adaptador exige autorização explícita e teto de gasto. Registre tokens medidos pelo provedor, imagens e número de intervenções. Preserve a indicação de indisponibilidade quando faltar telemetria.

## Marco 1 — Game design e game feel

- **Estado e revalidação.** Parcial no baseline. Cenários do piloto exercitam destinos de um recurso, rejeição, teclado, repetição e reabertura. Reuse o cenário da prensa. Falta comparação controlada das propostas e evidência de descoberta sem instrução.
- **Arquivos e dependências.** Comece pelo [template de cenário](../.agents/skills/mc-game-design/templates/cenario.md), pela [skill de game feel](../.agents/skills/mc-game-feel/SKILL.md) e pelos [cenários do piloto](../evals/pilot-1.21.1/). Entregue decisão de design, cena e linha do tempo aos marcos 2, 4, 5 e 6.
- **Saída.** Compare até duas alternativas de uma mecânica sob recursos iniciais, cenário e seed equivalentes e com âncora vanilla. Registre custo, resultado, primeiro ciclo, repetição e rejeição, incluindo input, aceitação no servidor e feedback. Use JUnit para regras puras, GameTest para consequências e captura de cliente para temporização. Exija observação de jogadores para alegações de descoberta espontânea ou diversão.
- **Risco e orçamento.** Mitigue opção dominante, vazamento de pistas e efeito antes da confirmação. Uma mecânica, duas alternativas, até dois passes focados e nenhuma imagem gerada exigida.

### Registro de execução

- **Estado em 12 de dezembro de 2026.** Marco 1 encerrado com o comparativo determinístico e a revalidação do piloto em cópia descartável de Minecraft 1.21.1, NeoForge 21.1.268, Java 21 e MCTest 1.21.1.1.
- **Arquivos.** [Design](../.agents/skills/mc-game-design/SKILL.md), [ficha de cenário](../.agents/skills/mc-game-design/templates/cenario.md), [padrões de design](../.agents/skills/mc-game-design/references/padroes-de-design.md), [game feel](../.agents/skills/mc-game-feel/SKILL.md), [timing e perfis](../.agents/skills/mc-game-feel/references/timing.md) e [cenário e fixture da prensa](../evals/marco-1/README.md). Os casos partem da biblioteca de referência e registram observação, teste original e fonte do autor. A prensa usa os recursos existentes do piloto.
- **Decisão.** Preserve a prensa com destinos no piloto. Nos usos 1, 10 e 30, rendimento produziu 2, 20 e 60 porções. Destinos produziu 1, 6 e 15 porções e atendeu 0, 4 e 5 encomendas de liga. Ao zerar o metal, reservou 10 polpas. Ambos gastaram 80, 800 e 2.400 ticks de prensa. Duas rotas competem pela mesma polpa e a liga do piloto habilita avanço terrestre por durabilidade. Teste de receita e itinerário de recursos sustentam a decisão no escopo do protótipo.
- **Timeline.** Com confirmação simulada no tick 3, o perfil polido acusou tentativa no tick 0, manteve o contato e a transformação no tick 83 e repousou no 95. Com a mesma regra, o maior passo do avanço do êmbolo foi 0,1983 do curso com easing e 1,0 em degrau. Na fixture, rejeições por falta de entrada ou saída cheia conservaram o estoque e omitiram consequência, som e VFX de sucesso. A curva é provisória.
- **Comandos e resultados.** `uv run --no-project python evals/marco-1/prensa.py` passou, com amostras por tick, custos e rejeições em `artifacts/comparacao-final.json`. `uv run --no-project --with-requirements requirements-test.txt python -m unittest discover -s tests -v` passou 44 testes. `uv run --no-project python evals/run.py` validou oito casos e sete pontos de entrada. Na cópia do piloto, `gradlew.bat --offline --console=plain -I <package.gradle> build benchmarkGameTestJar runGameTestServer` passou 2 JUnit do Passolargo e 4 GameTests, incluindo retomada sem saída duplicada, saída cheia e receita de fogueira. Use `logs/unittest.log`, `logs/roteamento.log` e `logs/gradle.log` na execução local.
- **Cliente e recuperação.** Os primeiros lançamentos excederam o limite de prontidão com a etapa de assets. Na cópia, `play.py` foi chamado pelos adaptadores locais `play_recursos.py press-feedback` e `play_offline.py progression`, com a tarefa `downloadAssets` omitida após os assets estarem disponíveis. Foram repostos os textos e sons da definição existente do piloto. A prensa passou 38 etapas, com rejeição em repouso, aceite verificado pelo bloco ativo com 74 ticks restantes, produção, coleta e nova saída após reabrir o save. As capturas mostram texto traduzido e legendas de início e conclusão. A progressão completou as 34 etapas e confirmou dois bronzes na grade vanilla. O encerramento desse cenário expirou em `world.leave` após a confirmação.
- **Evidências e limites.** O relatório, logs, hashes, scripts de recuperação e capturas estão em `.mqdk-work/art-director-edition/evidence/e01/prensa-617/`, com índice em `report.json`. A repetição da fixture produziu o mesmo SHA-256. A variante de rendimento e a curva polida foram avaliadas na fixture. O piloto fornece checkpoints em cliente integrado. Latência ponta a ponta, áudio percebido, contato frame a frame, multiplayer, descoberta espontânea e diversão ficaram sem medição. A decisão de design, a cena e a timeline estão prontas para consulta nas fichas e no cenário.

## Marco 2 — Direção artística, inventário e pacotes de briefing

- **Estado.** Núcleo de direção, montagem e handoff concluído em 12/12/2026. [`mc-art-orchestrator`](../.agents/skills/mc-art-orchestrator/SKILL.md) é a entrada canônica. Direção, asset craft, game feel, orquestração geral e QA usam o mesmo fluxo. GPT/ChatGPT decide e critica. Nano Banana 3 pinta. A montagem aproveita `references.py` e `vanilla.py` para curadoria e Pillow para operações determinísticas.
- **Arquivos.** [CLI](../.agents/skills/mc-art-orchestrator/scripts/art_pack.py), [schema editorial](../.agents/skills/mc-art-orchestrator/references/manifest.schema.json), [schema do pacote](../.agents/skills/mc-art-orchestrator/references/package.schema.json), [contratos e comandos](../.agents/skills/mc-art-orchestrator/references/workflow.md), [perfis Google](../.agents/skills/mc-art-orchestrator/references/google.md), [fixture](../fixtures/art-pack/README.md) e [testes](../tests/test_art_pack.py). O exportador público inclui a fixture e a skill.
- **Prova representativa.** O inventário estático encontrou nove arquivos no fixture selecionado. O plano editorial estabeleceu nove IDs em uma família, com I001 EDIT em PNG do fixture, I002 CREATE, M001 KEEP com seis faces, T001 CREATE em UV 64×32 e U001–U005 CREATE com painel 176×166 e estados normal, hover, pressed e disabled. As três páginas fixam S por folha. Os ícones 16×16 ocupam 128×128 na página de 2048×2048 a S=8. O UV ocupa 512×256 a S=8. O painel ocupa 704×664 a S=4. Os testes confrontam as seis coordenadas do atlas com o JSON do modelo.
- **Curadoria e permissão.** Foram abertas as cinco âncoras verificadas do JAR Minecraft 1.21.1, com estudos de luz do cobre, escala da pepita, massas do bloco, rebaixo da fornalha e chanfro do botão. Elas têm dimensões e hashes no manifesto e imagens somente na folha privada. Oreganized entrou por link e observação atribuída à biblioteca. R006 traz as vistas ortográficas originais da fixture e é a única imagem de referência no pacote. Os controles de handoff e dry-run preservaram esse conjunto.
- **Evidência de montagem.** Em `.mqdk-work/art-director-edition/evidence/e02/`, veja `inventory.json`, `curation-final/REF-001.png` (privado), `demo/survey-gauge/r01/INDEX.md`, `demo/dry-run-custom.json`, `demo/dry-run-mask.json` e `demo/mock-review/review.json`. A correção simulada usou o próprio TARGET para verificar o recorte de I001, a máscara restrita e a preservação do original. `demo/survey-gauge-r01.zip` e `reproduction/survey-gauge-r01.zip` coincidiram com SHA-256 `3bd9d040a1c33a8c94e37cc01db8b435def1fd072a97a2c3f6c74dccb7db8e38`. O manifesto tem SHA-256 `611d65978caf977d919e1dc9438aa10d4139c30888596b97508004e60f63eb31`.
- **Verificação.** `uv run --no-project --with-requirements requirements-test.txt python -m unittest discover -s tests -v` passou com 55 testes, incluindo alinhamento, overflow de grade e referência, IDs e vínculos inválidos, dimensões, máscaras, proteção de KEEP, saída transparente, hash e determinismo de ZIP. `uv run --no-project python evals/run.py` validou nove casos e oito entradas. `uv run --no-project python evals/run.py discover --codex (Get-Command codex.exe).Source` encontrou as oito skills no workspace. `scripts/public_bundle.py` preparou 247 arquivos. `install`, `status`, `update` e `remove` passaram em um consumidor temporário fora do checkout. Logs em `e02/tests-final.log`, `e02/routing.log`, `e02/discovery.log` e `e02/distribution.log`.
- **Limites.** Zero anexos enviados, chamadas ao modelo ou créditos consumidos. Os dois perfis do adaptador formaram prévias locais. O app manual depende do modelo e da resolução disponíveis na conta. A visão estática exige que o diretor confirme as relações via código. O retorno artístico real, a importação e as capturas em jogo seguem para o marco 3. As alterações ficaram na árvore de trabalho porque a reprodução depende de arquivos anteriores ainda fora do Git.

## Marco 3 — Validação, importação e revisão de retornos

- **Estado em 12/12/2026.** Infraestrutura concluída. Arte em `WAITING_FOR_ART / real-provider-not-tested`. O [handoff manual](../.agents/skills/mc-art-orchestrator/references/returns.md) retoma o pacote do marco 2 sem chave ou serviço externo. O [ensaio reproduzível](../fixtures/art-pack/README.md) usa material sintético rotulado e conduz o importador da devolução à aplicação.
- **Handoff manual atualizado.** O ChatGPT organiza prompts, bases, máscaras e folhas autorizadas por lote. O usuário faz o upload para o Nano Banana 3 e devolve os PNGs originais no ChatGPT. A cláusula de fundo transparente aparece na geração e na correção. O ZIP revisado do medidor está em `e03/manual-default/survey-gauge-r01-manual.zip`, com o índice `ENVIO-MANUAL.md` e a mensagem para o upload em `CHATGPT.md`.
- **Contrato.** [art_return.py](../.agents/skills/mc-art-orchestrator/scripts/art_return.py) guarda o original, verifica a grade por round-trip, vincula máscaras e crops por ID e gera fichas a 1× e em ampliação inteira. A correção intersecta o defeito com a máscara original e confere o hash da área protegida antes de recompor. A segunda tentativa do ativo crítico é bloqueada sob a política padrão. A integração usa [vínculos](../.agents/skills/mc-art-orchestrator/references/return-bindings.schema.json), o validador do MQDK, preimages, plano por hash, backup e rollback. A aprovação final compara JAR, arquivos integrados, decisão e evidência.
- **Testes.** `uv run --no-project --with-requirements requirements-test.txt python -m unittest discover -s tests -v` passou 67 testes. As novas regressões cobrem resolução, nome, bytes corrompidos, mais de um S, deslocamento, duplo padrão, alpha parcial permitido e proibido, checkerboard, bleed, manifesto, máscara, proteção de KEEP, UV, inconsistência de UI, animação, retorno focal, consentimento e recuperação, dry-run e rollback. `uv run --no-project python evals/run.py` passou nove casos e oito pontos de entrada. Logs em `e03/unittest.log` e `e03/routing.log`.
- **Cliente sintético.** `uv run --no-project --with-requirements requirements-test.txt python fixtures/art-pack/return_smoke.py .mqdk-work/art-director-edition/evidence/e03` executou dois retornos em uma cópia descartável do laboratório. A correção mudou um texel opaco para magenta como marcador técnico. `gradlew.bat --offline --console=plain build` passou. O [validador de recursos](../.agents/skills/mc-asset-craft/scripts/validate_assets.py), com o JAR vanilla cliente 1.21.1, relatou zero erros e zero alertas no JAR gerado. A fixture contém recursos estáticos. O lançamento offline usou `runClient -x downloadAssets` após recuperar as propriedades dos assets já baixados. Com Java 21, NeoForge 21.1.268 e MCTest 1.21.1.1, `mctest_scenario.mjs --scenario e03/scenario.json --game-dir e03/game --out e03/captures --port 25634 --quit` passou 26 etapas. As capturas de inventário, mão, drop e GUI 1×/2× mostram o item carregado em contexto. O marcador aparece no comparador e no item em mão.
- **Proveniência.** O PNG integrado coincide byte a byte com a entrada do JAR, SHA-256 `555ba9fd1d4ad6134c97df7ce0a4743b5bd5668ade557ead94b3aa17d6e59847`. A execução local guarda `verification.json`, `hashes.json`, `dry-run/plan.json`, `return/integration/`, `captures/report.json`, `client.log`, `gradle.log` e `resources-jar.log` em `.mqdk-work/art-director-edition/evidence/e03/`.
- **Provedor e limites.** A prévia Cloud sobre o pacote de ícones do marco 2 está em `e03/cloud-preview.json`. A resposta da API e a reserva de orçamento foram testadas com transporte simulado. Zero chamadas reais, anexos transmitidos ou créditos consumidos. As provas do medidor, da UI proposta e dos materiais do provedor em jogo aguardam o retorno original. O validador automático de faces do importador cobre UV Java explícito. Geometria de exportadores, contraste e comportamento visual no cliente exigem evidência complementar.

## Marco 4 — Modelos, UVs, rigs e animações

- **Execução de 14/12/2026.** [Ave do junco e sinalizador de cais](../fixtures/rigs/README.md), duas rodadas técnicas por exemplo. Fontes Blockbench 5.2.4 reabertas, chave da cabeça em 0,6 s alterada de 36° para 42°, geometria 1.12.0 e animação 1.8.0 exportadas pelos codecs. Confira [evidência e limites](../fixtures/rigs/EVIDENCE.md). Gate técnico da bancada passou. Pintura Nano Banana, revisão de materiais, integração em habitat e multiplayer permanecem pendentes.

- **Estado e revalidação.** Blockbench 5.2.4 tem round-trip Java e Bedrock. O fixture já registra medidor GeckoLib, gesto PAL e capturas em jogo. AzureLib tem evidência de cache. Falta reedição controlada de keyframe até a prova in-game e cobertura de transições relevantes.
- **Arquivos e dependências.** Use a batida do marco 1. Entregue UV ao marco 2 e pivôs ao marco 5. Use o fluxo do marco 3 para qualquer raster novo. Abra [autoria externa](../.agents/skills/mc-asset-craft/references/external-authoring.md), [blockbench.mjs](../.agents/skills/mc-asset-craft/scripts/blockbench.mjs), [rig-review.json](../fixtures/neoforge-1.21.1/rig-review.json) e [OrbitGauge e PlayerBrace](../fixtures/neoforge-1.21.1/src/externalTools/java/dev/mqdk/fixture/external/).
- **Saída.** Reabra a fonte editável, altere uma pose intermediária e mostre a alteração após reexportar e integrar. Prove hierarquia, pivôs, UV, curva, repouso, ação, cancelamento e retorno. Capture em primeira e terceira pessoa quando aplicável. Escolha rota nativa para rigs simples e a biblioteca verificada conforme o consumidor.
- **Risco e orçamento.** Confira eixos, escala, hierarquia, versões de exportação e ângulo de captura. Um rig, até dois clipes de entidade e um gesto, até dois passes. Reuse texturas aprovadas para o gate de geometria.

## Marco 5 — VFX

- **14/12/2026.** [Cinco fontes e comandos](../fixtures/vfx/README.md) e [evidência por técnica](../fixtures/vfx/EVIDENCE.md). Duas rodadas em cópias descartáveis. Pintura V001 pendente. O diagnóstico OpenGL, GPU e sincronização em servidor dedicado ficam abertos.

- **Ponto de partida antes da execução.** Partículas nativas no piloto e playback herdado de duas variantes Photon com LDLib2 e duas de Effekseer 1.70e com AAA Particles. Faltam interrupção, oclusão, limpeza sob reload e custo sob carga comparável.
- **Arquivos e dependências.** Use tempo do marco 1, âncora do 4 e os marcos 2 e 3 para novo raster. Consulte [perfil de runtime](../.agents/skills/mc-quality-assurance/references/neoforge-1.21.1/external-runtime.md), [effect-review.json](../fixtures/neoforge-1.21.1/effect-review.json), [author_effekseer.py](../fixtures/neoforge-1.21.1/author_effekseer.py) e [ExternalToolProbes.java](../fixtures/neoforge-1.21.1/src/externalTools/java/dev/mqdk/fixture/external/ExternalToolProbes.java).
- **Saída.** Compare referência nativa e efeito composto no backend escolhido, com dois valores observáveis por rota. Prove a fonte, reexportação, playback, rejeição, interrupção, limpeza, oclusão e leitura nas distâncias típica e próxima. Compare desligado e ligado sob a mesma carga. Registre frametime e GPU quando houver instrumentação. Justifique o backend e preserve os pins verificados.
- **Risco e orçamento.** Vigie emissão duplicada, resíduo, dependência de cliente no servidor, incompatibilidades de exportação e driver. Um gatilho, caminho nativo e um backend selecionado, até dois valores e dois refinamentos por rota.

## Marco 6 — Áudio e UX

### Execução de 14/12/2026

- **Implementação concluída no orçamento de dois passes.** [Comandos, resultados, limites e capturas locais](../evals/marco-6/README.md). [Áudio](../.agents/skills/mc-game-feel/references/audio.md), [UX](../.agents/skills/mc-game-design/references/ux.md) e [perfil](../.agents/skills/mc-quality-assurance/references/neoforge-1.21.1/rendering.md) estendem as skills existentes.
- **Prova.** MCTest integrado, 44 etapas com áudio e 49 sem áudio. Confirmação do bloco ativo, ciclo repetido, entrada por teclado em 1× e 2×, limite da hitbox, reentrada, contraste de estado 6,17:1 e queda de pico de 8858 para 2728 a distância. Relatório em `.mqdk-work/art-director-edition/evidence/e06/prensa-617/report.json`. Os comandos de verificação rápida do README passaram em 77 testes e 9 casos de seleção com 8 entradas.
- **Limites.** Painel histórico provisório. Escuta prolongada com jogadores, descoberta independente, narrador e sincronização por frame seguem sem aprovação. A prova do servidor integrado não cobre multiplayer. Para o marco 7 preserve as duas cenas e revalide mudanças no pacote final.

### Ficha inicial

- **Estado e revalidação.** Sons e interface do piloto com prova de teclado, escalas 1× e 2× e áudio desligado. Faltam comparação por escuta posicional, repetição e revisão de leitura sem cor ou com efeitos reduzidos.
- **Arquivos e dependências.** Use linha do tempo do marco 1, visual dos marcos 2–3 e batida dos marcos 4–5. Abra [press-feedback.json](../evals/pilot-1.21.1/press-feedback.json), [media.py](../.agents/skills/mc-asset-craft/scripts/media.py), [interação](../.agents/skills/mc-art-direction/references/biblioteca/interacao.md) e as [fontes do piloto](../evals/pilot-1.21.1/assets.py).
- **Saída.** Integre uma família sonora editável e uma interação com sucesso e rejeição. Prove alinhamento ao servidor, leitura sem áudio, foco e teclado, duas escalas e reentrada. Revise pistas sem depender de cor, som ou VFX pleno. Confira formato, legenda, localização, escuta posicional e repetição. Use LDLib2 se composição ou binding justificar.
- **Risco e orçamento.** Limite clipping, sobreposição, ação duplicada e foco perdido. Uma tela, uma interação, uma família sonora e dois passes. Reuse o cenário e as capturas quando o observável continuar válido.

## Marco 7 — Integração e QA

- **Estado e revalidação.** JUnit, GameTests, cliente MCTest direto, fonte por MCDev MCP, inspeção de JAR e fluxo local de instalação já exercitados. Revalide pontos alterados. Produção com EULA e sincronização de dois clientes aguardam ambiente adequado.
- **Arquivos e dependências.** Antecipe os smokes dos marcos 1–6 e feche após a integração. Use [instalação](install.md), [QA externo](../.agents/skills/mc-quality-assurance/references/neoforge-1.21.1/external-qa.md), [qa.py e scripts de QA](../.agents/skills/mc-quality-assurance/scripts/), [skills.py](../scripts/skills.py) e [tests](../tests/).
- **Saída.** Valide instalação, atualização, remoção, descoberta e coexistência com Jahrome em dois consumidores sintéticos, incluindo caminho Windows com espaços, acento e `&`. Prove build com Wrapper, testes proporcionais, pack e JAR sem dependências de teste. Onde houver instância limpa com EULA aceita, prove sincronização de dois clientes e reentrada. Nas demais situações, registre `skip` com motivo. Guarde comandos, manifesto, observáveis e consulta de assinatura resolvida.
- **Risco e orçamento.** Observe colisões e rollback, pins, inclusão de artefatos e custo de contexto. Dois consumidores, um smoke por mudança e uma execução completa por candidato. Use fontes locais para assinaturas, MCTest direto para cenários e MCP para consultas pontuais.

## Marco 8 — Benchmark e distribuição

### Ficha inicial e correspondência de braços

O relatório desta rodada usa A/B/C para Jahrome, Jahrome com baseline e Jahrome com a candidata. Correspondem a B/C/D da ficha original quanto às skills. A etapa de pintura ficou pendente.

- **Estado e revalidação.** Calibração e instalação pública local com sete skills herdadas. Revalide o caminho alterado. A referência histórica precede a oitava skill. A comparação inédita da edição, o custo manual/API e a compatibilidade da nova skill estão pendentes.
- **Arquivos e dependências.** Depois dos gates do marco 7, use [README de avaliações](../evals/README.md), [rubrica](../evals/rubric.md), [benchmark.py](../evals/benchmark.py), [grade_benchmark.py](../evals/grade_benchmark.py), [benchmark_summary.py](../evals/benchmark_summary.py), [cases.json](../evals/cases.json), [public_bundle.py](../scripts/public_bundle.py), [skills.py](../scripts/skills.py) e [test_distribution.py](../tests/test_distribution.py). Distribua o conjunto canônico exato previsto de oito e preserve a leitura de manifestos históricos de sete. Não misture a nova tarefa com o histórico congelado.
- **Saída.** Primeiro valide descoberta, roteamento, exports, hashes, replay, política raster e instalação em pasta isolada. Compare B com Jahrome, C com Jahrome e base MQDK e D com Jahrome e candidato. Congele variante, modelo, ferramentas, orçamento, seed e cena. Ofereça acesso equivalente ao artista aos três braços quando o teste depender dele. Registre modo manual e API em coortes distintas, tokens e intervenções de forma explícita. Preserve JAR entregue, rebuild e prova de jogo. Avalie às cegas com rubrica congelada. Inspecione o pacote público e prove instalação, atualização e remoção sem amostras privadas e sem tocar instalações globais.
- **Risco e orçamento.** Controle vazamento, viés de revisão, contenção da máquina e amostra pequena. Comece com uma tarefa inédita e um turno B/C/D de até 360 s por braço após o gate barato. Expanda apenas se a decisão justificar, até duas tarefas inéditas com duas repetições pareadas e até 720 s por turno. Uma falha de infraestrutura autoriza repetir a rodada pareada invalidada. Reporte ganhos no alcance da prova. Se houver mudança após ver resultados, use nova tarefa para medir seu efeito.

## Matriz de ferramentas

| Ferramenta | Uso e evidência herdada | Limite a verificar |
| --- | --- | --- |
| Jahrome | Base compatível de implementação e braço B. Treze skills instaladas conferidas na auditoria. | Descoberta, coexistência e versões no consumidor. |
| Blockbench 5.2.4 | Autoria, prévia e round-trip. | Reexportação com mudança e revisão em jogo. |
| Photon 2.2.9 e LDLib2 2.2.43 | Emissor serializado e reproduzido, UI e binding sondados. | Ciclo de vida, custo, lado físico e justificativa da dependência. |
| Effekseer 1.70e e AAA Particles 2.0.0 | Exportação e playback do contêiner aceito. | Materiais, oclusão e compatibilidade do formato. |
| GeckoLib 4.8.4, AzureLib 3.1.10 e PAL 1.1.6 | Rig e gesto em fixture para GeckoLib e PAL. AzureLib tem evidência de cache. | Selecionar por consumidor, provar o clipe editado e suas vistas. |
| MCTest 1.21.1.1 | Execução local direta de cenários e captura. | Cenário reproduzível e JAR de teste separado. |
| MCDev MCP 2.2.1 | Índice de fontes e consulta dirigida. | Assinatura conferida na versão resolvida e custo proporcional. |
| GameTests e JUnit | Efeitos da mecânica no mundo e lógica pura. | Cobertura dos invariantes e falhas de comportamento. |
| Spark | Perfil do servidor na rota externa de QA. | Fixar carga e cenário. Para frametime de cliente e GPU, usar medição apropriada. |
| Pillow | Inspeção e transformação determinística de PNG. | Preservação de alpha, grade, borda, escala e hashes. |
| FFmpeg | Inspeção e encode de mídia, incluindo Vorbis mono 48 kHz para sons posicionais no fluxo existente. | Escuta em runtime, clipping e repetição. |

Abra os pins e comandos do perfil antes de adicionar ferramentas. Prefira o backend nativo e os scripts disponíveis quando atendem à cena. [Ferramentas](tools.md) · [Evidência externa](external-verification.md)

## Evidências e pacotes de arte

Use as raízes abaixo em cada projeto consumidor e no próprio MQDK. `e00` identifica a preparação, `e01` a `e08` identificam os marcos. Escolha um ID novo por execução e preserve rodadas anteriores.

```text
<projeto>/.mqdk-work/art-director-edition/
  art/<lote-id>/
    brief/       manifesto, briefings, folha técnica e folha de direção
    inputs/      âncoras autorizadas, máscaras, fontes nativas, mapas de UV
    returns/     exportações originais por provedor, ID e revisão
    staging/     recortes, derivados e prévias para conferência
    review/      fichas por ID, hashes, decisões e pacote portátil sanitizado
  evidence/eNN/<execucao-id>/
    report.json  cenário, versões, comandos, observáveis e resultado
    logs/        saídas de execução com dados sensíveis removidos
    artifacts/   capturas, medições e JARs de teste
```

Antes de gravar, confira com `git check-ignore -v -- <caminho>` no projeto consumidor. O MQDK já ignora `/.mqdk-work/` e `/.mqdk/`. Se o consumidor não tiver exclusão, configure uma regra local em `.git/info/exclude` sob escopo autorizado ou use um diretório temporário fora do projeto. Guarde credenciais em armazenamento de segredos externo à árvore do projeto, conforme o ambiente. Material restrito permanece no armazenamento local aprovado, fora do pacote e de qualquer transmissão. Se necessário, use `inputs/restricted/` como área local segregada e excluída da lista de envio. Inclua no pacote portátil e na prévia do adaptador somente os arquivos e hashes autorizados para o destino. Confira anexos, logs, metadados e lista do bundle antes de compartilhar. Git e distribuição recebem somente código, contratos, fontes redistribuíveis aprovadas e resumos pequenos sanitizados. Retornos brutos, caches, perfis, capturas pesadas, credenciais e dados privados ficam na área local ou em armazenamento privado autorizado.

Use o [schema de evidência](../.agents/skills/mc-quality-assurance/references/evidence.schema.json) com `pass`, `fail` ou `skip`, caminho relativo, comando, versões e observável. Justifique cada `skip`. Armazene tokens, imagens, tentativas, custo e handoffs em um resumo referenciado pelo relatório quando aplicável. Vincule cada aprovação visual à cena e ao hash do asset realmente integrado. Para a distribuição, confira a lista do exportador e inspecione a instalação em pasta descartável.

## Retomada em outra sessão

1. Receba o número do marco, seu objetivo, autorização e orçamento. Leia a [missão e os contratos](CREATIVE_QUALITY_UPGRADE.md), o baseline, as convenções de evidência e a ficha do marco. Use a matriz somente quando precisar escolher ou validar ferramenta.
2. Confirme a variante Git ou local e as dependências da ficha. Abra o primeiro arquivo ligado ao gate pendente e somente as demais referências que resolvam a próxima decisão. Comece pela prova mais barata em uma cópia descartável.
3. Execute no limite da ficha. Registre o relatório e atualize apenas o progresso do marco, com comando, resultado, caminho da evidência e próximo gate. Preserve o histórico. Se houver bloqueio, indique o teste que pode continuar e a condição para retomar o restante.

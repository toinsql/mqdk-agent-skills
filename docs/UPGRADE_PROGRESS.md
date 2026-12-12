# Linha de base e progresso da atualização criativa

## Baseline

- **Commit de baseline** `0908dca0be3b9f34da365e57d68bc7aa1d635df7`, na tag local `v0.2.0`. A árvore Git é `d1105d8ea7679e3ef04e7f9aa069122bebc8aaea`.
- **Baseline de trabalho** `.mqdk-work/creative-quality-upgrade/baseline/source/`, com os bytes de 227 arquivos selecionados da auditoria anterior e dos complementos já registrados. Antes da preparação, havia 37 caminhos rastreados modificados, 125 arquivos não rastreados e nenhum arquivo no índice. O snapshot inclui as capacidades locais relevantes a partir das quais as próximas etapas trabalharão. O SHA-256 de `.mqdk-work/creative-quality-upgrade/baseline/manifest.json` é `a2b2e39f2e1149f2e18c6a30c949c4772bf7e291cdbe81c85b80264a1d8e8d16`.
- **Referência histórica** `.mqdk-work/creative-upgrade/baseline/` contém os 214 arquivos congelados no primeiro ensaio. Seu manifesto está em `.mqdk-work/creative-upgrade/baseline.json`. Use essa referência ao interpretar os resultados daquele ensaio. Use o baseline de trabalho acima para mudanças futuras. Os dois partem do mesmo commit Git.

Para reproduzir a base Git, confira `git show --no-patch 0908dca0be3b9f34da365e57d68bc7aa1d635df7` e extraia `git archive` desse SHA em uma pasta nova. Para reproduzir o baseline de trabalho, confira o manifesto e copie `baseline/source/` para outro diretório vazio. Copie somente os caminhos do manifesto e mantenha o original congelado. Os bytes locais dependem da cópia do snapshot. Um checkout limpo do SHA reproduz a base Git. Em outro host, transfira a cópia aprovada e o manifesto por armazenamento privado, ou registre a prova como indisponível.

Na raiz do repositório, este comando verifica o SHA-256 de todos os arquivos e a ausência de caminhos extras no snapshot de trabalho:

```powershell
@'
import hashlib, json
from pathlib import Path
base = Path(".mqdk-work/creative-quality-upgrade/baseline")
raw = (base / "manifest.json").read_bytes()
if hashlib.sha256(raw).hexdigest() != "a2b2e39f2e1149f2e18c6a30c949c4772bf7e291cdbe81c85b80264a1d8e8d16":
    raise SystemExit("O manifesto difere do baseline registrado")
manifest = json.loads(raw)
source = base / "source"
expected = manifest["files"]
found = {p.relative_to(source).as_posix() for p in source.rglob("*") if p.is_file()}
bad = [name for name in sorted(found & set(expected))
       if hashlib.sha256((source / name).read_bytes()).hexdigest() != expected[name]]
missing = sorted(set(expected) - found)
extra = sorted(found - set(expected))
if bad or missing or extra:
    raise SystemExit({"alterados": bad, "ausentes": missing, "extras": extra})
print(manifest["commit"], len(found), "arquivos conferidos")
'@ | uv run --no-project python -B -
```

## Estado inicial

As sete skills se dividem entre orquestração, design, game feel, direção artística, produção de assets, QA e evolução baseada em evidências. O baseline local inclui o instalador, scripts e validadores, templates, o perfil NeoForge 1.21.1, a biblioteca artística pesquisável, o fixture de runtime, o laboratório visual, o piloto Vale do Junco e o harness de benchmark. O perfil executado nos fixtures usa NeoForge `21.1.268`. As 13 skills Jahrome instaladas na auditoria correspondiam à revisão `22fce5ac4bb0fd5b4bbe653848350558f7e6349a` após normalizar fins de linha. As skills locais de animação e VFX são complementos opcionais.

O estado de cada etapa abaixo distingue capacidade herdada de trabalho futuro. **Esta preparação entrega os documentos, o snapshot e a estrutura de evidências. As sete etapas permanecem com seus critérios de fechamento a comprovar.** As provas herdadas resumidas aqui foram executadas antes desta preparação e devem ser repetidas onde houver mudança de insumo ou comportamento. [Fontes da auditoria](index.md) · [Evidências externas](external-verification.md) · [Fixtures criativos](creative-upgrade.md)

## Etapa 1 — Game design e game feel

- **Estado e capacidade.** Parcial no baseline local. Vale do Junco já permite comparar destinos da polpa, e a prensa exercita rejeição, acionamento por teclado, repetição e reabertura. Faltam uma comparação controlada das propostas e evidência de descoberta sem instrução.
- **Dependências e arquivos.** Comece pelo [template de cenário](../.agents/skills/mc-game-design/templates/cenario.md), a [skill de game feel](../.agents/skills/mc-game-feel/SKILL.md) e `evals/pilot-1.21.1/`. Entregue a decisão de design e a linha do tempo para as etapas 2, 3 e 5.
- **Conclusão.** Compare até duas alternativas da mesma mecânica sob recursos iniciais equivalentes e com uma referência vanilla. Observe o primeiro ciclo, a repetição e a rejeição. Registre custo, resultado e marcos de input, aceitação no servidor e feedback. Use JUnit para regra pura, GameTest para consequência e captura no cliente para leitura temporal.
- **Risco e limite.** Opção dominante, pistas dadas pelo cenário e efeitos antes da confirmação. Uma mecânica e até dois passes. Uma revisão editorial descreve legibilidade observada. Uma alegação sobre diversão ou descoberta espontânea exige jogadores.

## Etapa 2 — VFX

- **Estado e capacidade.** Parcial. O fixture já serializa e toca duas variantes Photon com LDLib2 e duas Effekseer 1.70e com AAA Particles. O piloto usa partículas nativas. Faltam interrupção, oclusão e desempenho sob carga comparável.
- **Dependências e arquivos.** Use a batida da etapa 1, uma âncora provisória até a etapa 3 e a revisão artística da etapa 4 quando houver textura. Consulte [runtime externo](../.agents/skills/mc-quality-assurance/references/neoforge-1.21.1/external-runtime.md), `fixtures/neoforge-1.21.1/effect-review.json`, `author_effekseer.py` no fixture e a sonda `ExternalToolProbes.java`.
- **Conclusão.** Compare uma referência nativa e um efeito composto por backend selecionado, com dois valores observáveis por rota. Preserve fonte editável e prove reexportação, playback, rejeição, limpeza, vista próxima e típica. Compare efeito desligado e ligado sob a mesma carga. Registre frametime e GPU quando houver instrumentação.
- **Risco e limite.** Dupla emissão, resíduo após reload, dependência física de cliente no servidor, driver e formatos incompatíveis. Preserve os pins verificados. Limite de um gatilho e até dois refinamentos por rota.

## Etapa 3 — Modelagem e animação

- **Estado e capacidade.** Parcial. O Blockbench já faz round-trip Java e Bedrock. O fixture tem o medidor GeckoLib, o gesto PAL e capturas em jogo. AzureLib tem prova de carregamento. Faltam reedição controlada de keyframe seguida de captura e prova em vistas e transições representativas.
- **Dependências e arquivos.** Use a linha do tempo da etapa 1. Entregue pivôs estáveis à etapa 2 e UV à etapa 4. Abra [autoria externa](../.agents/skills/mc-asset-craft/references/external-authoring.md), `blockbench.mjs`, `fixtures/neoforge-1.21.1/rig-review.json` e o source set `externalTools` do fixture.
- **Conclusão.** Reabra a fonte editável, altere uma pose intermediária, reexporte e registre a mudança em jogo. Confira hierarquia, pivôs, UV, interpolações, repouso, ação, cancelamento e retorno. Prove primeira e terceira pessoa onde se aplicam. Mantenha rota nativa para rigs simples e use GeckoLib, PAL ou AzureLib conforme o consumidor.
- **Risco e limite.** Mudança de eixo, câmera mascarando defeito, perda de hierarquia, exportador de outra versão e clipe carregado sem reprodução. Um rig, até dois clipes de entidade e um gesto de jogador.

## Etapa 4 — Arte

- **Estado e capacidade.** Parcial. Biblioteca pesquisável, produção em grade nativa, comparação e revisão por hash já existem. Há prova herdada para o medidor e a interface da prensa. Falta uma rodada representativa que cubra silhueta, repetição e UV na direção pedida.
- **Dependências e arquivos.** Use as skills de [direção artística](../.agents/skills/mc-art-direction/SKILL.md) e [asset craft](../.agents/skills/mc-asset-craft/SKILL.md), a ficha e seus validadores, e `fixtures/visual-lab-1.21.1/`. Comece antes de desenhar os assets das etapas 2 e 3. Feche com UV e enquadramento estabilizados.
- **Conclusão.** Revise uma família de item ou ícone, uma de material repetível e uma aplicada a modelo. Registre duas âncoras 1.21.1 e a decisão da biblioteca por família. Valide o PNG a 1×, os usos aplicáveis no cliente e a correspondência do hash com o empacotado. Prove que PNG alterado ou família sem cobertura falha na conferência.
- **Risco e limite.** Bleed de UV, textura ilegível no jogo, repetição visível e captura de versão antiga. Até duas propostas para a família reprovada e dois passes com a mesma cena. Estilo explícito prevalece no critério de encaixe.

## Etapa 5 — Áudio e UX

- **Estado e capacidade.** Parcial. O piloto tem sons originais de início e conclusão, Vorbis inspecionado e interface com estados. A prova herdada inclui teclado, escalas de GUI 1× e 2× e som desativado. Falta comparação por escuta posicional e repetição e uma revisão de pistas sem cor ou com efeitos reduzidos.
- **Dependências e arquivos.** Use a sequência da etapa 1, sincronize com as etapas 2 e 3 e revise a interface com a etapa 4. Abra `evals/pilot-1.21.1/press-feedback.json`, `assets.py` no piloto, `media.py` em asset craft e [a referência de interação](../.agents/skills/mc-art-direction/references/biblioteca/interacao.md).
- **Conclusão.** Uma interação com sucesso e rejeição e uma família sonora editável. Prove alinhamento com o servidor, feedback sem áudio, foco e teclado, estados em duas escalas e recuperação após reentrada. Confira formato, legenda, escuta posicional e repetição. Use LDLib2 quando composição ou binding justificarem a dependência.
- **Risco e limite.** Clipping, sobreposição sonora, pista exclusiva de cor ou som, foco perdido e ação duplicada. Uma tela, uma interação e até dois passes.

## Etapa 6 — Integrações e QA

- **Estado e capacidade.** Parcial. Há JUnit, GameTests, MCTest direto e MCDev MCP no perfil, além de inspeção de JAR e exportador com `VERSION` no baseline local. A instalação pública local foi exercitada. A prova de produção encontrou a EULA, e a prova com dois clientes segue pendente.
- **Dependências e arquivos.** Antecipe instalação, descoberta e smoke dos fixtures. Feche depois das etapas 1–5. Abra [instalação](install.md), [QA externo](../.agents/skills/mc-quality-assurance/references/neoforge-1.21.1/external-qa.md), `scripts/skills.py`, `scripts/public_bundle.py` e os scripts de QA do perfil.
- **Conclusão.** Em consumidores sintéticos novos, prove instalação, atualização, remoção, descoberta e coexistência com Jahrome, incluindo caminho Windows com espaços, acento e `&`. Valide build, testes proporcionais ao risco, recursos e JAR. Em instância limpa disponível com EULA aceita, prove sincronização com dois clientes e reentrada. Registre `skip` para a prova de produção indisponível. Preserve os comandos e o manifesto do instalador.
- **Risco e limite.** Colisões de skills, rollback, pins alterados, dados ou ferramentas de teste empacotados e custo de contexto. Use no máximo dois consumidores sintéticos, consulta local para assinaturas, MCTest direto para cenários e MCP para consultas que justifiquem o custo.

## Etapa 7 — Benchmark

- **Estado e capacidade.** Calibração herdada concluída. O harness congela MDK, avaliadores e skills. B, C e D passaram 3/3 GameTests na tarefa de calibração. O candidato consumiu mais tokens naquela tarefa. A rota econômica foi refinada depois da rodada. Dois avaliadores inéditos compilaram. A comparação principal ainda está pendente.
- **Dependências e arquivos.** Requer gates baratos da etapa 6 e baseline imutável. Use [harness e comandos](../evals/README.md), [rubrica](../evals/rubric.md), `evals/benchmark.py` e `evals/grade_benchmark.py`. Os briefs inéditos e avaliadores lacrados ficam fora do workspace de implementação e da distribuição.
- **Conclusão.** Primeiro valide roteamento, descoberta, hashes e replay do avaliador. Faça uma calibração isolada B/C/D de até 360 s por braço. Depois use duas tarefas inéditas, duas repetições por tarefa e até 720 s por turno. B usa Jahrome, C acrescenta MQDK de base e D acrescenta MQDK candidato. Fixe modelo, ferramentas, orçamento, seeds e cenários. Revise visualmente às cegas e separe JAR entregue, rebuild, comportamento e revisão criativa. Conte tokens pelo evento do provedor e registre ausências.
- **Risco e limite.** Vazamento de tarefas, custo de contexto, concorrência na máquina e amostra pequena. Repita uma rodada pareada apenas se uma falha de infraestrutura invalidar a comparação. Promova ganhos apenas no alcance demonstrado, mantendo os gates funcionais. Mudanças feitas depois de ver a rodada principal exigem novas tarefas para medir efeito.

## Evidências e resultados

Use `.mqdk-work/creative-quality-upgrade/evidence/eNN/<execução>/`, com `e00` para a preparação e `e01` a `e07` para as etapas. Use um diretório novo por execução. Escreva `report.json` no formato do [schema de evidência](../.agents/skills/mc-quality-assurance/references/evidence.schema.json), com comando, versões, configuração relevante, observável, estado e caminhos relativos à execução. Guarde saídas em `logs/` e mídia, JARs, locais de trabalho e perfis em `artifacts/` ou em um diretório temporário. Use o relatório para decidir qual saída bruta abrir.

A distribuição usa a árvore canônica e pode incluir somente instruções, código, fixtures redistribuíveis e resumos pequenos e sanitizados. A regra atual de ignore cobre `.mqdk-work/` e `.mqdk/`. O exportador exclui esses caminhos. Mantenha snapshots, credenciais, dados privados, caches, capturas e demais materiais pesados fora dos diretórios exportados. Antes de preparar uma release, inspecione a lista de arquivos do pacote e valide instalação em pasta descartável.

## Retomada em outro chat

Passe o número da etapa e o limite da tarefa. O chat lê [a missão](CREATIVE_QUALITY_UPGRADE.md), as seções comuns e a ficha da etapa. Identifica o SHA e a variante local, confirma o primeiro gate pendente e consulta somente os links necessários a ele. Usa uma cópia descartável, guarda a evidência no diretório da etapa e atualiza a ficha ao terminar. Use `pass`, `fail` ou `skip` para a prova e informe o motivo de cada pendência. Preserve o baseline e as evidências de rodadas anteriores.

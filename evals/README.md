# Avalie o MQDK em projetos reais

Use [cases.json](cases.json) para tarefas fixas com resultados verificáveis. Varie pelo menos o contexto simples, instalação existente e risco de regressão. Na mesma revisão do projeto, execute a mesma entrada com e sem MQDK, em chats novos, com as mesmas versões, orçamento, ferramentas e seed. Guarde os logs ou JARs e, quando disponíveis, tokens totais, tempo e número de novas tentativas. Avalie cada critério pela evidência. Use mais de uma tentativa para conclusões sobre a qualidade média.

Rode `python evals/run.py` para cobertura de casos, `python evals/run.py discover` para a descoberta pelo app-server do Codex e `python evals/run.py compare baseline.json candidate.json` para comparação. A descoberta usa apenas metadados locais e depende da versão instalada do app-server. Não envia prompts ao modelo.

O arquivo de cada variante contém `model`, `environment`, `revision`, `budget` idênticos e `runs` com entradas como o exemplo abaixo. Use os critérios exatamente como na rubrica e caminhos para provas observáveis. O comparador aponta regressões funcionais, escolhas de skills e diferenças de consumo sem agregar métricas heterogêneas em uma nota.

```json
{"id":"roteamento-negativo","trial":1,"skills":[],"criteria":{"encaminhamento para a expertise existente":true},"evidence":["codex-roteamento.log"],"tokens":560,"seconds":8.4,"retries":0}
```

A rubrica e o comparador seguem o método de casos repetíveis e checagens observáveis descrito em [Testing Agent Skills Systematically with Evals](https://developers.openai.com/blog/eval-skills).

## Benchmark de implementação no Windows

O [MDK mínimo](mdk-1.21.1) fica vazio para os agentes. O [piloto de calibração](pilot-1.21.1) e os [avaliadores independentes](gates-1.21.1) ficam fora dos diretórios de implementação. Use as tarefas de desenvolvimento para melhorar as skills. Aplique as tarefas inéditas a snapshots anteriores à revisão. [Tarefas](benchmark-cases.json) · [Rubricas](rubric.md) · [Resultados](../docs/benchmark-1.21.1.md)

Com Java 21, Codex CLI autenticado e cache Gradle já preparado, rode na raiz do MQDK. Use um checkout limpo do Jahrome em `22fce5ac4bb0fd5b4bbe653848350558f7e6349a`. O tempo é limite de parede por sessão. O plano da conta limita quantas tentativas conseguem terminar. [Minecraft Agent Skills do Jahrome](https://github.com/Jahrome907/minecraft-agent-skills)

```powershell
$codexExe = (Get-Command codex.exe).Source
$trialRoot = Join-Path ([System.IO.Path]::GetTempPath()) 'mqdk-ensaio-novo'
$gradleCache = Join-Path ([Environment]::GetFolderPath('UserProfile')) '.gradle'
uv run --no-project python evals/benchmark.py run --out $trialRoot --jahrome .mqdk-work/jahrome --codex $codexExe --gradle-cache $gradleCache --model gpt-6.2-sol --effort medium --seconds 360 --trials 1
uv run --no-project python evals/grade_benchmark.py $trialRoot --out .mqdk-work/benchmark-grade-novo
uv run --no-project python evals/benchmark_summary.py --pair $trialRoot .mqdk-work/benchmark-grade-novo --out .mqdk-work/benchmark-resumo-novo.json
```

O harness congela os inputs e confirma a lista de skills por workspace via app-server. Cada braço recebe os mesmos recursos, ferramentas, prompt, esforço e MDK. A tem só as skills de sistema do Codex. B acrescenta Jahrome. C acrescenta MQDK. O Gradle disponível para os agentes está pré-aquecido e a rodada usa novos diretórios de compilação. O arquivo `agent.json` mede tempo e eventos observados do Codex CLI. Um turno incompleto pode entregar um JAR válido. A avaliação dos artefatos usa um clone do MDK com as mesmas provas para todos os braços e registra o resultado separadamente. [Codex CLI JSONL](https://learn.chatgpt.com/docs/non-interactive-mode)

### Comparar MQDK atual e candidato

Passe `--baseline CAMINHO` para a árvore congelada que contém `.agents/skills`. O checkout que executa o harness fornece o candidato. Os braços passam a ser B para Jahrome, C para Jahrome com MQDK de base e D para Jahrome com MQDK candidato. `--prepare-only` congela e imprime os insumos em `experiment.json` sem executar o modelo. Use uma pasta nova fora do checkout em cada ensaio.

Use `--cases holdout.json` com o mesmo formato de [benchmark-cases.json](benchmark-cases.json). Aponte `gate.source` para um arquivo Java relativo à pasta dos briefs, informe o número esperado de GameTests em `gate.tests` e use `gate.datagen: true` nas tarefas que exigem provider. Os briefs e os testes inéditos ficam fora do repositório e dos projetos que os braços recebem. O avaliador confere os hashes e aplica os gates da rodada. Preserve a diferença entre o JAR que o agente entregou e o que o avaliador reconstruiu.

Comece com o preparo e o replay de uma tarefa de desenvolvimento. Para a rodada principal, fixe duas tarefas inéditas, duas repetições e 720 s por turno. Revise blind plates e clipes somente após registrar o critério aplicável. Compare tokens do provedor por tarefa e dê visibilidade separada a falhas, revisões editoriais e critérios ainda sem evidência.

## Piloto Vale do Junco

O loop parte das sementes em uma ruína, passa por cultivo e prensa e usa a polpa em três destinos. A fogueira produz alimento. A bancada combina polpa, cobre e ferro em bronze. O cortador transforma tijolos em formas decorativas. O bronze vira ferramentas reparáveis ou o Passolargo que gasta durabilidade para avançar no chão. A lebre é atraída pela espiga.

Prepare o piloto em um diretório novo. O Pillow, nbtlib e FFmpeg são ferramentas de autoria. O Wrapper e os JARs de desenvolvimento são fixados pelos projetos e pelos manifests. A geração e o build usam chamadas separadas.

```powershell
$pilotDir = '.mqdk-work/pilot-novo'
uv run --no-project python evals/benchmark.py prepare $pilotDir
Copy-Item -Path evals/pilot-1.21.1/src -Destination $pilotDir -Recurse -Force
uv run --no-project --with pillow --with nbtlib python evals/pilot-1.21.1/assets.py "$pilotDir/src/main/resources"
uv run --no-project python -c "import sys; from pathlib import Path; sys.path.insert(0, 'evals'); from grade_benchmark import GATES, stage_gate; stage_gate(Path('.mqdk-work/pilot-novo'), GATES / 'pilot/PilotGate.java')"
$packageScript = (Resolve-Path 'evals/gates-1.21.1/package.gradle').Path
Push-Location $pilotDir
.\gradlew.bat --offline runData
.\gradlew.bat --offline -I $packageScript build benchmarkGameTestJar runGameTestServer
Pop-Location
$mctestJar = '.mqdk-work/verified-mctest-mods/mctest-neoforge-1.21.1-1.21.1.1.jar'
$sparkJar = '.mqdk-work/verified-mctest-mods/spark-1.10.109-neoforge.jar'
uv run --no-project python evals/play.py $pilotDir evals/pilot-1.21.1/workshop.json --mctest $mctestJar --spark $sparkJar --out .mqdk-work/pilot-oficina
uv run --no-project python evals/play.py $pilotDir evals/pilot-1.21.1/survival.json --mctest $mctestJar --out .mqdk-work/pilot-survival
uv run --no-project python evals/play.py $pilotDir evals/pilot-1.21.1/exploration.json --mctest $mctestJar --out .mqdk-work/pilot-ruina
```

Cada cena abre um cliente e save novos em loopback, coleta capturas e fecha o jogo. Consulte [ferramentas externas](../docs/tools.md) para obter os JARs de teste. O JAR principal deve conter os recursos gerados e nenhum cache de datagen, MCTest, spark ou gate. O JAR com sufixo `-qa` é auxiliar. Para custo do bridge, execute a cena de survival com `--mcp CAMINHO/dist/index.js` do MCTest MCP 0.3.0 compilado na branch 1.21.1. O script grava as medidas no checkpoint `fire-shot` sem deixar o bridge controlar outras instâncias.

Use `progression.json` para montar a liga nos slots de survival e capturar a família de ferramentas. Use `wild-ruin.json` com seeds 617 e 803 para a prova de distribuição. Nas três cópias avaliadas da marca, rode `gates-1.21.1/holdout/waymark-scene.json` com o mesmo viewport e monte a revisão com `blind_plate.py`, passando as três pastas de execução, `--seed 71` e `--out` com um novo diretório. Abra primeiro `plate.png` e consulte `review-key.json` só depois de registrar a leitura.

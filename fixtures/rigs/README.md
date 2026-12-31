# Ave do junco e sinalizador de cais

Dois estudos originais para o [laboratório visual](../visual-lab-1.21.1/README.md). Abra reedling.bbmodel e semaphore.bbmodel no Blockbench 5.2.4. As cores planas com marca branca no primeiro texel de cada ilha são **placeholders de diagnóstico**. Os projetos não incorporam pintura. Para inspecionar a grade importe o PNG gerado em textures/rig como textura 64×64. O material está atribuído por peça nos JSONs de especificação e no mapa do lote.

## Direção e revisão

A ave investiga a água com os pés fixos. O dorso compacto sustenta a cabeça móvel, o bico estreito marca a direção e a cauda compensa. O sinalizador ergue uma placa por um braço com contrapeso visual no pino. O braço gira no poste e a placa herda a rotação, com compensação atrasada. Este é um ciclo de demonstração. Não há deslocamento, mãos de jogador, item ou UI própria. O futuro ícone 16×16 mantém a cunha âmbar e a paleta. Cada projeto tem escopo próprio para T001 e F01.

| Tick a 20 Hz | Ave | Sinalizador |
| --- | --- | --- |
| 0, 4 | repouso, cabeça a −10° | repouso, braço a −6° |
| 10, 12 | cabeça 32° e 42°, bico acrescenta 9° | braço 48° e 58°, placa compensa −55° no pico |
| 13 a 24 | cauda chega a −22°, cabeça recupera até −4° | placa passa do alvo a −65°, braço sustenta 54° e volta |
| 29 a 40 | cauda assenta no 32 | braço passa −3° no 30, placa assenta no 38 |

Chaves lineares espaçadas para acelerar e desacelerar, repouso antes da repetição e saída suave por smoothstep em oito ticks. O ciclo fecha em valor. A partida tem mudança de velocidade. A pose editada no tick 12 passou de 36° para 42° após reabrir a fonte. O controlador usa o estado replicado do bloco em 0 79 0. Ouro toca o ciclo local, carvão reduz o peso da pose atual. Ferro, lápis, cobre e esmeralda congelam 0, 4, 12 e 24. A cena automatizada congela o pico antes do cancelamento para comparar execuções.

A raposa 1.21.1 orientou a separação de focinho e corpo em massas, a lateral do pistão a faixa de material da peça móvel. Referências da [biblioteca](../../.agents/skills/mc-art-direction/references/biblioteca/README.md) estudadas por ficha e intenção, sem medir os clipes originais ou importar ativos.

| Estudos | Aplicação e prova |
| --- | --- |
| [Fresh Animations](https://modrinth.com/resourcepack/fresh-animations), [Naturalist](https://modrinth.com/mod/naturalist), [Alex's Mobs](https://modrinth.com/mod/alexs-mobs) | Expressão de perfil, comportamento em repouso e duas silhuetas legíveis. Compare o ângulo do bico em 0 e 12. |
| [Environmental](https://modrinth.com/mod/environmental), [Snuffles](https://modrinth.com/mod/snuffles), [Ribbits](https://modrinth.com/mod/ribbits) | Faixa baixa de margem, separação figura/fundo e gesto visível em grupo. A água e a leitura entre vizinhos ficam para a cena de habitat. |
| [Creeper Overhaul](https://modrinth.com/mod/creeper-overhaul), [Enderman Overhaul](https://modrinth.com/mod/enderman-overhaul) | Conservar a proporção de cabeça e o acento do bico quando a pose muda. Conferir também em cinza ao receber pintura. |
| [Mowzie’s Mobs](https://modrinth.com/mod/mowzies-mobs), [Better Combat](https://modrinth.com/mod/better-combat) | Vetor antecipado e janela legível. Compare 4, 12 e 24 e interrompa no pico. |
| [Create](https://modrinth.com/mod/create), [Eating Animation](https://modrinth.com/mod/eating-animation) | Transmissão legível entre peças e identidade durante mudança de estado. Observe braço e placa separadamente até a volta. |

## Reprodução na raiz do MQDK

Use uma pasta nova ignorada pelo Git. Para recriar as fontes em cópia, rode o trecho abaixo. O adaptador recusa sobrescrita. Os UUIDs do editor variam. Compare a geometria e os clipes exportados por conteúdo.

~~~powershell
$d = '.mqdk-work/replay04'
$r = "$d/rigs"
New-Item -ItemType Directory $r
Copy-Item fixtures/rigs/*.py, fixtures/rigs/pose.json, fixtures/rigs/RigBench.java $r
$py = @('run','--no-project','--with-requirements','requirements-test.txt','python')
uv @py $r/spec.py
$bb = '.agents/skills/mc-asset-craft/scripts/blockbench.mjs'
$app = @('--app','.mqdk-work/blockbench','--chromium','.mqdk-work/chrome-headless/chrome-headless-shell-win64/chrome-headless-shell.exe')
node $bb @app --input $r/reedling.json --format bbmodel --output $d/base.bbmodel
node $bb @app --input $d/base.bbmodel --pose $r/pose.json --format bbmodel --output $r/reedling.bbmodel
node $bb @app --input $r/semaphore.json --format bbmodel --output $r/semaphore.bbmodel
foreach ($n in 'reedling','semaphore') {
  node $bb @app --input $r/$n.bbmodel --format bedrock --output $r/$n.geo.json
  node $bb @app --input $r/$n.bbmodel --format animation --output $r/$n.animation.json
}
uv @py $r/sweep.py
~~~

Para o pacote e a execução use as fontes revisadas do repositório. O script de handoff resolve as skills relativamente ao repositório. Cada lote gera mapa orientado, quatro ortográficas, máscaras individuais em islands, lock.json, plano, pasta manual e ZIP do art_pack. A máscara combinada acompanha o ZIP. O atlas é exclusivo por face, com simetria bilateral nas patas e sem reuso de texels. O contrato do fixture limita cada osso a um cubo, eixos X ou Z, box UV 64×64 e clipe de 40 ticks. Não é um importador geral.

~~~powershell
$r = 'fixtures/rigs'
uv @py $r/handoff.py $d/nano
uv @py $r/handoff.py $d/nano --verify
Copy-Item fixtures/visual-lab-1.21.1 $d/lab -Recurse
uv @py $r/bake.py $d/lab
uv @py $d/lab/make_samples.py prepare $d/game
$game = (Resolve-Path $d/game).Path
$mc = (Resolve-Path '.mqdk-work/verified-mctest-mods/mctest-neoforge-1.21.1-1.21.1.1.jar').Path
Push-Location $d/lab
.\gradlew.bat --offline build runClient "-PartLabGameDir=$game" "-PartLabMctestJar=$mc" -PartLabPort=25604
Pop-Location
~~~

Em outro terminal na raiz, depois de iniciar o cliente, use o cenário em mundo descartável.

~~~powershell
node .agents/skills/mc-quality-assurance/scripts/mctest_scenario.mjs --scenario fixtures/rigs/scene.json --game-dir .mqdk-work/replay04/game --out .mqdk-work/replay04/final --port 25604 --wait 480 --quit
~~~

Antes de integrar um retorno rode novamente --verify, confira a integridade do ZIP com art_pack archive e siga [retornos](../../.agents/skills/mc-art-orchestrator/references/returns.md). Revise cada face contra o mapa orientado e o render real. A verificação de UV Java do importador não interpreta rigs. Se mudar uma dependência, descarte a aprovação, reexporte os dois JSONs do rig, reconstrua o lote em diretório novo e repita os testes. Use um novo ID de revisão antes de enviar outra versão ao pintor.

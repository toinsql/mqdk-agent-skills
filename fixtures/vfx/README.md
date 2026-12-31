# Marco 5 · bancada de efeitos

[Composição](../../.agents/skills/mc-game-feel/references/vfx.md) · [Suporte por versão](../../.agents/skills/mc-quality-assurance/references/neoforge-1.21.1/vfx.md) · [Resultados](EVIDENCE.md)

A bancada estende apenas uma cópia do [fixture externo](../neoforge-1.21.1/README.md) com o replay e o exportador XML do [fluxo de autoria](../../docs/creative-upgrade.md). Mantém as sondas originais, inclusive o par orbit. Os nomes press_short e press_long na cópia são slots do replay para os novos anéis. O cenário usa um único marcador no bloco (0,80,4). A transição de estado dispara uma vez. Barreira simula rejeição. Pedra cancela. Nada vai para o mod consumidor.

| Ação de teste | Fonte editável | Como reconhecer e ajustar |
| --- | --- | --- |
| Lama · torrão | [Stage.java](Stage.java) | POOF no contato e cinco lascas radiais por tick durante quatro ticks. Reduza velocidade horizontal para solo úmido. |
| Gelo azul · geada | Stage.java | Duas hélices convergem em 22 ticks. Altere o raio e passo angular juntos. Preserve o espaço central até o encontro. |
| Para-raios · fio solar | Stage.java | Quatro pontos por tick percorrem um arco em 14 ticks, com centelha no destino. É um rastro descontínuo. |
| Ametista · prisma | [Prism.java](Prism.java) | Edite os registros Layer e a curva normalizada. A semente abre espaço para uma faceta clara e sobra um punhado de pontos frios. |
| Ouro e ferro · pulso de cobre | [stage.py](stage.py) | Edite wave ou salve cópia de short/long.efkproj. Hexágono rápido, eco de doze lados. O raio-base muda de 0,55 para 0,82 e a vida de 48 para 90 frames do editor. |

## Reprodução local

JDK 21, Node 22+, uv. Use [stage do runtime](../../.agents/skills/mc-quality-assurance/references/neoforge-1.21.1/external-runtime.md) com todos os perfis de compilação e MCTest 1.21.1.1. O exemplo assume os caminhos locais da prova. Use uma saída nova por rodada.

```powershell
$q = '.agents/skills/mc-quality-assurance/scripts'
$r = '.mqdk-work/e05/nova'
$mods = '.mqdk-work/verified-mctest-mods'
$editor = '.mqdk-work/effekseer-170e/Tool/Effekseer.exe'
uv run --no-project python fixtures/vfx/stage.py $r $editor
$ef = "$r/fixture/src/externalTools/resources/assets/mqdkexternal/effeks"
uv run --no-project python $q/client_lab.py $r/fixture --mods $mods --effect $ef/press_short.efkefc --scenario $r/scenario.json --out $r/review --timeout 280
uv run --no-project --with pillow python fixtures/vfx/review.py $r/review
```

Confira report.json em game/mqdk-external e scenario, client.log, stage.csv, os dois .playback, frames.json e sequence.png. Os recortes centrais são a 1×. Abra os PNGs inteiros para avaliar enquadramento. As durações RPC incluem espera e captura. Não as converta em idade exata. Os ticks no CSV pertencem ao nível cliente. A janela preta mede repouso e a branca mede oito pontos por tick durante até 120 ticks. O controle fica sob a mesma pedra. Não extrapole o custo para outros backends.

## Folha opcional V001

O [plano](plan.json) reserva uma única técnica que pede pintura nova. As demais usam referências vanilla ou geometria. As âncoras locais têm upload desativado. Parta do JAR da instalação 1.21.1.

```powershell
$art = '.agents/skills/mc-art-orchestrator/scripts/art_pack.py'
$jar = "$HOME/.gradle/caches/neoformruntime/artifacts/minecraft_1.21.1_client.jar"
uv run --no-project --with-requirements requirements-test.txt python $art inspect-refs fixtures/vfx/plan.json --root . --out $r/private --vanilla-jar $jar
uv run --no-project --with-requirements requirements-test.txt python $art build fixtures/vfx/plan.json --root . --out $r/send --vanilla-jar $jar
uv run --no-project --with pillow python fixtures/vfx/frames.py
```

Abra a folha privada antes da montagem. Confira TARGET, MASK e PREVIEW. Siga ENVIO-MANUAL.md e o [retorno por ID](../../.agents/skills/mc-art-orchestrator/references/returns.md) para split-001. Passe o crop RGBA nativo a `frames.py caminho.png`. Ele confere ordem declarada, margens, pivô e envelope de luminância ponderada pelo alpha. Julgue manualmente direção, material e continuidade. Se houver salto, use correct só em V001, identificando o quadro e protegendo os demais. A integração futura exige mapear a idade local a min(3, idade // 2), escolher UV por quadro, verificar alpha, validar PNG e recapturar o jogo. O runtime atual não lê a folha.

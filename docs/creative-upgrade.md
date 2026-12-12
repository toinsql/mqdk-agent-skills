# Autoria e revisão dos fixtures criativos

Trabalhe em cópias descartáveis com os pins do consumidor. Em outro chat, retome pelo [estado de trabalho](../.agents/skills/mc-quality-orchestrator/templates/estado.md). Registre comando, observável, evidência e próximo teste.

## Gameplay, som e interface

No piloto Vale do Junco, a mesma polpa pode render comida na fogueira ou entrar na fabricação de bronze com cobre e ferro. Compare a primeira recompensa, o custo repetido e em que situação cada destino é interessante. `survival.json` e `progression.json` verificam os respectivos destinos. Use [a ficha de design](../.agents/skills/mc-game-design/templates/cenario.md) para registrar a comparação e o método de observação da descoberta.

O cenário [press-feedback.json](../evals/pilot-1.21.1/press-feedback.json) usa a prensa pelo teclado, verifica a rejeição sem entrada e repete o primeiro ciclo após retirar a saída. O servidor confirma o processamento, emite chaff e uma nuvem curta e toca o som de soltura. O estalo inicial acompanha a transição para a prensa ativa. Os dois sons são fontes paramétricas originais em `assets.py`, exportadas por `media.py` para Vorbis mono a 48 kHz. Use `play.py` com `--mute` para conferir a leitura por texto, movimento e progresso. Compare as capturas nas duas escalas de GUI. [Preparo do piloto](../evals/README.md)

## Efeitos externos

O [cenário de efeitos](../fixtures/neoforge-1.21.1/effect-review.json) compara dois conjuntos de parâmetros Photon e dois Effekseer no mesmo enquadramento. O redstone e o lápis-lazúli disparam Photon. Ouro e ferro disparam Effekseer no AAA. Prepare os perfis Photon com LDLib2, Effekseer com AAA Particles e o JAR de teste MCTest. [Ferramentas e pins](tools.md)

Da raiz, com uma cópia descartável do fixture em `$fixture`, um diretório novo em `$fx`, o Effekseer 1.70e em `$editor` e os JARs do laboratório em `$mods`:

```powershell
$source = 'fixtures/neoforge-1.21.1'
$assetTool = '.agents/skills/mc-asset-craft/scripts'
$qa = '.agents/skills/mc-quality-assurance/scripts'
python "$source/author_effekseer.py" "$fx/short.efkproj" --radius 0.45 --frames 36
python "$source/author_effekseer.py" "$fx/long.efkproj" --radius 0.7 --frames 72
python "$assetTool/effekseer.py" "$fx/short.efkproj" --editor $editor --output "$fx/press_short.efkefc" --container
python "$assetTool/effekseer.py" "$fx/long.efkproj" --editor $editor --output "$fx/press_long.efkefc" --container
$effects = Join-Path $fixture 'src/externalTools/resources/assets/mqdkexternal/effeks'
New-Item -ItemType Directory -Path $effects
Copy-Item -LiteralPath "$fx/press_short.efkefc","$fx/press_long.efkefc" -Destination $effects
python "$qa/client_lab.py" $fixture --mods $mods --effect "$fx/press_short.efkefc" --scenario "$source/effect-review.json" --out "$fx/review"
```

O cenário exige quatro traços de playback. Abra os PNGs para avaliar camadas, duração e recuperação. Em um mod consumidor, repita em distância típica, interrupção e carga representativa. Compare frametime no mesmo equipamento e mantenha capturas fora do intervalo medido.

## Rig e clipes

Converta a geometria e o clipe `orbit` do [fixture externo](../fixtures/neoforge-1.21.1/src/externalTools/resources/assets/mqdkexternal) para BBModel com `blockbench.mjs --format bbmodel --animation CLIP`. Reabra a fonte e exporte com `--format bedrock` e `--format animation`. Confira hierarquia, pivô, UV e chave intermediária. Na cópia do fixture, coloque os exports em `geo/orbit.geo.json` e `animations/orbit.animation.json`. A textura original é gerada por `make_resources.py --orbit` com Pillow. Compare a separação dos planos e das juntas com cobre e cobre cortado. O PAL carrega `player_animations/brace.animation.json` e toca o identificador `mqdkexternal:brace`.

Rode `client_lab.py` com [rig-review.json](../fixtures/neoforge-1.21.1/rig-review.json) e os perfis GeckoLib, PAL e MCTest. Inspecione repouso, movimento, pose em primeira e terceira pessoa e retorno ao controle. Para assets finais, aplique a [ficha visual](../.agents/skills/mc-asset-craft/templates/revisao-vanilla.md) com duas âncoras, a contribuição da biblioteca e o PNG empacotado.

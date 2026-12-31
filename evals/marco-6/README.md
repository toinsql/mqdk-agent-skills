# Prensa • áudio e UX

Use o [piloto](../README.md) até a etapa de gerar recursos no diretório descartável. Preserve o perfil e o MCTest indicados ali. A família sonora fica em [assets.py](../pilot-1.21.1/assets.py), a emissão em [ReedPress](../pilot-1.21.1/src/main/java/dev/mqdk/benchmark/ReedPress.java) e a apresentação em [PilotClient](../pilot-1.21.1/src/main/java/dev/mqdk/benchmark/PilotClient.java). O painel histórico é provisório. Para pintura futura siga o [plano de componentes](../../fixtures/art-pack/plan.json) com o [wireframe](../../.agents/skills/mc-game-design/references/ux.md).

## Reprodução

Em um terminal descartável, defina as variáveis do piloto e escolha uma pasta nova. Para capturar o mixer, use uma distribuição OpenAL Soft com saída wave. A configuração vale só para os processos desse terminal. Ela redireciona a saída para arquivo. Para ouvir nos alto-falantes, use o cliente normal sem essa configuração.

```powershell
$out = "$PWD/.mqdk-work/press-audio"
New-Item -ItemType Directory $out -ErrorAction Stop
$s = "$pilotDir/src/main/resources/assets/mqdkbench/sounds"
uv run --no-project python .agents/skills/mc-game-feel/scripts/mix.py --voice "$s/press_clack.ogg" 0.8 --voice "$s/press_settle.ogg" 0.68
$env:ALSOFT_CONF = "$out/alsoft.ini"
$env:ALSOFT_DRIVERS = "wave"
foreach ($case in 'sound','mute') {
    $flags = @()
    if ($case -eq 'mute') { $flags = @('--mute') }
    @"
[general]
channels=stereo
sample-type=int16
frequency=48000
[wave]
file=$out/$case.wav
"@.Replace('\','/') | Set-Content $env:ALSOFT_CONF -Encoding utf8NoBOM
    uv run --no-project python evals/play.py $pilotDir evals/pilot-1.21.1/press-feedback.json --mctest $mctestJar --out "$out/$case" @flags
    if ($LASTEXITCODE) { throw "Falha em $case" }
}
```

Identifique as três batidas isoladas após stopsound no WAV. Use início de janela ligeiramente anterior a cada ataque. A carga do mundo muda esses tempos. O exemplo usa os segundos do primeiro passe local. Use Python 3.12+ para WAV extensível.

```powershell
ffmpeg -i "$out/sound.wav" -af silencedetect=noise=-45dB:d=0.4 -f null -
uv run --no-project --with-requirements requirements-test.txt python evals/marco-6/check.py "$out/mute/captures" "$out/sound.wav" 10.8 11.9 13
```

O teste lê picos PCM de meio segundo, exige predominância do canal correspondente e atenuação à direita. O contraste usa a linha de estado cinza do painel padrão e pressupõe as duas cores planas desta fixture. Para texturas ou fontes diferentes, reavalie o fundo e a caixa. Consulte a [prova de escuta](../../.agents/skills/mc-game-feel/references/audio.md) para julgamento perceptivo.

## Registro de 14/12/2026

Minecraft 1.21.1, NeoForge 21.1.268, Java 21, MCTest 1.21.1.1, seed 617. Na cópia local de play.py, partículas mínimas, espera de startup de 600 s e Gradle com cache de assets do marco 1 e `-x downloadAssets`. O primeiro preparo falhou por falta de minecraft_assets.properties. A repetição usou o índice 17 já resolvido no perfil. Evidências locais em `.mqdk-work/art-director-edition/evidence/e06/prensa-617/`.

| Observação | Resultado |
| --- | --- |
| Som ligado, 44 etapas | Dois ciclos com retirada e reentrada. Trava alterna pitch por aceite no mesmo bloco carregado. Liberação acompanha a produção. Vorbis mono 48 kHz, 180 e 250 ms. Limite de soma 0,603 nos ganhos indicados. |
| Saída estéreo, L/R | A 3 blocos, 8858/2 e 2/8858. A 12, 1/2728. Pico geral 9507 de 32768 com limitador OpenAL. Legenda visível. SubtitleOverlay agrupa texto igual e escolhe a ocorrência mais próxima, então a seta isolada não identifica o último disparo. |
| Mudo, 49 etapas | Pico 1 de 32768. Sem entrada, contador zero. Após Tab e Enter, bloco ativo com 74 ticks restantes em ambos os passes. Na segunda abertura o clique em x=347, fora do botão, manteve zero. Foco e Enter em 1× iniciaram novo ciclo. Uma polpa na saída após recarregar. |
| Leitura | 960×540 em 2× e 640×360 em 1×. Cinco linhas de estado com 6,17:1. Texto, ícones e posição distinguem os estados. Painel cinza, luz no relevo, slots rebaixados e seta central compatíveis com forno e bancada. Botão vanilla 9-slice 54×18, borda de 3, desativado de 1. O tooltip cobre parte da borda inferior sem cortar o rótulo. A segunda rodada removeu a previsão durante o processamento. |

Os dois passes têm cenários arquivados separadamente. O segundo acrescenta as provas de borda e foco em 1×. Faltam escuta humana prolongada, descoberta com jogadores, alinhamento audiovisual por frame, multiplayer, hover isolado, narrador, texto longo e inspeção em pt_br no cliente. As chaves pt_br e en_us foram conferidas nos recursos. Não há tiling customizado, arte nova ou dependência de LowDragLib.

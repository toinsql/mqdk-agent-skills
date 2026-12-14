# Laboratório visual NeoForge 1.21.1

Projeto independente com Gradle Wrapper, Java 21, NeoForge 21.1.268 e ativos originais do MQDK. Compile com `./gradlew build`. A execução manual usa `./gradlew runClient`. Crie um mundo criativo descartável com cheats, plano e sem estruturas. A função abaixo altera o piso perto da origem, desloca o jogador e fixa condições de luz, clima e spawn.

```mcfunction
/function mqdkart:stage
/function mqdkart:effects
```

A cena põe liga, ferro e cobre no hotbar, um item como drop, uma raposa e colunas com o painel e a lente pulsante ao lado de metal e lâmpadas vanilla. Abra o inventário e pressione **F6** no mundo para comparar os três ícones. No comparador, **1** e **2** mudam a escala real da GUI. **F2** grava a captura do jogo. A função de efeitos emite partículas e toca o som original. Consulte as [provas de render das bibliotecas](../../.agents/skills/mc-quality-assurance/references/neoforge-1.21.1/external-runtime.md) para GeckoLib, AzureLib e PAL. O laboratório básico usa modelos de bloco e entidades vanilla para evitar dependências obrigatórias.

## Ensaio automático com MCTest

Use uma cópia do projeto para compilar e uma pasta de jogo nova. No repositório MQDK, a partir da raiz, prepare o baseline e abra o cliente em um terminal. O JAR MCTest 1.21.1.1 para NeoForge pode ser preparado com o [fluxo fixado do MQDK](../../docs/tools.md).

```powershell
uv run --no-project --with pillow python fixtures/visual-lab-1.21.1/make_samples.py prepare .mqdk-work/art-session
$game = (Resolve-Path .mqdk-work/art-session).Path
$mctest = (Resolve-Path '.mqdk-work/verified-mctest-mods/mctest-neoforge-1.21.1-1.21.1.1.jar').Path
Copy-Item -LiteralPath fixtures/visual-lab-1.21.1 -Destination .mqdk-work/art-project -Recurse
Set-Location .mqdk-work/art-project
.\gradlew.bat runClient "-PartLabGameDir=$game" "-PartLabMctestJar=$mctest" -PartLabPort=25599
```

Em outro terminal na raiz do MQDK, rode o controlador. Node 22+ e a rede loopback são usados apenas pelo teste. O controlador cria seu mundo descartável, pergunta ao cliente sua versão, lugar e estado, e encerra a sessão depois de reunir o relatório.

```powershell
node fixtures/visual-lab-1.21.1/review.mjs --game-dir .mqdk-work/art-session --out .mqdk-work/art-session-captures --port 25599
```

A cena fixa seed 617, superfície, horário, clima, pose de inspeção e FOV. O comparador troca somente a paleta do sprite de liga, pede reload e aguarda o fim do overlay na mesma sessão. A última parte abre o inventário em survival, insere ingredientes nos slots reais e consulta o resultado no servidor. As capturas são geradas localmente porque incluem elementos vanilla.

## Recarregamento e templates

Para editar manualmente, gere o pack 34 com `make_samples.py pack DIRETORIO guided`, coloque o diretório em `resourcepacks` e ative acima de **Mod Resources**. Atualize PNG, modelos, sons ou traduções e use **F3 + T**. Use **/reload** para dados suportados pelo jogo, incluindo receitas e funções. Alterações Java, registros ou dependências requerem recompilar e reiniciar o cliente. Preserve o mundo descartável ao testar dados de worldgen.

Os [recursos do mod](src/main/resources) são exemplos executáveis de item model, blockstate, PNG, `.png.mcmeta`, partícula, configuração de atlas, som Vorbis, tradução, receita, loot e tag. `review.json` descreve o atlas de exemplo. Um atlas com ID próprio precisa de um consumidor que o carregue. A partícula da cena usa o atlas de partículas do jogo. Para regenerar binários originais use `uv run --no-project --with pillow python make_samples.py mod` com FFmpeg no PATH.

Edite os mapas de pixels em [pixel_art.py](pixel_art.py). Rode `uv run --no-project --with pillow python make_samples.py textures` para exportar somente os PNGs e metadados de animação. O [guia de grade nativa](../../.agents/skills/mc-asset-craft/references/pixel-vanilla.md) descreve a comparação da liga com o vanilla.


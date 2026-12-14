
# Autoria externa

## Blockbench

Use Blockbench ao precisar de pivô, UV, hierarquia e edição visual. Para um cubo simples ou item gerado, `asset_tool.py` pode produzir o JSON em um passo. Quando houver rig, mantenha o `.bbmodel` como fonte e escolha o plugin e exportador do runtime pelo tipo de animação. [Código do codec Java Block/Item](https://github.com/JannisX11/blockbench/blob/v5.2.4/js/formats/java/java_block.ts) · [Manual](https://www.blockbench.net/wiki/)

Prepare uma cópia local do Blockbench 5.2.4 com [bootstrap_external.py](../../mc-quality-assurance/scripts/bootstrap_external.py) usando `blockbench --checkout DIRETÓRIO`. Depois use Chromium/Edge local e [blockbench.mjs](../scripts/blockbench.mjs). O adaptador executa os codecs do Blockbench em perfil Chromium temporário, sem abrir seu perfil habitual.

```powershell
node blockbench.mjs --app 'C:\tools\blockbench' --chromium 'C:\tools\chrome-headless-shell\chrome-headless-shell.exe' --input bloco.json --output bloco.bbmodel --format bbmodel
node blockbench.mjs --app 'C:\tools\blockbench' --chromium 'C:\tools\chrome-headless-shell\chrome-headless-shell.exe' --input bloco.bbmodel --output bloco-final.json --format java --screenshot editor.png --textures .\src\main\resources
```

Use [este modelo de entrada](../templates/blockbench-block.json) para ensaiar a ida e volta. A exportação Java força 1.21.1 e recusa rotação em vários eixos por cubo. Confirme nomes das texturas no projeto e rode `validate_assets.py`. O argumento `--textures` resolve PNGs em `assets/<namespace>/textures/` de uma raiz local para a captura do editor. Confira render e iluminação no cliente. A rota acima cobre Java Block/Item e o formato editável. Para GeckoLib, AzureLib ou rig Java, use o tipo de projeto pertinente e os codecs suportados das skills de animação.

Para um rig Bedrock Entity, importe geometria e clipe juntos com `--format bbmodel --animation CLIP`. Reabra o `.bbmodel` e exporte a geometria com `--format bedrock` e os clipes com `--format animation`. O adaptador usa os codecs do Blockbench. Confirme o asset exportado no cache do runtime e em um cenário de animação antes de aplicar o processo a uma entidade do produto.

## Effekseer

Use o editor para curvas, emissão dirigida e composição quando o efeito se beneficia de um grafo autoral. Para fumaça, brilho ou trilha simples, experimente primeiro a implementação nativa. Para AAA Particles 2.0.0, o fluxo verificado usa [Effekseer 1.70e](https://github.com/effekseer/Effekseer/releases/tag/170e) e exporta o contêiner EFKE via `-cui -in fonte.efkproj -o saída.efkefc`. [Código do modo CLI](https://github.com/effekseer/Effekseer/blob/170e/Dev/Editor/Effekseer/Program.cs)

```powershell
python effekseer.py .\fx\impacto.efkproj --editor 'C:\tools\Effekseer170e\Tool\Effekseer.exe' --output .\build\impacto.efkefc --container
```

[effekseer.py](../scripts/effekseer.py) confere assinatura, tamanho e SHA-256 do binário exportado. Preserve caminhos relativos de materiais, malhas e texturas consumidos pelo efeito. Abra no runtime AAA como próximo passo. Um SKFE 1810 exportado com Effekseer 1.80.8 foi rejeitado pelo runtime do AAA 2.0.0 nesta checagem. O [fixture runtime](../../mc-quality-assurance/references/neoforge-1.21.1/external-runtime.md) admite um binário externo para o teste de leitura.

## Pixel art, áudio e inspeção

- Pillow e [asset_tool.py](../scripts/asset_tool.py) fazem corte, cores, atlas, folhas de revisão e tiras PNG com metadados. Trabalhe com grade e alpha do destino. Use `sheet` com arquivos ordenados. [Pillow](https://pillow.readthedocs.io/)
- Para desenho com camadas e timeline, [Aseprite](https://aseprite.org/docs/cli) tem modo batch. `aseprite -b fonte.aseprite --sheet folha.png --data frames.json` exporta folha e retângulos. A rota verificada no [LibreSprite 1.3 portable](https://github.com/LibreSprite/LibreSprite/releases/tag/v1.3) foi `libresprite -b sprite.png --sheet folha.png --data frames.json`. No Windows, espere o processo terminar e confira os dois arquivos. O LibreSprite pode retornar zero para uma entrada ausente. Verifique tipos de camada antes de converter fontes editáveis.
- [media.py](../scripts/media.py) usa FFmpeg e FFprobe existentes no PATH. `python media.py sound voz.wav voz.ogg` produz Vorbis mono a 48 kHz para fonte posicional. Use `--stereo` quando o asset é intencionalmente não posicional. Revise a definição de som do mod. `python media.py frames captura.mp4 quadros --at 0.5 --fps 8 --seconds 2` cria PNGs para revisão temporal. [FFmpeg CLI](https://ffmpeg.org/ffmpeg.html) · [FFprobe](https://ffmpeg.org/ffprobe.html)
- [Blender](https://docs.blender.org/manual/en/latest/advanced/command_line/arguments.html) pode rodar em background com script Python para autoria e exportação glTF. Use quando o destino aceita o formato ou quando a saída serve como referência. [Glslang 16.7.0](https://github.com/KhronosGroup/glslang/releases/tag/16.7.0) vinculou um par GLSL 150 via `glslang -l teste.vert teste.frag`. A prova de shader Minecraft exige também o pré-processamento e o passe de render da versão alvo.

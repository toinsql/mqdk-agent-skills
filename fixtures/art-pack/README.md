# Demonstração de pacote de arte

A ficha de cobre vem do fixture NeoForge existente. O medidor é uma proposta original com um cubo raso de geometria Java já delineado. A mesma família tem um token EDIT, um ícone CREATE, um atlas UV 64×32 e um painel 176×166 com quatro estados do botão em imagens próprias.

O plano inclui cinco âncoras nativas do JAR 1.21.1 para curadoria local, o comparador de Oreganized por link da biblioteca e a folha ortográfica original do medidor. A projeção técnica vem dos vértices do [modelo JSON](assets/mqdkdemo/models/item/survey_gauge.json). Confira as regiões UV em texels. Os multiplicadores da representação normalizada do JSON são 4 na horizontal e 2 na vertical para esse atlas.

Execute da raiz do MQDK. O comando de inspeção privado usa a instalação reconhecida por `vanilla.py`. Se precisar indicar outra instalação, acrescente `--vanilla-jar` com o arquivo 1.21.1 a `inspect-refs` e `build`.

```powershell
$tool = '.agents/skills/mc-art-orchestrator/scripts/art_pack.py'
$plan = 'fixtures/art-pack/plan.json'
$work = '.mqdk-work/art-director-edition/evidence/e02'
$run = "$work/exemplo"
$pack = "$run/survey-gauge/r01"
uv run --no-project --with-requirements requirements-test.txt python fixtures/art-pack/prepare.py
uv run --no-project --with-requirements requirements-test.txt python $tool inventory . --include fixtures/neoforge-1.21.1/src/main --include fixtures/art-pack/assets --out "$run/inventory.json"
uv run --no-project --with-requirements requirements-test.txt python $tool validate $plan
uv run --no-project --with-requirements requirements-test.txt python $tool inspect-refs $plan --root . --out "$run/local-refs"
uv run --no-project --with-requirements requirements-test.txt python $tool build $plan --root . --out $run
uv run --no-project --with-requirements requirements-test.txt python $tool archive $pack "$run/survey-gauge-r01.zip"
```

Abra `ENVIO-MANUAL.md` no pacote. Você faz upload da base, máscara e folhas de referência indicadas em cada lote no Nano Banana 3, junto do prompt que pede fundo transparente real. Baixe o PNG original, renomeie conforme a lista e traga-o para o ChatGPT. `CHATGPT.md` reúne as instruções de retorno.

| Saída | Checagem |
| --- | --- |
| `icons-001` | Canvas 2048×2048, S=8, duas áreas de produção 128×128. I001 preserva a silhueta do PNG original por máscara. |
| `uv-001` | Canvas 1024×1024, S=8, T001 ocupa 512×256. A máscara protege os texels externos às seis ilhas. |
| `gui-001` | Canvas 1024×1024, S=4, U001 ocupa 704×664. U002–U005 usam 256×80 cada e compartilham densidade e posição lógica. |
| `references` e `local-refs` | O índice portátil explica as âncoras. As imagens vanilla ficam na inspeção privada. |

A cena de revisão do medidor está especificada no plano. A implementação do medidor e um retorno real do Nano Banana 3 são necessários para essa prova. Para exercitar o importador, execute o ensaio a seguir. Ele usa o laboratório visual em cópia descartável com um texel de teste, verifica correção, crítica registrada de teste, dry-run e aplicação.

```powershell
uv run --no-project --with-requirements requirements-test.txt python fixtures/art-pack/return_smoke.py .mqdk-work/return-smoke
```

O ensaio cria o consumidor, um mundo descartável em `game` e `scenario.json`. Compile o consumidor com `gradlew.bat build` e execute `runClient` e `mctest_scenario.mjs` com o cenário gerado e os parâmetros do [laboratório](../visual-lab-1.21.1/README.md). Mantenha somente os recursos do mod ativos para o cliente carregar a textura integrada. Veja [retorno manual e importação](../../.agents/skills/mc-art-orchestrator/references/returns.md) para reproduzir com os PNGs originais de uma entrega real.

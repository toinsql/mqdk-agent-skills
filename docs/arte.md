# Direção de arte no consumidor

[Instale e ative a skill](install.md#ativar-e-migrar). No projeto, o Codex executa os scripts. GPT/ChatGPT dirige e critica. O usuário escolhe a direção, libera os insumos e controla o envio. Nano Banana 3 é o pintor previsto para raster autoral. Modelos, UV, layout, sinais de gameplay e integração permanecem no consumidor. Preserve fontes editáveis, licenças, créditos e originais separados das derivações.

## Preparar e exportar

1. Peça a `$mc-art-orchestrator` o inventário e as relações por ID. Confira no código os vínculos em runtime. Abra duas âncoras locais 1.21.1 e a biblioteca. Declare forma, luz, material, densidade, transparência e critério de aceitação por peça no [plano](../.agents/skills/mc-art-orchestrator/references/manifest.schema.json).
2. Siga [os comandos de montagem](../.agents/skills/mc-art-orchestrator/references/workflow.md). Rode `validate` e `inspect-refs`, abra a folha privada e só então use `build`. Confira base, máscara, prévia, recortes e dimensões. Mantenha os dados em diretório temporário ou ignorado. O [exemplo completo](../fixtures/art-pack/README.md) roda na distribuição.
3. Para ChatGPT, exporte a revisão em uma pasta nova. Use um nome novo para cada ZIP.

```powershell
$tool = '.agents/skills/mc-art-orchestrator/scripts/art_pack.py'
$pack = '.mqdk-work/lotes/meu-projeto/r01'
uv run --no-project --with pillow --with jsonschema python $tool archive $pack .mqdk-work/revisao-r01.zip
```

O ZIP inclui manifesto, guias, prévias, prompts e referências liberadas. O manifesto preserva textos, caminhos relativos e dados de proveniência. Confira esses campos, os metadados dos originais e a permissão para cada destino antes de compartilhar. Exclua segredos e dados privados na origem e reconstrua o pacote se necessário. Mantenha o master privado fora do ZIP.

## Manual e ChatGPT

Anexe o pacote revisado ao ChatGPT ou extraia os arquivos indicados em `CHATGPT.md`. Peça que leia o manifesto e devolva por ID a decisão, motivo, região nativa, o que preservar e evidências ausentes. Isso funciona como contexto portátil e não instala skills no ChatGPT.

Confira a disponibilidade do modelo e do tamanho na conta. Para cada lote, copie o prompt e envie ao pintor apenas os anexos de `ENVIO-MANUAL.md`. Baixe o PNG original, sem screenshot ou reencode, use o nome previsto e guarde os bytes. Devolva os originais ao ChatGPT e à sessão local. Registre modelo, revisões, uploads e intervenções. Se faltar pintura, marque `WAITING_FOR_ART`.

## API opcional e integração

A [prévia de montagem](../.agents/skills/mc-art-orchestrator/references/google.md) é local. Para o [adaptador de retorno](../.agents/skills/mc-art-orchestrator/references/returns.md#google-cloud-opcional), confira a prévia de `art_return.py cloud`, os hashes, o projeto, o modelo e o teto. Só transmita com autorização explícita para o lote e ADC configurado. O limite é estimado por sessão. Concilie erros e cobrança antes de repetir. O adaptador foi testado com respostas simuladas.

Nos dois fluxos, siga [retorno e importação](../.agents/skills/mc-art-orchestrator/references/returns.md). Faça ingestão, confira grade e alpha, critique a 1× e peça correções localizadas. Verifique vínculos, leia o plano de importação e aplique pelo hash em cópia descartável. Preserve o diário de rollback. Recompile, confira JAR, hashes e capturas por família na mesma cena e nas escalas previstas. A [ficha visual](../.agents/skills/mc-asset-craft/templates/revisao-vanilla.md) separa validação técnica, aprovação artística e aprovação em jogo.

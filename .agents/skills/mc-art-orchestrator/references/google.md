# Handoff Nano Banana 3

## Interface manual

Escolha uma interface cuja conta exiba **Nano Banana 3** e permita anexos e download original nas dimensões necessárias. A ajuda do app Gemini descreve exportação 1K e 2K de acordo com o plano, e a lista de modelos da interface pode variar. Confirme ambos ao abrir o lote. Use o pacote por arquivo sem chave. Confira PNG RGBA, alpha, canvas e grade após o download. A imagem original fica vinculada ao lote pelo nome de retorno e hash. [Ajuda do app Gemini](https://support.google.com/gemini/answer/14286560?hl=pt-BR) · [Nano Banana 3](https://deepmind.google/models/nano-banana/nano-banana-3/)

## Prévia local do Google Cloud

O [fluxo do marco 3](returns.md#google-cloud-opcional) acrescenta a opção de transmitir usando ADC após o consentimento por hash e ingerir o PNG pelo contrato de retorno. A prévia de montagem abaixo continua disponível para inspecionar os dois perfis.

O perfil simulado é REST `generateContent`, `gemini-nano-banana-3`, `locations/global` no Google Cloud. O transporte opcional usa ADC/OAuth com projeto e credenciais do operador. A prévia mostra destino, formato, canvas, hashes, dimensões, tamanho, template e teto estimado. Os placeholders representam os arquivos em base64. O comando `art_pack.py dry-run` não transmite. O comando `art_return.py cloud` com `--authorize` pode transmitir e gerar cobrança. Só o perfil de dimensão exata com guia visual segue pelo adaptador. [Guia Google Cloud](https://docs.cloud.google.com/gemini/platform/models/guides/gemini-nano-banana-3)

| Perfil | Configuração |
| --- | --- |
| Dimensão exata com guia visual | `generationConfig.imageConfig.imageSize` no formato `WIDTHxHEIGHT`, sem `aspectRatio`. O Cloud documenta área aproximada de 0,26 a 4,2 MP e razão até 8:1. A máscara anexa serve como guia visual. |
| Máscara binária de endpoint | `--opaque-matte "#364452"` modela uma derivação opaca. A requisição usa `imageMetadata.referenceType` com `BASE_IMAGE` e `MASK`. Base e máscara têm dimensões iguais e até 2K. O retorno herda as dimensões da base. A saída mantém a necessidade de conferir alpha e pixels protegidos, em especial junto às bordas da máscara. |

Ambos pedem PNG. O perfil local limita-se a 14 imagens e a 7 MB de arquivos antes de base64 como orçamento de handoff. O Google apresenta 14 como recomendação para `generateContent` em Nano Banana 3 e como limite no Studio e no upscale direto. A API também documenta presets 1K, 2K, 4K e 8K e rotas de entrega apropriadas para arquivos grandes. Esta prévia usa apenas canvas de até 2K de área. [Limites de geração](https://docs.cloud.google.com/gemini/platform/models/capabilities/gemini-image-generation-limitations) · [Máscara binária](https://docs.cloud.google.com/gemini/platform/models/capabilities/mask-edit-images)

A Gemini Developer API/AI Studio usa seus próprios modelos publicados, autenticação e interfaces. A documentação atual descreve alpha nativo em `response_format.background` para a rota Interactions aplicável. Use a especificação daquela rota ao implementar outro perfil. [Gemini Developer API](https://aistudio.google.com/docs/image-generation)

Antes de autorizar o envio, verifique o modelo, o endpoint, as permissões, o preço na conta e a revisão dos anexos. Exija autorização explícita com escopo e orçamento. Reserve custo por chamada com limite de tentativas. Registre hashes, dimensões, ID de solicitação, número de tentativas e custo sem gravar credenciais ou dados dos arquivos no log. Concilie retornos ambíguos antes de repetir e guarde o PNG original. Os valores do dry-run são fornecidos pelo operador e a cobrança observada permanece zero.

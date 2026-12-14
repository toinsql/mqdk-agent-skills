# Contrato de montagem e retomada

O comando é `scripts/art_pack.py` na skill. Use Python 3.11+ com Pillow e jsonschema. Da raiz do MQDK, `uv run --no-project --with-requirements requirements-test.txt python` inicia o ambiente. No consumidor, instale `pillow` e `jsonschema`.

Abra `ENVIO-MANUAL.md` no pacote gerado. Ele lista prompt, máscara, base e todas as folhas de referência autorizadas por lote. Você faz os uploads ao Nano Banana 3, baixa o PNG original com fundo transparente exigido no prompt e envia esse PNG de volta no ChatGPT. `CHATGPT.md` traz uma mensagem pronta para acompanhar o upload.

| Comando | Insumo e saída |
| --- | --- |
| `inventory ROOT --include PATH --out inventory.json` | Repita `--include` para raízes de código, recursos e documentação. Inventaria arquivos, PNGs e vínculos explícitos de modelos, blockstates e partículas. Examine fontes, atribua IDs e registre relações de runtime no plano. |
| `validate plan.json` | Valida o JSON Schema 2020-12, IDs, alvos das arestas, campos técnicos e geometria. |
| `inspect-refs plan.json --root ROOT --out PRIVATE` | Monta folhas locais para inspeção, inclusive referência restrita. Use uma pasta privada fora do pacote. `--vanilla-jar` permite indicar a instalação exata. |
| `build plan.json --root ROOT --out OUT` | Produz `OUT/PROJECT/REVISION` e falha quando a revisão já existe. `--vanilla-jar` também funciona aqui. |
| `archive PACKAGE ART.zip` | Confere geometria e hashes e inclui apenas os arquivos declarados, com ZIP determinístico. |
| `revision PACKAGE BATCH RETURN.png defects.json --out REVIEW` | Prepara uma correção em áreas selecionadas por ID e preserva os bytes retornados. A saída tem prompt, base, crops, máscara e hashes. |
| `dry-run PACKAGE BATCH --cloud-project PROJECT --out request.json` | Produz a prévia do perfil Google Cloud e os hashes dos anexos. [Perfis Google](google.md) |

## Autoria do plano

Declare as relações de modelo para atlas com `texture` e de variante para controle com `state`. Estados de UI compartilham família, tela e elemento. Reserve um destino por PNG criado. Para editar um atlas compartilhado, indique o mesmo caminho de origem e destino e recortes nativos disjuntos por ID. A validação antecipa conflitos antes do envio. A conferência de UV e hitbox ainda depende dos arquivos do consumidor.

Copie o [exemplo integrado](../../../../fixtures/art-pack/plan.json) e ajuste caminhos e IDs. Caminhos de operação são relativos a `--root`. Dê a cada ID o mesmo significado em revisões sucessivas. Declare destino, localizador técnico e se o caminho é proposto. O campo `source` alimenta EDIT e pode usar um recorte explícito de atlas; REMOVE fica no inventário e ausente das folhas. KEEP integra a máscara preta e pode mostrar uma base autorizada. Diferencie dimensão final e densidade no espaço de destino. Declare exceções de densidade de GUI com a razão de projeto.

O manifesto editável segue `manifest.schema.json`. O manifesto derivado segue `package.schema.json` e inclui o plano em `plan`, o resultado em `pages[].slots`, a proveniência em `reference_evidence` e o tamanho e SHA-256 em `files`. Use `summary_pt` por asset e `objective_pt` por layout para redigir o relatório em português enquanto os campos técnicos alimentam o prompt em inglês. As arestas em `plan.relations` representam vínculos muitos-para-muitos. O mapa textual e Mermaid vêm das mesmas arestas.

Em referências, `native` exige PNG e dimensão de origem confirmada. `appearance` aceita PNG, JPEG ou WebP estático de captura ou render. Uma prévia pode ser reduzida e traz a categoria de aparência. `link` armazena fonte, lição e observação sem inferir tamanho ou hash. `catalogue` reutiliza o ID da biblioteca. Registre o que você observou de fato e atribua observações de terceiros à fonte. Organize estudos por material, silhueta, enquadramento, UV, UI e contexto. Para evidência de movimento, leia o material temporizado antes de descrever a duração.

Defina permissões de redistribuição e upload a partir dos direitos e da autorização do projeto. O pacote portátil só inclui imagens de referência com ambas as permissões. Referências restritas conservam metadados, princípio e link. Assets de base e máscaras também precisam de liberação para o handoff. Mantenha o pacote privado quando incluir bases privadas autorizadas apenas para o destinatário. A lista de upload do lote identifica seus anexos, e `CHATGPT.md` permite retomar em outra conversa.

## Geometria

O eixo x aponta para a direita e y para baixo. Um retângulo `[left,top,right,bottom]` inclui topo e esquerda e exclui direita e fundo. Vistas do atlas, crops de revisão, frames e máscaras por ID usam texels nativos. As posições em página usam pixels físicos. UI registra posição em pixels lógicos de tela. A escala `S` por página amplia ambos os eixos por nearest-neighbor. Cada retângulo ocupa células contíguas e se centraliza com origem alinhada. A margem é individual por slot e a folga entre produções soma as margens adjacentes. O empacotamento estável abre páginas adicionais por layout sem alterar densidade.

`TARGET.png` contém somente pixels de edição pré-existentes e espaço transparente. `MASK.png` contém o branco editável e o preto protegido. Uma máscara binária nativa opcional recorta o retângulo. Ilhas UV travadas, frames de VFX e silhueta bloqueada de uma base EDIT restringem a área branca. `PREVIEW.png` fornece a visualização com rótulos em áreas de margem disponíveis. O briefing é a legenda textual completa. A folha REF é independente. Mantenha base, guias, PNG retornado e crops com nomes e hashes vinculados.

O gerador opera sobre o plano editorial. Inventário estático mapeia caminhos explícitos. Poses, vínculos via código e compatibilidade de assets de runtime exigem inspeção das fontes e jogo. O gerador de pacote não extrai características semânticas das imagens. O diretor fornece análise por ID. Um pacote tecnicamente válido ainda precisa de pintura, validação do retorno e revisão artística.

## Correção localizada

Forneça apenas defeitos observados no original retornado. A ferramenta cruza o recorte com a máscara original. Use uma nova pasta por tentativa e guarde o pacote pai e os retornos anteriores.

```json
{
  "I001": {
    "defect": "The top lip blends with the center. Use one level of separation on the upper-left cluster.",
    "native_rect": [4, 4, 11, 9]
  }
}
```

Após o retorno, use o [fluxo do marco 3](returns.md) para ingestão, diagnóstico técnico, crítica, pacote de correção com máscara vinculada ao pai e importação segura. Preserve ambos os contratos quando retomar um pacote do marco 2.

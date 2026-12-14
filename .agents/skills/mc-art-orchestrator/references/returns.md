# Retorno e importação

Use `scripts/art_return.py` com Python 3.11+, Pillow e jsonschema. O ciclo manual é o padrão. O ChatGPT prepara o pacote produzido por [art_pack.py](workflow.md), com instruções em `ENVIO-MANUAL.md`, prompts e todas as folhas autorizadas de cada lote. Você faz o upload ao Nano Banana 3, baixa os originais com fundo transparente e faz upload dos PNGs no ChatGPT para a revisão por ID. Execute a importação primeiro numa cópia descartável do consumidor. Use caminhos de destino relativos à raiz desse projeto. Preserve os pins do perfil.

## Receber e revisar

```powershell
$art = '.agents/skills/mc-art-orchestrator/scripts/art_return.py'
$session = '.mqdk-work/meu-retorno'
$pack = 'CAMINHO/PROJETO/REVISAO'
$project = 'CAMINHO-DO-CONSUMIDOR'
$batch = 'icons-001'
$returned = 'CAMINHO-DO-PNG-ORIGINAL'

uv run --no-project --with-requirements requirements-test.txt python $art start $pack $session
uv run --no-project --with-requirements requirements-test.txt python $art ingest $session $batch $returned
uv run --no-project --with-requirements requirements-test.txt python $art review $session $batch "$session/review-icons"
uv run --no-project --with-requirements requirements-test.txt python $art verify $session --root $project --out "$session/verify.json"
```

Use o nome de retorno em `batches/LOTE/HANDOFF.md` e baixe o PNG original da interface. `start` guarda o manifesto e os anexos declarados com seus bytes originais. `ingest` registra mesmo um retorno reprovado, incluindo a origem declarada, o SHA-256, formato, dimensões, máscaras e erros encontrados. Cada sessão guarda uma devolução inicial e os retornos das tentativas. Compare `receipt.json`, `PROTECTED-DIFF.png` quando presente, `crops/` físicos e `candidate/` nativos. Erros de nome, formato, dimensão ou gutters pedem nova devolução com o contrato correto. Para distinguir novas devoluções iniciais, abra nova sessão com o pacote original ou faça nova revisão editorial quando o contrato mudar.

O manifesto determina o slot e o fator S. A prova de grade refaz a ampliação inteira e compara os quatro canais, inclusive RGB sob alpha zero. A caixa ocupada, os texels, as bordas, a distribuição de alpha, cores fora das rampas e fases de transição nos eixos ajudam a localizar deslocamentos, bleed e evidência de mais de uma escala. Uma mudança de posição em texels inteiros dentro de um slot livre pode respeitar a grade. Declare `expected_bounds` quando a caixa visível tiver coordenadas obrigatórias. As letras, a qualidade da luz, a silhueta de um objeto novo, a direção de pincel e padrões que também caem exatamente na grade exigem inspeção humana. O relatório de PNG conserva a presença e o hash de perfil ICC e metadados selecionados. Compare a cor efetiva no cliente ao aprovar.

Sem `--policy`, exija uniformidade exata. Uma política local pode indicar ocupação, margem transparente, caixa visível, checagem estrita da paleta, IDs críticos e orçamento. Exemplo de política para `start --policy politica.json`.

```json
{
  "review_budget": {"critical": ["I001"], "per_batch": 2, "per_critical_asset": 1},
  "raster": {
    "I001": {"clear_border": 1, "min_occupied": 12, "expected_bounds": [2, 3, 14, 13]},
    "I002": {
      "normalization": {"max_channel_delta": 1, "max_blocks": 2, "reason": "Pequeno desvio de RGB opaco aceito para revisão."}
    }
  }
}
```

Na normalização opcional, o bloco deve ter uma cor real dominante em pelo menos 95% dos pixels, todos opacos, e os desvios por canal ficam no máximo em 2. O relatório identifica cada texel, cor, contagem e erro. Um bloco ambíguo ou uma alteração de alpha reprova o candidato. Os perfis `binary`, `opaque` e `graded` vêm de cada asset. Um `KEEP` e qualquer pixel preto na máscara ficam protegidos.

Abra a ficha [Vanilla+](../../mc-asset-craft/templates/revisao-vanilla.md), a folha 1×, a ampliação inteira e o crop devolvido. Use as referências autorizadas do relatório e a inspeção privada para fontes restritas. Registre em `decisions.json` observações concretas para todos os campos, evidências locais para cada ID e a resposta a cada alerta. `approve-for-integration` autoriza preparar a integração. Em projeções 2D e 3D, compare partes, material, proporção, cor e escala de detalhes com o modelo renderizado.

## Corrigir por ID

Crie `defeitos.json` com observações específicas e um recorte em texels nativos quando couber.

```json
{
  "I001": {
    "defect": "A aresta superior fundiu com o rebaixo quando inspecionada no inventário. Separe os dois valores na borda indicada.",
    "native_rect": [4, 4, 11, 9]
  }
}
```

```powershell
uv run --no-project --with-requirements requirements-test.txt python $art correct $session $batch defeitos.json
uv run --no-project --with-requirements requirements-test.txt python $art ingest $session $batch 'CAMINHO-DO-REVIEW-01-RETURN.png' --attempt 1
```

O pacote de correção inclui base de contexto, crops, máscara, prompt, referências autorizadas pelos IDs e nome de retorno. Se a interface oferecer somente o canvas original, gere o pacote com `correct --full-page` desde o início da tentativa. Uma mudança em área protegida do retorno reprova a tentativa. A CLI recompõe a seleção sobre a base anterior e verifica novamente todos os slots. Reveja os hashes por ID para reutilizar observações ainda válidas.

O padrão é de duas tentativas por lote e uma por ID declarado crítico. Mudanças de teto exigem `reason` na política. Ao esgotar o orçamento, registre o ID bloqueado, guarde a evidência e mantenha o recurso existente.

## Verificar recursos, aplicar e reverter

`verify` usa o [validador de recursos](../../mc-asset-craft/scripts/validate_assets.py) com overlay em memória. Use `--resources CAMINHO` para recursos manuais ou gerados adicionais, relativos ao consumidor, e `--external CAMINHO` para JARs ou raízes de dependências. Confira o JAR vanilla da versão quando houver referências do Minecraft. O [schema de vínculos](return-bindings.schema.json) aceita configuração em `--bindings ARQUIVO` para faces UV, margem, mipmap, sobreposições intencionais, dimensões e hitboxes de GUI, frames animados e JSON estritamente associado à entrega. Para JSON novo ou alterado, declare o ID, caminho, hash prévio (`null` para criar), objeto JSON e razão.

- UV Java explícito valida ligação à textura, ilhas, coordenadas em texels, `texture_size` quando declarada, rotação, inversões, padding e clipping. Use `faces` para mapear um nome de ilha do manifesto para `element`, `direction`, `rotation`, `flip_x` e `flip_y`. Para UV implícito, hierarquia não resolvida, exporters de entidades e modelos customizados, forneça evidência no formato do consumidor. O gate de atlas Java exige um JSON resolvido para seguir automaticamente.
- Os estados de UI são confrontados entre todas as páginas do lote editorial. Verifique espessura, foco, legibilidade, recorte de janela, hitbox real, elementos vizinhos e estados no cliente em pelo menos duas escalas. Sprites GUI com nine-slice ou tile verificam `.mcmeta`. Telas customizadas podem declarar hitboxes e dimensões em `bindings` a partir do código real.
- Frames de spritesheet com `.mcmeta` verificam ordem, divisão, área e timings. Declare `animation` nos vínculos para exigir metadados mesmo se o arquivo estiver ausente. Flipbooks do runtime verificam ordem e aparência no efeito real.

```powershell
uv run --no-project --with-requirements requirements-test.txt python $art plan $session --root $project --decisions "$session/review-icons/decisions.json" --out "$session/import"
uv run --no-project --with-requirements requirements-test.txt python $art apply $session "$session/import" --root $project --sha256 HASH-IMPRESSO
uv run --no-project --with-requirements requirements-test.txt python $art rollback $session --root $project
```

Repita `--decisions` para todos os lotes e indique em `plan` os mesmos vínculos e raízes usados em `verify`. Leia `plan.json` antes de aplicar. Ele mostra destino exato, hashes anteriores e novos, payload, decisões e arquivos auxiliares. `apply` exige o hash confirmado e os mesmos insumos. CREATE exige destino vazio. EDIT do arquivo existente exige o preimage do pacote. Uma edição de atlas pode atualizar retângulos disjuntos do PNG de origem. O diário guarda backup e bytes escritos e permite restaurar substituições e remover criações. Rollback recusa arquivos editados por outro processo depois da aplicação. Trabalhe sem editores concorrentes. Em caso de interrupção forçada, confira se o processo do arquivo `.mqdk-art-import.lock` terminou antes de remover a trava e executar rollback. Para aplicar outro plano depois de um rollback, use uma nova sessão e conserve o diário anterior.

## Aprovação efetivamente integrada

Monte datagen quando aplicável, faça build, compare recursos e abra a versão integrada no [cliente de QA](../../mc-quality-assurance/references/neoforge-1.21.1/art-lab.md). Use a cena declarada no pacote e [MCTest](../../mc-quality-assurance/references/neoforge-1.21.1/external-qa.md). Verifique também novas junções entre famílias, o material dentro da cena, a leitura à distância e os detalhes no modelo ou UI. Registre a decisão humana e as observações específicas. As capturas e logs devem vir de uma sessão cujo JAR foi conferido.

Preencha os campos a seguir no JSON de evidências para `approve SESSION PROVA.json --root CONSUMIDOR`.

- `plan_sha256`, `profile` igual a `{"minecraft":"1.21.1","loader":"neoforge"}` e `jar` relativo ao diretório da prova.
- `checks` com entradas `resources`, `gradle-build`, `mctest`, além de datagen quando usado. Cada entrada tem `result: "pass"`, `command`, `observed` e `log` relativo.
- `assets` por ID com `observed`, `integrated_sha256` mapeando cada caminho exato para o SHA-256 de `plan.json` e `captures` com listas de PNGs relativos. Use `inventory`, `hand` e `ground` para itens, `world` para blocos, `model` para UV, `ui` para telas e `vfx` para partículas. Inclua `gui_scales`, por exemplo `[1, 2]`, para os IDs de UI.

O comando verifica hashes atuais, entradas do JAR, documentação das verificações e arquivos de evidência. A interpretação das capturas e a correspondência entre log, cliente e arte são responsabilidade do revisor. Uma cadeia com origem `synthetic` permanece pendente de arte. A saída `APPROVED` significa que há decisão documentada e hash da versão em disco e no JAR.

## Google Cloud opcional

`ingest --source api-export` lê um PNG exportado externamente pelo mesmo verificador. `cloud` oferece a rota opcional `generateContent` do Google Cloud. Confirme o modelo `gemini-nano-banana-3`, o projeto e a permissão de envio, incluindo texto e imagens. A prévia mostra hashes dos anexos, dimensões, endpoint, orçamento e `consent_sha256`. O perfil usa dimensões customizadas com PNG transparente, e a máscara é um guia anexado. Ele aceita de aproximadamente 0,26 a 4,2 MP, razão até 8:1, e no máximo 14 anexos com 7 MB brutos neste adaptador. [Modelo Google Cloud](https://docs.cloud.google.com/gemini/platform/models/gemini/nano-banana-3) · [Transparência em generateContent](https://docs.cloud.google.com/gemini/platform/models/capabilities/transparent-images)

```powershell
uv run --no-project --with-requirements requirements-test.txt python $art cloud $session $batch --cloud-project PROJETO --model gemini-nano-banana-3 --max-calls 1 --estimate-usd 0.25 --budget-usd 0.25
```

Os valores são ilustrativos. Antes de transmitir, obtenha uma estimativa autorizada e configure ADC/OAuth na conta correta. Para a chamada efetiva, use o mesmo comando com a dependência opcional `--with "google-auth[requests]"` no `uv run` e `--authorize CONSENT_SHA256` na CLI. Para correção pendente, passe `--attempt N`. O diário reserva o custo estimado antes da chamada. Em caso de erro, concilie o estado e a cobrança na conta antes de repetir explicitamente com `--retry-reason`. O orçamento é uma trava local de chamadas estimadas. A cobrança real é controlada pela conta do provedor. O retorno usa o PNG binário original. A CLI ignora o texto e imagens de raciocínio da resposta. A prova do marco usou respostas simuladas e a prévia local.

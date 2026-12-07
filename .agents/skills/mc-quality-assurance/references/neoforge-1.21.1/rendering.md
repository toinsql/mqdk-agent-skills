# Pipeline gráfico 1.21.1

Base de assinaturas no artefato 21.1.268. Para outro pin da série 21.1, repita [a consulta local](api.md). Trabalhe no cliente físico.

| Superfície | Âncora em 1.21.1 |
| --- | --- |
| Entidades e BlockEntities | `EntityRenderer<T>#render(T,float,float,PoseStack,MultiBufferSource,int)`; `BlockEntityRenderer<T>#render(T,float,PoseStack,MultiBufferSource,int,int)`. Registre por `EntityRenderersEvent.RegisterRenderers`. Registre layer definitions via `RegisterLayerDefinitions`; adapte armaduras e camadas por `AddLayers` e extensões de item cliente. |
| Modelos | `ModelPart` no rig nativo, com pose de base e reset antes de aplicar keyframes aditivos. Caminhos JSON `models/item`, `models/block`, e `BakedModel`. Use propriedades e overrides da época, preservando o formato 1.21.1. |
| Itens e armaduras | `ItemInHandRenderer`, `ItemRenderer` e `ItemDisplayContext` ajudam a localizar a passagem real em inventário, chão, mão e terceira pessoa. Para item especial use `BlockEntityWithoutLevelRenderer#renderByItem` com a extensão cliente apropriada. Para armadura inspecione `IClientItemExtensions#getHumanoidArmorModel` ou `getGenericArmorModel`. |
| HUD e telas | `RegisterGuiLayersEvent` no mod bus recebe camadas com `GuiGraphics` e `DeltaTracker`. Use ids de camada e ordem explícita e restaure pose e scissor. Screens de menu seguem `RegisterMenuScreensEvent`. |
| Mundo | `RenderLevelStageEvent` no barramento NeoForge. Inspecione `getStage()`, `getCamera()`, `getPoseStack()`, `getModelViewMatrix()` e `getPartialTick()` (um `DeltaTracker`). Conteúdo relativo ao mundo deve rebater a câmera exatamente uma vez, respeitando a matriz entregue. |
| Vértices e materiais | `PoseStack`, `MultiBufferSource#getBuffer(RenderType)`, `VertexConsumer#addVertex` seguido dos atributos exigidos pelo formato. Deixe o responsável pelo buffer liberar o lote. `RenderType` governa shader, formato, transparência, teste/escrita de profundidade e culling. |
| Partículas e shader | Tipos no registry comum, fábrica no cliente via `RegisterParticleProvidersEvent`. Para shader próprio verifique `RegisterShadersEvent#registerShader` e ciclo de reload. Faça um fallback para render nativo se o efeito decorativo puder degradar. |

Um efeito deve ter âncora e relógio explícitos. Simule em ticks, interpole entre amostras e aplique a matriz vigente. Em trail, guarde pontos no mundo e rebase no desenho. Em beam e ribbon, limite segmento, espessura, distância e quantidade. Em decals, mantenha profundidade e teste sobre blocos adjacentes. Para volumes simulados, experimente sprites e camadas com sobreposição limitada. Para emissão, compare fullbright ou camada emissiva no escuro e à luz do dia. Bloom ou iluminação que afete o mundo exige um passe próprio ou integração comprovada.

Empilhe e restaure pose ao redor de cada desenho. Se alterar `RenderSystem` diretamente, confirme restauração de blend, depth mask, depth test, culling, shader color e texturas mesmo em retorno antecipado. Evite criar buffers, estados de render ou malhas a cada frame sem medir. Prove oclusão, ângulo, mãos alternadas, câmera própria e de observador, pausa, troca de dimensão e reload. Capture cenário base e carga representativa para medir frametime p95 e picos.

Esta versão usa entidades reais nos renderers, sem a API posterior de `EntityRenderState`. O QA estático sinaliza símbolos de port suspeitos. Build e testes com a implementação de render ativa confirmam o comportamento.

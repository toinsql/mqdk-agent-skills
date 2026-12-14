# VFX no cliente 1.21.1

Abra a [partitura](../../../mc-game-feel/references/vfx.md) antes de escolher dependências. Perfil exercitado com Java 21, Mojang Official e NeoForge 21.1.268. Preserve pins do consumidor. [Stage e cliente](external-runtime.md) · [MCTest](external-qa.md) · [Exportação](../../../mc-asset-craft/references/external-authoring.md).

## O que os artefatos demonstram

**Jogo** indica execução na bancada. **API** indica classe ou método no JAR resolvido. **XML** indica campo em projetos locais de exemplo 1.70e. **Projeto** indica implementação adicional que cabe ao programador. Traço indica falta de prova nesta auditoria. API e XML sozinhos não comprovam renderização, desempenho ou integração.

| Técnica | Cliente nativo | Photon 2.2.9 com LDLib2 2.2.43 | Effekseer 1.70e com AAA 2.0.0 |
| --- | --- | --- | --- |
| Emissor, ritmo, curvas | Jogo, ticks e posições analíticas | Jogo, ParticleEmitter, atraso, vida, taxa e Curve Bézier por eixo | Jogo, vida e SinglePVA. FCurve em XML |
| Cor, alpha, material | Jogo, DustParticleOptions e fragmentos de bloco. Alpha próprio exige passe compatível | Jogo, ARGB e TextureMaterial. API ColorOverLifetimeSetting | Jogo, alpha radial e FadeOut. AlphaBlend em XML |
| Trail, ribbon, beam | Jogo, arco de pontos com cauda. Fita contínua e feixe orientado são projeto | API TrailEmitter, AraTrailEmitter e BeamEmitter. Fita específica sem prova | Ribbon e Track em XML. Feixe entre alvos sem prova |
| Onda e geometria procedural | Projeto, faixa entre dois raios interpolados | Projeto, amostragem radial. Sem prova de malha de choque pronta | Jogo, Ring com 6 e 12 vértices, raios e velocidade |
| Órbita, ruído, turbulência | Jogo, hélices por seno e cosseno. Campo turbulento é projeto | API VelocityOverLifetimeSetting.OrbitalMode e NoiseSetting. Turbulência física sem prova | — |
| Emissivo e luz | Projeto, separar iluminação de vértice, fonte de luz e pós-processamento | API LightOverLifetimeSetting e TextureMaterial.HDRMode. Bloom sem prova | — |
| Shader, dissolve e distorção | Projeto, shader e acesso controlado a buffers | API CustomShaderMaterial, ShaderGraphMaterial, KilaDissolve, KilaDistortion e KilaScreenDistortion | Distortion em XML. Refração no AAA e dissolve sem prova |
| Decal projetado | Projeto, recortar na superfície | — | — |

Use partículas vanilla para sinais breves e trajetória simples. Prefira malha nativa quando precisão geométrica e ausência de dependências compensarem o custo de manter buffers e shaders. Photon vale a dependência quando a composição editável de emissores e materiais for central. LDLib2 fornece infraestrutura usada pelo Photon. A sonda ModularUI isolada só prova criação de UI. AAA faz playback nativo. Escolha essa rota para um projeto de editor que justifique validar bibliotecas nativas por plataforma, recarga e custo de primeiro uso.

## Autoria e inspeção

- Photon usa `FX.getFxData().objects()`, `ParticleEmitter.config`, `renderer.setMaterials` e `sizeOverLifetime.setSize`. Na curva de idade use quatro pares XY por segmento em `ECBCurves`. Grave com `serializeNBT` e `NbtIo.writeCompressed`. Reabra em outro FX, confira parâmetros e execute o objeto relido via `BlockEffectExecutor`. Edite a fonte Java e regenere. Não presuma edição bidirecional de workspace gráfico. Confira a versão com `jar tf` e `javap -classpath` antes de alterar a API.
- Effekseer parte de XML próprio. Abra o .efkproj para ajustes manuais e preserve a versão editada à parte do gerador. Reexporte pelo editor com `-cui -in fonte.efkproj -o saida.efkefc`. Confira assinatura EFKE, hash, leitura no parser e playback registrado de cada recurso. Não edite o contêiner. A rejeição histórica de SKFE 1810 está na referência de exportação. Sem garantia de round-trip para nós arbitrários.
- Para uma onda nativa em RenderLevelStageEvent, escolha o estágio pelo alvo de profundidade e pela ordem dos translúcidos. Gere dois vértices por ângulo, feche a emenda, subtraia a câmera uma vez, mantenha teste de profundidade e controle escrita para a faixa transparente. Para dissolve compare máscara e limiar por idade. Para distorção amostre uma cópia da cena, limite o deslocamento, proteja bordas e restaure o estado. Valide em jogo com e sem o passe. Essas extensões não foram exercitadas pelos cinco exemplos.
- Isole classes cliente. Um marcador replicado verifica observação local, sem provar latência em servidor dedicado. Exija evento identificado, confirmação autoritativa, reconciliação e teste com segundo cliente antes de ligar o impacto à regra real. A bancada visual de packs resolve enquadramento e recarga. Para verificar bibliotecas use o fixture externalTools com MCTest, parser, traços, PNGs e comparação de tempo por frame.

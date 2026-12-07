# Implementação e dados em 1.21.1

Abra `minecraft-modding`, `minecraft-testing`, `minecraft-resource-pack`, `minecraft-datapack` ou `minecraft-world-generation` somente para as áreas necessárias. Este perfil cobre diferenças que afetam o build 1.21.1.

| Área | Âncora e decisão de versão |
| --- | --- |
| Registries | `DeferredRegister.register(IEventBus)` no construtor do mod antes da criação dos registries. Guarde holders, resolva após registro. Use helpers especializados (`Items`, `Blocks`) quando reduzirem erro. |
| Ciclo de vida | Eventos com `IModBusEvent` pertencem ao barramento do mod. `FMLCommonSetupEvent` e `FMLClientSetupEvent` são paralelos. Faça mutações que dependem da thread principal com o `enqueueWork` do evento. |
| Lados | `Dist.CLIENT` é processo físico. `Level.isClientSide()` trata o lado lógico. Autoridade, loot e save ficam no servidor lógico. Classes cliente separadas devem entrar pelo código que só é carregado no cliente físico. |
| Componentes e serialização | Registre `DataComponentType` no registry adequado. Use `Codec` em `persistent` e `StreamCodec` em `networkSynchronized` conforme a política do componente. Imutabilidade ou cópia explícita evita alterar valores compartilhados e invalidar comparações. Teste dados antigos, ausentes e fora do domínio. |
| Attachments | Registre `AttachmentType` e configure a serialização conforme o holder. Leia a semântica de cópia e de persistência do tipo adotado. Em 1.21.1, trate sincronização de attachments do mod explicitamente por payload conforme o consumidor e quem precisa observar cada atualização. |
| Capabilities | Registre providers no `RegisterCapabilitiesEvent` do mod. Invalide cache de capability do bloco quando a exposição mudar. Capability faz consulta de contrato e precisa de persistência própria quando expõe estado que sobrevive ao save. |
| Payloads | Use `CustomPacketPayload`, `StreamCodec` e `RegisterPayloadHandlersEvent` no barramento do mod. Defina versão e direção de `PayloadRegistrar` deliberadamente. Em 21.1.268, os handlers são agendados na thread principal por padrão. Se selecionar a thread de rede com `executesOn`, use `IPayloadContext#enqueueWork` para acessar estado cujo dono é a thread principal. |
| Entidades | Registre tipo, atributos com `EntityAttributeCreationEvent`, goals adequados e sincronize estado observável via `SynchedEntityData` ou payload com público definido. Verifique mundo, despawn, spawn natural, distância de tracking e save. |
| Block entities | Registre `BlockEntityType`; teste `saveAdditional` e `loadAdditional` com registries e valor antigo, marque `setChanged`. Para alterações visíveis em remoto, defina o caminho do update tag ou update packet e verifique o momento do envio. |
| Menus e inputs | Menus são servidor e cliente. Valide `stillValid`, os índices de slots e rotas de shift-click. Use `RegisterMenuScreensEvent` e `RegisterKeyMappingsEvent` no cliente físico via barramento do mod. Capture input em contexto permitido e envie intenção, não o resultado. |
| Datagen, tags e receitas | `GatherDataEvent` no barramento do mod. Em 1.21.1 confira as opções `includeServer()` e `includeClient()` do evento e o MDK antes de adotar padrões posteriores. Use pastas singulares como `recipe`, `loot_table`, `advancement`, `structure`, `tags/item` e `tags/block`. |
| Worldgen | Procure tipo no registry daquela versão. Use entradas de datapack, bootstrap e provider apropriado à registry (`RegistrySetBuilder`, `DatapackBuiltinEntriesProvider`) e valide em mundos novos com seed fixa e bioma conhecido. |
| Reload | `AddReloadListenerEvent` no barramento NeoForge do servidor e `RegisterClientReloadListenersEvent` no barramento do mod no cliente. Construa dados durante a preparação e publique novo snapshot durante apply. Teste recarga com recursos presentes e ausentes. |
| Configuração | Use `ModConfigSpec` e registre tipo no contêiner do mod. Diferencie client, common e server, confira a necessidade de sincronização e faça o código tolerar evento de reload. |
| Mixin e AT | Prefira API e evento suportados. Quando necessário, documente classe e membro mojang-mapped, regra de lado e razão. Valide injeção ou transformação nos JARs empacotados em ambiente limpo. |

## Validação no servidor

Identifique o jogador pelo contexto recebido, valide direção, estado, dimensão, distância, permissões e intervalo de entrada. Limite payloads no decoder. Verifique se chunk e alvo estão disponíveis antes de resolver estado. Aplique consequências na thread correta e responda com estado autoritativo. Teste input inválido ou atrasado, duplicação, jogador fora do alcance e mudança de mundo. Teste também entrada tardia, observador, perda de tracking e reconexão. Use testes de round-trip para codecs e teste o tráfego entre clientes e servidor. [Data Components](https://docs.neoforged.net/docs/1.21.1/items/datacomponents/)

[Docs de rede](https://docs.neoforged.net/docs/1.21.1/networking/) · [Attachments](https://docs.neoforged.net/docs/1.21.1/datastorage/attachments/) · [Capabilities](https://docs.neoforged.net/docs/1.21.1/inventories/capabilities/) · [Eventos](https://docs.neoforged.net/docs/1.21.1/concepts/events/)

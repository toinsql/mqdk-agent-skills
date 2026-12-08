
# Bibliotecas opcionais em runtime

Use o painel, codec, pipeline ou renderer nativo quando o produto não requer a capacidade diferenciada da coluna. Inclua só o runtime exigido pela feature e deixe ferramentas de teste de fora da JAR.

| Perfil de laboratório | Escolha e teste |
| --- | --- |
| `photon` | Photon 2.2.9 com LDLib2 2.2.43 e KilaGraph embutido. Use para editor/autoria, emitters, trails, beams ou passes compostos. Crie e serialize `FX` com as APIs do cliente e recarregue na versão alvo. Abra o preview in-game e compare contagem de instâncias, opacidade, GPU e frametime. |
| `ldlib2` | Use para UI modular quando layout, binding e editor justificarem dependência. Construa `UIElement` e `ModularUI`, compare ids, foco, escala de GUI e sincronização. Uma tela ou HUD simples cabe em `GuiGraphics`. |
| `effekseer` | AAA Particles 2.0.0 integra um backend nativo Effekseer. Use após ler um `.efkefc` com o runtime exato. Compare cold-load, CPU/GPU e quantidade máxima de instâncias. |
| `geckolib` | GeckoLib 4.8.4, indicada para rigs de entidade, bloco animado, item e armadura. Teste o carregamento de `geo/` e `animations/`, depois confirme bones, transições e oclusão em jogo. |
| `azurelib` | AzureLib 3.1.10, alternativa para projetos que já têm assets ou APIs AzureLib. Confira cache de animação e geometria em executáveis da versão. Localizadores e classes diferem dos do GeckoLib. |
| `pal` | Player Animation Library 1.1.6 para layers de pose do jogador. Carregue a animação, verifique bone mapping, cancelamento e conflitos com camadas externas nas duas vistas. Use animação nativa para feedback de mão ou pose estática curta. |

## Preparo reproduzível

```powershell
python external_mods.py stage --profile photon --out .mqdk/runtime-photon --cache .mqdk/artifacts
python external_mods.py inspect .mqdk/runtime-photon/photon-neoforge-1.21.1-2.2.9-all.jar
```

[external_mods.py](../../scripts/external_mods.py) verifica os arquivos no [lock](external-mods.lock.json) e lê mod ids, dependências declaradas, artefatos embutidos e nível de bytecode. A presença de manifesto e classe compatível é o pré-requisito. Use o boot e uma ação específica para prova de operação. Estágio é uma seleção explícita e pode ser combinado repetindo `--profile`.

O source set `externalTools` do fixture contém sondas Java com os imports das versões fixadas. Para a bateria completa, faça stage dos perfis `photon`, `effekseer`, `geckolib`, `azurelib`, `pal` e opcionalmente `spark` em um diretório novo. Execute [client_lab.py](../../scripts/client_lab.py) com uma cópia descartável do fixture e os argumentos `--mods DIRETÓRIO --out NOVA-EVIDÊNCIA`. O cliente grava `game/mqdk-external/report.json`, escreve o `.fx` produzido e termina ao completar a prova. Para testar uma exportação própria, acrescente `--effect arquivo.efkefc`. Ao testar apenas um subconjunto no runtime, forneça o estágio completo para compilação via `--compile-jars`. Para interação autônoma no mundo, consulte [QA externo](external-qa.md).

[Photon Java e runtime](https://low-drag-mc.github.io/LowDragMC-Doc/en/photon2/java-api/) · [LDLib2](https://github.com/Low-Drag-MC/LDLib2/tree/1.21) · [AAA 2.0.0](https://modrinth.com/mod/aaa-particles/version/neoforge-1.21.1-2.0.0) · [GeckoLib](https://github.com/bernie-g/geckolib/wiki) · [AzureLib](https://wiki.azuredoom.com/) · [PAL](https://docs.zigythebird.com/pal/gettingstarted/how_to_add_lib_to_mod/)

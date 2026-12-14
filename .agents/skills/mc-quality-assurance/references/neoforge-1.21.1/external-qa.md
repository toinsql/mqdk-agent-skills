
# Ferramentas externas de QA

## MCTest e spark

MCTest 1.21.1.1 fornece JSON RPC em WebSocket loopback e uma ponte MCP opcional. Use [bootstrap_external.py](../../scripts/bootstrap_external.py) com `mctest --checkout DIRETÓRIO`. Passe o JAR resultante a [external_mods.py](../../scripts/external_mods.py) via `--mctest-jar`. Mantenha-o em runtime de desenvolvimento. [Branch 1.21.1](https://github.com/CoolerProYT/MC-Test/tree/1.21.1) · [Protocolo](https://mctest.coolerpromc.com/reference/protocol)

Sondas isoladas, como `status` ou `snapshot`, usam [adapters.mjs](../../scripts/adapters.mjs). Para ação e evidência repetível, execute [mctest_scenario.mjs](../../scripts/mctest_scenario.mjs) com o template [mctest-spark.json](../../templates/mctest-spark.json). O script exige o diretório de jogo esperado e o cliente em 1.21.1 no título. Cria um novo mundo plano, executa os passos e guarda observações, imagens e perfis novos. Encerra o mundo ao sair. Use `--quit` quando a sessão inteira for do laboratório.

O [client_lab.py](../../scripts/client_lab.py) verifica a tarefa Gradle, escolhe uma porta loopback, inicia o cliente isolado e executa o cenário. Passe a pasta de JARs verificados com MCTest e spark e o classpath de sondas indicado em [runtime externo](external-runtime.md).

Use `world.reopen` para fechar e reabrir só o save criado pelo cenário. Valide antes e depois o mesmo campo do inventário ou da BlockEntity. Trate a resposta imediata de `useOn` como tentativa do cliente. Aguarde e confirme o menu, o estado no servidor ou o inventário. Use `quickMoveItem` quando o loot ocupar slots aleatórios e verifique a retirada depois da ação.

Em um `snapshot` depois de uma ação assíncrona, use `expectWithinMs` com as asserções de tela ou widget. O runner repete apenas a leitura durante essa janela, que aceita até 10 s. Capture depois de confirmar o estado. Para ações de interface, use `clickWidget` com o ID observado no snapshot.

```powershell
python client_lab.py 'C:\temp\fixture' --mods 'C:\temp\dev-mods' --scenario mctest-spark.json --out 'C:\temp\evidence'
java --class-path 'C:\temp\dev-mods\spark-1.10.109-neoforge.jar' SparkSummary.java 'C:\temp\evidence\scenario\sessao.sparkprofile' 8
```

Para repetição comparável, capture a mesma seed, distância de render e janela temporal, com e sem a feature. Para spark, inicie com `spark profiler start --force-java-sampler` e finalize com `spark profiler stop --save-to-file`. [SparkSummary.java](../../scripts/SparkSummary.java) lê o protobuf com o schema do JAR spark fixado e resume duração, janelas e threads por peso amostrado. Use o arquivo real gerado no lugar de `sessao.sparkprofile`. Compare TPS e MSPT para servidor e frametime e GPU para cliente. Evite incluir o custo das capturas no intervalo que procura medir. [Comandos Spark](https://spark.lucko.me/docs/Command-Usage)

## MCDev MCP

Use [bootstrap_external.py](../../scripts/bootstrap_external.py) com `mcdev --checkout DIRETÓRIO`. Inicialize o índice vanilla com `node dist/cli.js init -v 1.21.1 --skip-callgraph`. Descubra os schemas com `adapters.mjs mcdev tools`, depois consulte `mc_get_class` ou `mc_search`. Restrinja por FQN e abra porções relevantes do retorno salvo em arquivo. Se só precisar de membros públicos, `qa.py api` usa o classpath local e dispensa indexação. [MCDev MCP](https://github.com/use-ai-for-mc/mcdev-mcp)

O runtime DebugBridge publicado pelo upstream tem alvos Fabric. Use MCTest ou o cliente de teste NeoForge para inspeção do jogo. [DebugBridge](https://github.com/use-ai-for-mc/debugbridge)

## JUnit e GameTests

O fixture usa JUnit Jupiter 5.11.4 em `testImplementation` / `testRuntimeOnly` para limites de carga sem JVM do jogo. GameTests usam APIs e recursos reais para registro, receita, NBT e rede. Execute `gradlew.bat test runGameTestServer` com Java 21. Leia contagens na saída e nos XMLs de `build/test-results/test`. Os dois caminhos pegam falhas diferentes. [JUnit 5.11.4](https://docs.junit.org/5.11.4/user-guide/index.html) · [GameTest 1.21.1](https://docs.neoforged.net/docs/1.21.1/misc/gametest/)

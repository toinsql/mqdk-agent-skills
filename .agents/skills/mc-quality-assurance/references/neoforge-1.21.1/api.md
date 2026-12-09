
# Consulta local de compatibilidade

Use Python 3.11+ e JDK 21. `$qa` aponta para `scripts/qa.py` da skill de QA. Resolva uma vez no módulo que será modificado e reaproveite o manifesto durante o trabalho.

```powershell
python $qa classpath 'C:\Meus Mods\Demo' --out '.mqdk/api'
$cp = '.mqdk/api/classpath.json'
python $qa api RegisterPayloadHandlersEvent --classpath $cp --event --method registrar --descriptor '(Ljava/lang/String;)Lnet/neoforged/neoforge/network/registration/PayloadRegistrar;'
python $qa api RenderLevelStageEvent --classpath $cp --event --method getPartialTick
python $qa api ItemStack --classpath $cp --exact
python $qa dependencies --classpath $cp --match neoforge
python $qa scan 'C:\Meus Mods\Demo' --classpath $cp --side server
```

- **Implementação.** Pesquise pelo nome curto, use `--exact` para confirmar a classe e prefira o nome qualificado diante de homônimos. `--method` exige nome exato e mostra descritores JVM, inclusive de construtores via `<init>`. `--descriptor` exige a sobrecarga exata e devolve código 1 se estiver ausente. O `javap` lê as declarações públicas e protegidas. Para métodos herdados, consulte a superclasse ou interface proprietária. `--members` mantém a busca textual rápida.
- **Eventos.** `--event` inspeciona a hierarquia até encontrar a marca `IModBusEvent`. Uma subclasse do `Event` sem essa marca indica o barramento NeoForge. Um supertipo ausente na busca torna a classificação indeterminada. Consulte a fonte para lado, momento de disparo e registro.
- **QA.** `scan --classpath` junta sinais de versão e imports explícitos ausentes à análise dos artefatos. Use `dependencies --classpath` para inspecionar só as dependências e `--match` para filtrar o manifesto sem abrir JARs. A auditoria lê metadados, intervalos Maven e bytecode de JARs apresentados, incluindo entradas Jar-in-Jar declaradas e a variante multi-release de Java 21. Quando a presença ou a versão de um mod fica indeterminada, o relatório emite aviso para conferir o run escolhido.

Para um módulo multimódulo, use `--subproject :neoforge`. Para verificar dependências de execução, gere o manifesto com `--configuration runtimeClasspath` e inclua JARs do run com `--jar`. Refaça o manifesto após mudar versões ou o grafo. O diretório de evidência precisa ser novo. Para uma consulta a um único artefato, `--jar` aceita o caminho direto. [Metadados NeoForge 1.21.1](https://docs.neoforged.net/docs/1.21.1/gettingstarted/modfiles/) · [javap do JDK 21](https://docs.oracle.com/en/java/javase/21/docs/specs/man/javap.html)

## Recursos reais

```powershell
python $qa resource 'data/minecraft/recipe/stick.json' --show --classpath $cp --jar $vanillaResources
python $qa resource 'item/copper_token' --jar 'build/libs/demo.jar'
```

`$vanillaResources` aponta para o JAR de recursos da instalação resolvida. No fixture ModDevGradle ele fica em `build/moddev/artifacts/neoforge-21.1.268-client-extra-aka-minecraft-resources.jar`. Compare a estrutura lida com o recurso que está escrevendo. `--show` exige caminho exato e limita a prévia a JSON/MCMETA. Continue usando o validador de assets para a árvore própria do mod.

## Provas e cache

[Payload C2S](../../templates/neoforge-1.21.1/java/dev/mqdk/examples/PayloadExample.java) e [key mapping físico de cliente](../../templates/neoforge-1.21.1/java/dev/mqdk/examples/ClientKeyExample.java) compilam no fixture com Java 21 e o pin NeoForge real. O `check` do fixture inclui a compilação. Consulte as [âncoras](api-anchors.json) somente para manter o perfil com `verify_api.py`. [Payloads](https://docs.neoforged.net/docs/1.21.1/networking/payload/) · [Key mappings](https://docs.neoforged.net/docs/1.21.1/misc/keymappings/)

O índice SQLite ao lado do manifesto guarda inventários compactados e saída do `javap` sob demanda. A troca do artefato invalida as entradas e diretórios compilados são lidos diretamente. `--no-cache` força consulta sem o índice. Num classpath de 84 arquivos, a prova de `registrar` teve mediana de 309 ms em cinco consultas quentes e 906 ms em cinco consultas sem cache. A primeira consulta com cache levou 1,58 s e o índice ocupou 76 KiB. Esses tempos excluem a resolução original pelo Gradle.

A compilação e o run continuam sendo as provas para genéricos, acesso, comportamento de evento e conflitos efetivos do loader.

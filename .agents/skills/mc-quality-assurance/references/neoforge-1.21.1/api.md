# Consulta local de API

Use Python 3.11+ e JDK 21. `$qa` aponta para `scripts/qa.py` na skill de QA.

```powershell
python $qa classpath 'C:\Meus Mods\Demo' --out '.mqdk/api'
python $qa api RegisterPayloadHandlersEvent --classpath '.mqdk/api/classpath.json' --members registrar
python $qa api VertexConsumer --classpath '.mqdk/api/classpath.json' --members addVertex
python $qa api BakedModel --jar 'C:\Meus Mods\Demo\build\moddev\artifacts\neoforge-21.1.268-merged.jar'
```

O init script resolve a configuração e os artefatos usados em `main`, sem editar scripts do consumidor. Use `--subproject :neoforge` em um build com vários módulos e `--configuration runtimeClasspath` para comparar resolução de runtime. Os logs precisam de um diretório novo. Refaça o manifesto se o build, as configurações ou a versão mudarem. Se a versão do Gradle não aceitar o init script, rode o Wrapper do projeto com `dependencies --configuration compileClasspath` e consulte os JARs resultantes via `--jar`.

Em Windows, se o caminho do projeto contém metacaracteres de CMD, o executor inicia diretamente o JAR do Gradle Wrapper do projeto para preservar o pin em `gradle-wrapper.properties`.

Para fazer busca rápida, comece pelo nome curto. Passe o nome qualificado para resolver ambiguidades. `--members` consulta apenas símbolos públicos da classe com `javap`, e `--members nome` filtra as linhas. Métodos herdados podem exigir abrir a superclasse. Consulte a fonte anexada para comportamento, lado e ciclo de vida. Sintaxe disponível significa compatibilidade de API e ainda exige execução no cenário correto.

[Âncoras verificáveis](api-anchors.json) registram classes e membros desta referência. `python verify_api.py --jar caminho.jar` na pasta de scripts confirma o conjunto.

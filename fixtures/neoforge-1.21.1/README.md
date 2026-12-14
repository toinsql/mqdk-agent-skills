# Fixture de integração NeoForge 1.21.1

JDK 21, NeoForge 21.1.268 e ModDevGradle 2.0.149. É um projeto independente. Copie a pasta para um caminho descartável se estiver testando geração de mundos ou runners. O repositório ignora `build`, `.gradle` e `run`.

```powershell
Set-Location fixtures/neoforge-1.21.1
.\gradlew.bat tasks --all
.\gradlew.bat build runGameTestServer
```

Os GameTests verificam preservação de item e componente no codec persistente e no codec de rede, além da receita carregada na registry de receitas. A ficha pode ser obtida com `/give @s mqdkfixture:copper_token` ou uma receita shapeless com lingote de cobre. A inspeção visual requer cliente, e a persistência de mundo exige salvar e reiniciar.

O source set `gameTest` contém as classes e estruturas de teste e fica fora de `build/libs/mqdk-fixture-0.1.0.jar`. Para um GameTest no servidor de produção, monte um JAR auxiliar separado:

```powershell
jar --create --file build/mqdk-testonly.jar -C build/classes/java/gameTest . -C build/resources/gameTest .
```

`test` executa sete casos JUnit da regra compartilhada pelo componente e pelo codec de rede. Para o cliente opcional com bibliotecas externas, use o [laboratório de runtime e MCTest](../../docs/tools.md). O source set `externalTools` só é configurado quando a execução fornece artefatos externos.

O `check` compila [os exemplos de payload e key mapping](../../.agents/skills/mc-quality-assurance/templates/neoforge-1.21.1/java) no source set `compatExamples`. Em uma cópia fora do MQDK, passe `-PmqdkCompatExamplesDir=C:\caminho\para\java` para incluir os exemplos. Eles ficam fora da JAR principal.

Use [production.py](../../.agents/skills/mc-quality-assurance/scripts/production.py) com os caminhos do servidor NeoForge instalado oficialmente e de uma instância nova. Ele copia as bibliotecas e JARs selecionados, configura loopback e guarda log. O usuário pode indicar aceite da [EULA do Minecraft](https://www.minecraft.net/eula) com `--accept-eula`. Use `--game-tests build/mqdk-testonly.jar --namespace mqdkgametests` para a variante GameTest.

Textura e NBT são originais deste fixture e podem ser regenerados com `python make_resources.py` e Pillow. Os arquivos Gradle Wrapper provêm do [MDK 82b1a8d](https://github.com/NeoForgeMDKs/MDK-1.21.1-ModDevGradle/tree/82b1a8d55938b8209e09848c626e5b8d0f9caaf9), com a licença Apache 2.0 no JAR. O bootstrap corresponde ao publicado na série Wrapper 8.14 e a distribuição executada continua 9.2.1, com SHA-256 fixado. [Checksums Gradle](https://gradle.org/release-checksums/)

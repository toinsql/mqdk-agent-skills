
# Verificação do MQDK 0.1.0

Execução local em Windows 11 com JDK 21, Minecraft 1.21.1, NeoForge 21.1.268, ModDevGradle 2.0.149 e distribuição Gradle 9.2.1.

| Checagem | Evidência observada |
| --- | --- |
| Formato e descoberta | Os sete `SKILL.md` passaram no `quick_validate.py` oficial. `skills/list` do Codex CLI 0.166.0 encontrou exatamente uma cópia habilitada de cada skill tanto no MQDK quanto num projeto temporário com instalação de projeto. |
| Instalação e ferramentas | 18 testes automatizados passaram, incluindo colisões com outras skills, preservação de edições locais, schemas, regressões de assets, inspeção de JAR aninhado e os protocolos dos adaptadores com fixtures locais. |
| Windows | Wrapper, build e probe de classpath passaram em um caminho com espaços, `&` e `é`. O executor usou o JAR do mesmo Wrapper após reproduzir a falha do batch padrão com `&`. |
| Referências de versão | 53 classes foram encontradas no classpath resolvido. Os membros públicos definidos no catálogo passaram na verificação. Fontes resolvidas foram consultadas para serialização, render e fluxo de rede. |
| GameTestServer | Três testes obrigatórios passaram em uma instância descartável. Foram verificados item e componente na serialização NBT, item e componente no codec de rede e a receita carregada com a saída esperada. |
| Resources | O JAR válido passou com zero erros e avisos usando os assets vanilla da versão. Uma cópia com a textura do item removida ainda tinha um ZIP e metadados válidos. A validação de assets encontrou o modelo que referenciava o PNG ausente. |
| JAR publicado pelo build | O pacote principal contém metadados, classe do mod, recursos e receita. Classes e dados de GameTest ficam no source set auxiliar. O instalador oficial do servidor 21.1.268 reconheceu o JAR em instância separada e a inicialização parou na exigência da EULA. |
| Rubrica | Sete casos cobrem as sete skills. O teste do comparador comprovou que uma perda funcional continua visível quando o custo de tokens cai no registro de exemplo. |

O pacote entrega cenários para cliente gráfico, multiplayer, persistência após reinício e desempenho. A execução desta versão concentrou-se no fixture de servidor e em verificação estática. MCTest e MCDev MCP foram exercitados com fixtures de protocolo, e o runtime real dessas ferramentas depende da instalação local indicada pelos adaptadores. A melhoria média dos mods e do consumo de tokens requer rodadas pareadas em projetos reais.

Reproduza os comandos de unidade e descoberta do [README](../README.md) e os GameTests do [fixture](../fixtures/neoforge-1.21.1/README.md). Os logs locais de integração foram preservados em `.mqdk-work`.

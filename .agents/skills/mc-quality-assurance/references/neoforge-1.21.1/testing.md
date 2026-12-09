# Execução e provas

Descubra com o Wrapper real antes de executar. `runData`, `runGameTestServer`, `runClient` e `runServer` são nomes de runs declarados no MDK ModDevGradle verificado. O NeoGradle pode gerar outros nomes. Projetos multimódulo precisam da tarefa qualificada. Mantenha instâncias de teste com diretórios e portas próprios, seed fixa quando útil, e encerre um servidor interativo com `stop`.

| Prova | O que observar |
| --- | --- |
| `test` (JUnit quando configurado) | Regras e limites em lógica pura. Um resultado `NO-SOURCE` significa ausência de testes na suíte. |
| `runGameTestServer` | GameTests detectados e resultado no log. Em 1.21.1 use `@GameTestHolder`, `@GameTest`, namespacing e NBT em `data/<id>/structure/`. `@PrefixGameTestTemplate(false)` permite o caminho `empty.nbt` sem prefixo de classe. |
| `runData` | Saída esperada e diff localizado. Rode datagen em uma chamada do Wrapper, depois `build` em outra. No MDK verificado, `processResources` pode rodar antes do provider na chamada combinada. Valide JSON e procure os arquivos gerados no JAR. Exclua o diretório `.cache` do empacotamento. |
| `runClient` | Interação, GUI, idioma, render, som, câmera e reload. Compare captura da escala de uso, cenário fixo e sequência temporal. |
| `runServer` ou servidor empacotado | Registro, inicialização e classe carregada no lado correto. Use dois clientes para mudança autoritativa, observador, cancelamento e persistência depois de reiniciar. |
| Build e pacote final | Inspecione o JAR, incluindo jar-in-jar, antes de copiar só o pacote e dependências requeridas para um servidor ou cliente limpo da mesma versão. Registre aceitação da EULA pelo operador quando necessária ao servidor dedicado. |
| Desempenho | Reproduza cena e orçamento. Compare TPS/MSPT do servidor e p95 de frametime do cliente com e sem a alteração, mesma seed, configuração e carga. Inclua caso de muitas instâncias. |

Para uma nova feature, dê a cada asserção uma condição observável que falharia com a regressão original. Um round-trip em memória prova codec e registro, e a passagem por save, restart ou rede real precisa de cenário adicional. Use [exemplos de cenários](../../templates/cenarios.json) e [adaptadores opcionais](../adapters.md).

Para estruturas jigsaw, valide `StructureStart.isValid()` ou coloque a estrutura antes de testar a distribuição por seed. Na 1.21.1, o codec aceita `size: 0`, mas `JigsawPlacement.addPieces` adiciona as peças ao builder apenas para profundidade positiva. Um template sem conectores pode usar `size: 1` e gerar uma peça. Um `/locate` amplo pode deixar o tick aguardando geração de terreno quando ainda falta uma estrutura válida.

O fixture standalone inclui um item, componente, receita, localização e GameTests separados do JAR principal. Use como padrão pequeno para testar persistência/transportes de dados com registros reais antes de ampliar para gameplay do projeto. [Guia de GameTests 1.21.1](https://docs.neoforged.net/docs/1.21.1/misc/gametest/)

# Integrações opcionais

Use também as [receitas completas de QA 1.21.1](neoforge-1.21.1/external-qa.md) para preparar o laboratório, executar cenários e analisar os resultados.

[adapters.mjs](../scripts/adapters.mjs) requer Node 22+. O arquivo de evidência deve ser novo. As ações de gameplay nos ambientes de QA ficam em cenários explícitos ou na sessão MCP interativa. O adaptador captura observações e consultas estáticas.

## MCTest

O branch [1.21.1](https://github.com/CoolerProYT/MC-Test/tree/1.21.1) declara MCTest 1.21.1.1, Java 21 e NeoForge 21.1.218. A coordenada correspondente retornou 404 durante a verificação do MQDK. Use um build desse branch, ou um artefato 1.21.1 que prove compatibilidade com seu pin, em runtime local de desenvolvimento. Mantenha-o fora de `implementation` publicável, `jarJar` e POM. Use a [configuração localRuntime oficial](https://mctest.coolerpromc.com/guide/getting-started) com versão e repositório confirmados.

```powershell
node adapters.mjs mctest client 25599 status '{}' cliente.json
node adapters.mjs mctest client 25599 snapshot '{}' menu.json
node adapters.mjs mctest server 25598 players '{}' jogadores.json
```

O endpoint é loopback. Consulte o [protocolo](https://mctest.coolerpromc.com/reference/protocol) e a tabela da versão fixada. Confira Minecraft, loader, cenário e porta antes de usar captura como evidência. Se a sessão MCP estiver disponível, use discovery nativo para os métodos de interação e capture o estado dos clientes e do servidor com nomes distintos.

## MCDev MCP

Use a release `2.2.1` ou a versão específica que você verificar, com JDK 21 e Node conforme o [upstream](https://github.com/use-ai-for-mc/mcdev-mcp). Inicialize o índice local com `mcdev-mcp init -v 1.21.1 --skip-callgraph`. Depois use o MCP configurado, ou passe o executável do Node e o caminho do `dist/cli.js` ao adaptador stdio.

```powershell
node adapters.mjs mcdev tools '{}' mcdev-tools.json node 'C:\tools\mcdev-mcp\dist\cli.js' serve
```

Para `mc_get_class` e `mc_search`, use o schema retornado pelo comando discovery. O adaptador fixa `version` em `1.21.1`. O índice vanilla complementa a busca rápida. Use a API resolvida do Gradle para símbolos NeoForge. O runtime do MCDev usa DebugBridge, que publica módulos Fabric analisados no [projeto upstream](https://github.com/use-ai-for-mc/debugbridge). Para gameplay NeoForge 1.21.1 use MCTest ou cliente e servidor tradicionais.

Os transportes do MQDK são exercitáveis com fixtures de protocolo. Sessões reais desses dois produtos requerem os respectivos binários ou builds instalados separadamente.

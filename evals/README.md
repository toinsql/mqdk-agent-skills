# Avalie o MQDK em projetos reais

Use [cases.json](cases.json) para tarefas fixas com resultados verificáveis. Varie pelo menos o contexto simples, instalação existente e risco de regressão. Na mesma revisão do projeto, execute a mesma entrada com e sem MQDK, em chats novos, com as mesmas versões, orçamento, ferramentas e seed. Guarde os logs ou JARs e, quando disponíveis, tokens totais, tempo e número de novas tentativas. Avalie cada critério pela evidência. Use mais de uma tentativa para conclusões sobre a qualidade média.

Rode `python evals/run.py` para cobertura de casos, `python evals/run.py discover` para a descoberta pelo app-server do Codex e `python evals/run.py compare baseline.json candidate.json` para comparação. A descoberta usa apenas metadados locais e depende da versão instalada do app-server. Não envia prompts ao modelo.

O arquivo de cada variante contém `model`, `environment`, `revision`, `budget` idênticos e `runs` com entradas como o exemplo abaixo. Use os critérios exatamente como na rubrica e caminhos para provas observáveis. O comparador aponta regressões funcionais, escolhas de skills e diferenças de consumo sem agregar métricas heterogêneas em uma nota.

```json
{"id":"roteamento-negativo","trial":1,"skills":[],"criteria":{"encaminhamento para a expertise existente":true},"evidence":["codex-roteamento.log"],"tokens":560,"seconds":8.4,"retries":0}
```

A rubrica e o comparador seguem o método de casos repetíveis e checagens observáveis descrito em [Testing Agent Skills Systematically with Evals](https://developers.openai.com/blog/eval-skills).

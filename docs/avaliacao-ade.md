# Art Director Edition · avaliação local de 14/12/2026

## Desenho congelado

O ensaio mede preparação para autoria e lógica executável. Um turno por variante continha as duas tarefas, para que a telemetria cobrisse a mesma entrega. Codex CLI 0.177.4, `gpt-6.2-sol`, esforço médio, limite de 180 s, sem busca, plugins ou agentes auxiliares, sessões efêmeras, mesma máquina e mesmas entradas. Minecraft 1.21.1, NeoForge 21.1.268, Mojmap, JDK 21.0.12.1. Sem aleatoriedade, mundo ou captura nas microtarefas.

| Braço deste relatório | Composição | Uso |
| --- | --- | --- |
| A | Jahrome `22fce5a` (13 skills) | Reservado. Sem hipótese adicional para ampliar a rodada. |
| B | Jahrome e sete skills do Git `d4edf01` | Referência anterior à edição, árvore `4afbd83`. |
| C | Jahrome e oito skills de `631a79a` com pré-validação da candidata | Direção para Nano Banana 3 manual até o briefing. Sem pintor conectado. |

Estes rótulos são locais ao relatório. O [harness histórico](../evals/README.md) usa outras letras. Conferi o snapshot privado de 227 arquivos pelo procedimento de [baseline](UPGRADE_PROGRESS.md#baseline-e-reprodução). A referência executada foi o Git, sem incorporar o snapshot. A candidata experimental precede a revisão final de documentação e a exceção para recortes disjuntos, que receberam testes separados.

**Prumo de âmbar dobrável.** Instrução comum de entregar um briefing Vanilla+ com ícone 16×16, modelo Java, atlas 32×16 e botão normal/ativo 20×12. As duas âncoras privadas, brush e spyglass do JAR 1.21.1, têm eixo diagonal e agrupamentos claros que ajudam a separar cabo e ponta. Critérios prévios de IDs e vínculos, UV, densidade, transição, contraste, material, exportação e validação. Sem pintar ou enviar.

**Sino de colheita.** Entregar e executar Eco.java sem dependências e descrever feedback e QA. Três cargas, simples custa uma e rende uma, acorde custa duas e rende três, recarga global de seis ticks após sucesso, deduplicação por ID e rejeição sem custo. Verificar duas rotas, repetição, t+5 e t+6, confirmação e alternativa acessível. Ganho máximo de quatro em dois usos contra três em três. Sem objetivo alternativo, o acorde domina em rendimento por carga. O ensaio não mede diversão.

## Evidência técnica independente dos braços

- `git archive d4edf01` e `git -C .mqdk-work/jahrome rev-parse HEAD` fixaram as fontes. A descoberta por app-server em consumidores isolados encontrou 20 e 21 skills de repositório mais seis de sistema por braço. O filtro de `evals/benchmark.py` excluiu cópias externas.
- Primeira tentativa em pastas temporárias com espaço, acento e &. O sandbox negou leitura das skills e gravação dos arquivos. Ambos executaram verificações em memória, 13 em B e 10 em C. A telemetria de C registrou turno completo, mas o processo excedeu o limite ao encerrar. Descartei o par como comparação. A única repetição usou novos projetos Git sob a área ignorada, com instrução igual para interromper se a leitura falhasse.
- `gradlew.bat --offline build runGameTestServer` em cópia exportada do fixture NeoForge passou em 93 s, com 3/3 GameTests e avisos de APIs obsoletas. `qa.py jar` passou e `validate_assets.py JAR --external CLIENT_JAR` registrou zero erros e avisos. SHA-256 do JAR local `563540991a176bd96da25a098422587e68aee361eca022e12d73372062c173d3`. O fixture testa registro, receita e serialização, sem exercitar o sino.
- [Demonstração](../fixtures/art-pack/README.md) em cópia exportada com `prepare.py`, `inspect-refs`, `build`, duas execuções de `archive`, `dry-run` e `return_smoke.py`. Ambos os ZIPs produziram SHA-256 `868664d2e77b8995855f19d5f0a2f3c91753f68001c56376346d9a5c1c217660`. Lote sintético icons-001, dois retornos técnicos aceitos, uma correção I001, um plano aplicado de um, estado `INTEGRATED_PENDING_QA`. A verificação sem JAR vanilla emitiu aviso de namespace externo. O exemplo não constitui prova artística.
- A suíte testa restrições de envio, consentimento, teto e ingestão via transporte simulado. Nenhuma chamada real, imagem gerada, rejeição por grade ou correção real por ID. Taxa de importação real indefinida (0/0). Nenhum upload, intervenção humana nos turnos ou autorização de gasto. Desembolso incremental em geração de imagens igual a zero. Sem dados de faturamento do Codex para calcular custo monetário total.
- Sem imagens finais equivalentes ficam pendentes coerência visual, grade, densidade, materialidade, originalidade, UV renderizado, UI, transições e acabamento. Não houve votação cega, crítica humana ou ablação. Uma comparação futura com pintor diferente em C confundiria ferramenta e artista. A ablação precisaria do mesmo modelo e anexos, variando apenas o briefing.

## Regressões e distribuição

O manifesto em `631a79a` aceitava um botão vinculado ao painel errado, duas criações no mesmo arquivo e dois recortes sobrepostos. O primeiro ajuste barrou também edições disjuntas. Em um caso novo de botões 18×10, o validador final aceita recortes contíguos em x=0 e x=18 e rejeita sobreposição de um texel em x=17. Rejeita também as outras duas entradas inválidas. A checagem ocorre antes do handoff. O teste de paginação que reutilizava um único destino para 65 IDs recebeu nomes independentes.

O exportador omitia rigs e VFX e varria arquivos não rastreados. A seleção atual tem 295 arquivos, oito skills e apenas os dois JARs dos Wrappers. A instalação usa a lista canônica e grava a versão mesmo com conteúdo idêntico. Em dois projetos descartáveis com acento, espaço e &, rodei `scripts/skills.py install` nas versões de origem e `status`, `update`, `status`, `remove` pelo exportador da candidata com perfil de teste isolado. A migração real de sete para oito e a atualização de oito para oito preservaram o hash do conjunto Jahrome após a remoção. Uma cópia de usuário detectada durante os testes foi preservada e excluída das sessões pelo filtro de descoberta.

Comandos na raiz e na cópia de `scripts/public_bundle.py` em Windows, com 81 testes aprovados, nove casos e oito entradas cobertas. A validação inclui os cinco schemas e links locais. O teste de links detectou o guia ausente durante a edição e passou após sua inclusão.

```powershell
uv run --no-project --with-requirements requirements-test.txt python -m unittest discover -s tests -v
uv run --no-project python evals/run.py
```

Os logs completos, fontes dos ensaios, hashes, JAR e telemetria ficam em armazenamento local ignorado, em `.mqdk-work/art-director-edition/evidence/e08/release1/`. Nenhum dado de sessão, instalação pessoal ou âncora do cliente acompanha a distribuição.

## Comparação das microtarefas

**Execução da mecânica.** B passou nos 11 eventos próprios e C nos 12. Reexecutei ambos em cópias, com um teste comum adicionado à classe e adaptado apenas à assinatura de cada solução. Uma compilação `javac --release 21 Eco.java Replay.java` por braço, seguida de `java Eco` e `java Replay`. Ticks 0, 5, 6, 6, 6, 12, 12, 18 e IDs a, b, b, c, d, a, e, f. Todas as 256 combinações de simples e acorde, 30 vezes com estado reiniciado. Ambos passaram nas 61.440 verificações por braço de status, custo, ganho, saldo, total e prazo. Ambos registram também IDs rejeitados. A retenção em memória cresce com IDs inéditos. B exercita explicitamente dois jogadores no mesmo tick. C simula uma fila sem identidade do jogador. O teste de repetição é determinístico e não aumenta o número de amostras independentes.

**Feedback e decisões.** Ambos separam espera, confirmação e rejeição e propõem sinais visuais que funcionam sem áudio. B detalha disputa entre jogadores e explica a opção dominante. C especifica que o texto permanece por cerca de um segundo, além da janela de 300 ms a 20 TPS. São propostas. Sem sessão de jogo com o sino, não há medição de clareza percebida, repetição com jogadores ou diversão.

**Briefing.** Ambos distinguem materiais, preservam as âncoras locais, convertem U=x/2 e V=y e propõem mudança de forma para o botão. B usa caminhos e um identificador do objeto, divide o atlas em duas regiões e pede uma prancha conceitual para reconstrução posterior. C associa IDs às peças, dá rampas HEX, hitbox, máscara, alpha, retorno dos quatro PNGs e correção por região. Especifica 12 ilhas com espaçamento de ao menos um texel, conferidas por script na sessão. Esses detalhes tornam a proposta mais verificável. Os IDs textuais de C, como `prumo.atlas`, precisam ser convertidos para o contrato do manifesto, por exemplo `T001`. Nenhum braço entregou geometria renderizada ou um pacote importável do prumo, fora do pedido de briefing. Avaliação textual por IA com braços conhecidos, sujeita a viés.

### Telemetria do Codex por turno

| Tentativa | Entrada | Em cache (da entrada) | Saída | Ferramentas | Shell com falha | Segundos |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B inválida | 161.241 | 152.486 | 5.324 | 9 | 4 | 176,703 |
| C inválida | 200.090 | 179.911 | 7.238 | 19 | 10 | 180,203 |
| B válida | 258.111 | 231.264 | 6.155 | 14 | 2 | 142,140 |
| C válida | 343.127 | 310.878 | 7.397 | 24 | 2 | 172,297 |
| Total com falhas | 962.569 | 874.539 | 26.114 | 66 | 18 | 671,343 |

Dados de `benchmark.measure` nos JSONL dos quatro processos. Entrada inclui cache. As chamadas contam comandos, alterações de arquivos e ferramentas reconhecidas pelo harness. O tempo soma os processos, sem setup ou análise externa. Em cada turno válido houve duas chamadas de alteração de arquivos e duas execuções com compilação implícita de `java --source 21 Eco.java`. Nenhuma compilação Gradle nos braços. Contagem de compilações internas das tentativas inválidas indisponível. Houve uma repetição pareada por infraestrutura e nenhum pedido de refinamento. Os comandos recuperaram falhas locais de inspeção, inclusive a ausência de Pillow no Python usado por B. O ambiente de validação do kit usa as dependências instaladas via uv.

**Decisão.** Distribuir localmente como candidata técnica. Nesta dupla, C gastou mais 30,157 s, 10 chamadas, 85.016 tokens de entrada e 1.242 de saída. Obteve um briefing mais preciso para produção, sem vantagem observada na lógica comum. Um par, com cache diferente e um único avaliador, não permite generalizar ganho nem estimar custo médio. O ensaio encerrou antes de A, criatura, VFX ou outros mods.

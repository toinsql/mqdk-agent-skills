# Minecraft Quality Development Kit

MQDK é um pacote de oito Agent Skills para desenvolver e revisar mods Minecraft. O perfil de implementação é Minecraft Java 1.21.1, NeoForge 21.1.x, Java 21, Mojang Official Mappings e Gradle Wrapper. A direção padrão é Vanilla+. Conceitos de design, arte e game feel servem a outros perfis.

## Art Director Edition · 0.3.0

[Ativação e migração de sete para oito skills](docs/install.md#ativar-e-migrar) · [Guia manual, ChatGPT e API](docs/arte.md) · [Avaliação e limites](docs/avaliacao-ade.md)

A edição prepara e verifica lotes de arte. A demonstração de retorno usa pixels sintéticos. A qualidade de pintura pelo Nano Banana 3 continua sem medição.

## Comece pelo Codex

Abra este repositório no Codex e invoque `$mc-quality-orchestrator` para uma entrega de ponta a ponta, ou selecione uma skill específica. Para aplicar o kit a outro repositório, veja [instalação, atualização e remoção](docs/install.md).

> Use $mc-quality-orchestrator para criar o item descrito neste projeto NeoForge 1.21.1. Preserve as versões, integre a receita ao survival e entregue o JAR com evidências.

Acrescente **modo econômico** para uma mudança localizada ou **modo qualidade máxima** para um mod completo. Também pode descrever a ideia diretamente e deixar o Codex selecionar as skills pertinentes.

Busque a área ou o comando em [Índice do MQDK](docs/index.md). O [perfil NeoForge](.agents/skills/mc-quality-assurance/references/neoforge-1.21.1/index.md) contém as âncoras da versão, e a [matriz](docs/research.md) registra o que já existe e as alternativas de ferramentas.

Use [Ferramentas externas](docs/tools.md) para preparar e executar os fluxos opcionais de autoria, runtime e QA.

Para criação, reforma ou auditoria visual, invoque [`$mc-art-orchestrator`](.agents/skills/mc-art-orchestrator/SKILL.md). GPT/ChatGPT dirige e critica. Nano Banana 3 pinta o raster. O fluxo monta manifesto por ID, folhas, máscaras, prompts e pacote manual. Uma direção explícita do usuário prevalece sobre Vanilla+. [Demonstração reproduzível](fixtures/art-pack/README.md) · [Ficha de revisão em jogo](.agents/skills/mc-asset-craft/templates/revisao-vanilla.md)

## Verificação rápida no Windows

```powershell
uv run --no-project --with-requirements requirements-test.txt python -m unittest discover -s tests -v
uv run --no-project python evals/run.py
uv run --no-project python evals/run.py discover --codex (Get-Command codex.exe).Source
```

Python 3.11+ é suficiente para instalação, avaliação e QA básico. O fluxo de arte usa Pillow e jsonschema. No consumidor, use `uv run --no-project --with pillow --with jsonschema python` antes do caminho do script. O subprocesso de descoberta requer Codex CLI, as validações do Minecraft requerem JDK 21 e as integrações opcionais usam Node 22+. É possível usar Python em ambiente virtual no lugar de `uv`.

## Prova em Minecraft

O [fixture independente](fixtures/neoforge-1.21.1/README.md) contém uma ficha de cobre original e GameTests que verificam registro, receita carregada, round-trip NBT e codec de rede. Os resultados e limites estão em [Verificação desta versão](docs/verification.md). As provas de cliente, multiplayer real, qualidade audiovisual e performance dependem dos cenários do mod em avaliação.

O [benchmark Windows](evals/README.md) reproduz ensaios independentes com e sem skills, verifica os JARs e inclui um piloto de survival para calibrar as rubricas.
